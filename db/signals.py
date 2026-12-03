import datetime

from django.conf import settings
from django.db.models.signals import post_delete, post_save, pre_save
from django.dispatch import receiver
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import strip_tags

from aclarknet.email_utils import send_notification_email
from .models import Expense
from .models import Invoice
from .models import Time

# Days after an invoice's end date that new time can still land on it.
INVOICE_GRACE_DAYS = 7


@receiver(post_save, sender=Time)
def send_email_on_time_creation(sender, instance, created, **kwargs):
    if created:
        user = instance.user
        username = user.username if user else "Unknown User"
        # Skip notification if user has email notifications disabled (e.g. self-created entries)
        if not user or not getattr(user, "mail", False):
            return
        subject = f"New Time object created by {username}"
        time_object_url = "https://aclark.net" + reverse(
            "time_view", kwargs={"pk": instance.pk}
        )
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_email = "aclark@aclark.net"

        html_content = render_to_string(
            "email_template.html",
            {
                "time_object_url": time_object_url,
                "username": username,
                "from_email": from_email,
            },
        )
        plain_message = strip_tags(html_content)

        # Send email with improved headers for better deliverability
        send_notification_email(
            subject=subject,
            plain_message=plain_message,
            html_message=html_content,
            from_email=from_email,
            recipient_email=recipient_email,
        )


@receiver(pre_save, sender=Time)
def auto_assign_time_to_invoice(sender, instance, **kwargs):
    """Auto-attach a newly created, unbilled Time entry to an existing
    invoice that already covers its project and falls within the
    invoice's start/end date range. Entries are typically logged after
    an invoice period has been opened, so this matches new time to the
    right invoice as it's created rather than the other way around.
    """
    if (
        instance.pk
        or instance.invoice_id
        or not instance.project_id
        or not instance.date
    ):
        return

    date = instance.date
    if isinstance(date, str):
        date = datetime.date.fromisoformat(date)
    invoices = Invoice.objects.filter(project_id=instance.project_id)

    invoice = (
        invoices.filter(start_date__lte=date, end_date__gte=date)
        .order_by("-start_date")
        .first()
    )
    # With no invoice covering the date, time logged shortly after an invoice
    # period ends, up to its issue date (e.g. Nov 1 time on an October invoice
    # issued Nov 1, before November's invoice exists), still belongs to that
    # invoice. Capped so a stale issue date can't make an old invoice swallow
    # new time.
    if not invoice:
        invoice = (
            invoices.filter(
                end_date__lt=date,
                end_date__gte=date - datetime.timedelta(days=INVOICE_GRACE_DAYS),
                issue_date__gte=date,
            )
            .order_by("start_date")
            .first()
        )
    if invoice:
        instance.invoice = invoice


@receiver(post_save, sender=Invoice)
def update_invoice(sender, instance, **kwargs):
    if getattr(instance, "_updating", False):
        return
    setattr(instance, "_updating", True)
    # Disconnect the signal temporarily to avoid recursion
    post_save.disconnect(update_invoice_on_time_save, sender=Time)

    times = Time.objects.filter(invoice=instance)
    instance.amount = 0
    instance.balance = 0
    instance.net = 0
    instance.cost = 0
    instance.hours = 0
    for time in times:
        try:
            time.cost = time.user.rate * time.hours
        except (AttributeError, TypeError):
            time.cost = 0
        try:
            time.amount = time.task.rate * time.hours
            time.net = time.amount - time.cost
        except (AttributeError, TypeError):
            time.amount = 0
            time.net = -time.cost

        time.save()

        if time.amount:
            instance.amount += time.amount

        if time.cost:
            instance.cost += time.cost

        if time.hours:
            instance.hours += time.hours

        instance.save()

    # Expenses (hosting fees, reimbursements) add to the total but not hours.
    for expense in Expense.objects.filter(invoice=instance):
        instance.amount += expense.amount or 0
        instance.cost += expense.cost or 0

    instance.net = instance.amount - instance.cost
    if instance.paid_amount:
        instance.balance = instance.amount - instance.paid_amount

    instance.save(
        update_fields=["amount", "balance", "cost", "hours", "net", "paid_amount"]
    )

    # Reconnect the signal after updating the invoice
    post_save.connect(update_invoice_on_time_save, sender=Time)
    delattr(instance, "_updating")


@receiver(post_save, sender=Time)
def update_invoice_on_time_save(sender, instance, **kwargs):
    invoice = instance.invoice
    if invoice:
        update_invoice(Invoice, invoice)


@receiver(post_delete, sender=Time)
def update_invoice_on_time_delete(sender, instance, **kwargs):
    invoice = instance.invoice
    if invoice:
        update_invoice(Invoice, invoice)


@receiver(post_save, sender=Expense)
@receiver(post_delete, sender=Expense)
def update_invoice_on_expense_change(sender, instance, **kwargs):
    # On cascade delete the invoice is already gone, so look it up instead of
    # following the relation.
    invoice = Invoice.objects.filter(pk=instance.invoice_id).first()
    if invoice:
        update_invoice(Invoice, invoice)
