import datetime

from dateutil.relativedelta import relativedelta
from django.conf import settings
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models, transaction
from django.urls import reverse
from django.utils import timezone

# --- Base Classes & Mixins ---


class BaseModel(models.Model):
    created = models.DateTimeField(auto_now_add=True, editable=False)
    updated = models.DateTimeField(auto_now=True)
    name = models.CharField(max_length=300, blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    class Meta:
        abstract = True

    def get_model_name(self):
        return self._meta.verbose_name

    def __str__(self):
        return self.name or f"{self._meta.model_name}-{self.pk}"

    def get_absolute_url(self):
        raise NotImplementedError("Subclasses must implement get_absolute_url()")


class ContactInfoMixin(models.Model):
    address = models.TextField(blank=True, null=True)
    url = models.URLField("Website/URL", max_length=300, blank=True, null=True)

    class Meta:
        abstract = True


# --- Concrete Models ---


class Company(BaseModel, ContactInfoMixin):
    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    def get_absolute_url(self):
        return reverse("company_view", args=[self.id])


class Client(BaseModel, ContactInfoMixin):
    class ClientCategory(models.TextChoices):
        GOVERNMENT = "government", "Government"
        NONPROFIT = "non-profit", "Non-Profit"
        PRIVATE = "private", "Private Sector"
        EDUCATION = "education", "Education"
        HEALTHCARE = "healthcare", "Healthcare"
        OTHER = "other", "Other"

    company = models.ForeignKey(
        Company,
        related_name="clients",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    featured = models.BooleanField(
        default=False,
        help_text="Check to display this client on the public clients page",
    )
    category = models.CharField(
        max_length=50,
        choices=ClientCategory.choices,
        blank=True,
        null=True,
        help_text="Client category for grouping on the public clients page",
    )

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("client_view", args=[self.id])


class Contact(BaseModel, ContactInfoMixin):
    first_name = models.CharField(max_length=300, blank=True, null=True)
    last_name = models.CharField(max_length=300, blank=True, null=True)
    email = models.EmailField("E-Mail Address", blank=True, null=True)
    number = models.CharField(max_length=300, blank=True, null=True)
    client = models.ForeignKey(
        Client,
        related_name="contacts",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )

    def save(self, *args, **kwargs):
        if not self.name and (self.first_name or self.last_name):
            self.name = f"{self.first_name or ''} {self.last_name or ''}".strip()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("contact_view", args=[self.id])


class ProjectQuerySet(models.QuerySet):
    def current(self, today=None, include=None):
        """Projects for which ``Project.is_current()`` is true.

        ``include`` is the pk of a project to keep regardless, e.g. the one
        already chosen on a form being edited.
        """
        today = today or timezone.localdate()
        cutoff = today - datetime.timedelta(days=365)
        current = (
            models.Q(end_date__gte=today)
            | models.Q(end_date__isnull=True, start_date__gte=cutoff)
            | models.Q(
                end_date__isnull=True,
                start_date__isnull=True,
                created__gte=timezone.make_aware(
                    datetime.datetime.combine(cutoff, datetime.time.min)
                ),
            )
        )
        if include is not None:
            current |= models.Q(pk=include)
        return self.filter(current)


class Project(BaseModel, ContactInfoMixin):
    client = models.ForeignKey(
        Client,
        related_name="projects",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    start_date = models.DateField(blank=True, null=True)
    end_date = models.DateField(blank=True, null=True)
    amount = models.DecimalField(blank=True, null=True, max_digits=12, decimal_places=2)
    default_task = models.ForeignKey(
        "Task",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="default_for_projects",
    )

    objects = ProjectQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("project_view", args=[self.id])

    def is_current(self, today=None):
        """A project is current until its end date has passed.

        Projects without an end date count as current for a year after they start.
        """
        today = today or timezone.localdate()
        if self.end_date is None:
            return (today - self.last_date).days <= 365
        return self.end_date >= today

    @property
    def last_date(self):
        return self.end_date or self.start_date or self.created.date()


class Task(BaseModel):
    project = models.ForeignKey(
        Project, related_name="tasks", blank=True, null=True, on_delete=models.SET_NULL
    )
    rate = models.DecimalField(blank=True, null=True, max_digits=12, decimal_places=2)
    unit = models.DecimalField("Unit", default=1.0, max_digits=12, decimal_places=2)

    class Meta:
        ordering = ["name"]

    def get_absolute_url(self):
        return reverse("task_view", args=[self.id])

    @classmethod
    def get_default_task(cls):
        task, _ = cls.objects.get_or_create(
            name="Software Development",
            defaults={"rate": 187.50, "unit": 1.0},
        )
        return task


class Invoice(BaseModel):
    invoice_number = models.IntegerField(
        "Invoice Number", unique=True, null=True, blank=True
    )
    issue_date = models.DateField("Issue Date", default=timezone.now)
    start_date = models.DateField("Start Date", blank=True, null=True)
    end_date = models.DateField("End Date", blank=True, null=True)
    due_date = models.DateField("Due", blank=True, null=True)
    amount = models.DecimalField(
        "Invoice Amount", blank=True, null=True, max_digits=12, decimal_places=2
    )
    paid_amount = models.DecimalField(default=0, max_digits=12, decimal_places=2)
    balance = models.DecimalField(
        blank=True, null=True, max_digits=12, decimal_places=2
    )
    net = models.DecimalField(blank=True, null=True, max_digits=12, decimal_places=2)
    cost = models.DecimalField(blank=True, null=True, max_digits=12, decimal_places=2)
    hours = models.DecimalField(
        "Hours", default=1.0, blank=True, null=True, max_digits=12, decimal_places=2
    )
    project = models.ForeignKey(
        Project,
        related_name="invoices",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    currency = models.CharField(default="USD", max_length=50)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="invoices",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )

    class Meta:
        ordering = ["-issue_date", "name"]

    def save(self, *args, **kwargs):
        # Auto-generate invoice number if not set
        if self.invoice_number is None:
            with transaction.atomic():
                # Use select_for_update to prevent race conditions
                max_invoice = Invoice.objects.select_for_update().aggregate(
                    models.Max("invoice_number")
                )["invoice_number__max"]
                self.invoice_number = (max_invoice or 0) + 1

        if not self.name:
            project_name = self.project.name if self.project else "Invoice"
            self.name = f"{project_name} {timezone.now().strftime('%B %Y')}"
        if self.amount is not None:
            self.balance = self.amount - (self.paid_amount or 0)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("invoice_view", args=[self.id])


class Time(BaseModel):
    project = models.ForeignKey(
        Project,
        related_name="time_entries",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    task = models.ForeignKey(
        Task,
        related_name="time_entries",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="time_entries",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    invoice = models.ForeignKey(
        Invoice, related_name="times", blank=True, null=True, on_delete=models.SET_NULL
    )
    date = models.DateField(default=timezone.now)
    hours = models.DecimalField("Hours", default=1.0, max_digits=12, decimal_places=2)
    amount = models.DecimalField(
        "Amount", blank=True, null=True, max_digits=12, decimal_places=2
    )

    def save(self, *args, **kwargs):
        if not self.task:
            if self.project and self.project.default_task:
                self.task = self.project.default_task
            else:
                self.task = Task.get_default_task()
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("time_view", args=[self.id])


class Expense(BaseModel):
    """A fixed charge on an invoice, such as hosting fees or reimbursed
    expenses. ``name`` labels the line (e.g. "Hosting"); ``cost`` is what
    the charge costs us, so pass-through expenses can net to zero."""

    invoice = models.ForeignKey(
        Invoice, related_name="expenses", on_delete=models.CASCADE
    )
    date = models.DateField(default=timezone.now)
    amount = models.DecimalField("Amount", max_digits=12, decimal_places=2)
    cost = models.DecimalField(
        "Cost", default=0, blank=True, max_digits=12, decimal_places=2
    )

    class Meta:
        ordering = ["date"]

    def get_absolute_url(self):
        return self.invoice.get_absolute_url()


class Agreement(BaseModel):
    """Contract text sent to another party, renewed each year.

    ``body`` holds the terms themselves. A renewal is a new record that
    ``supersedes`` the previous year's, so the history stays intact.
    """

    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        SENT = "sent", "Sent"
        SIGNED = "signed", "Signed"
        SUPERSEDED = "superseded", "Superseded"
        EXPIRED = "expired", "Expired"

    number = models.IntegerField("Number", unique=True, null=True, blank=True)
    body = models.TextField("Text", blank=True, default="")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.DRAFT
    )
    effective_date = models.DateField("Effective Date", default=timezone.now)
    expiration_date = models.DateField("Expiration Date", blank=True, null=True)
    sent_date = models.DateField("Sent Date", blank=True, null=True)
    signed_date = models.DateField("Signed Date", blank=True, null=True)
    supersedes = models.ForeignKey(
        "self",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
        related_name="renewals",
    )

    class Meta:
        abstract = True
        ordering = ["-effective_date", "name"]

    def default_name(self):
        raise NotImplementedError("Subclasses must implement default_name()")

    def save(self, *args, **kwargs):
        if self.number is None:
            with transaction.atomic():
                max_number = (
                    type(self)
                    .objects.select_for_update()
                    .aggregate(models.Max("number"))["number__max"]
                )
                self.number = (max_number or 0) + 1
        if self.expiration_date is None and self.effective_date:
            # Agreements run for a year unless told otherwise.
            self.expiration_date = self.effective_date + relativedelta(years=1, days=-1)
        if not self.name:
            self.name = self.default_name()
        super().save(*args, **kwargs)


class StatementOfWork(Agreement):
    """Customer-facing statement of work for a project."""

    project = models.ForeignKey(
        Project,
        related_name="statements_of_work",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    task = models.ForeignKey(
        Task,
        related_name="statements_of_work",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    amount = models.DecimalField(
        "Amount", blank=True, null=True, max_digits=12, decimal_places=2
    )

    class Meta(Agreement.Meta):
        verbose_name = "statement of work"
        verbose_name_plural = "statements of work"

    def default_name(self):
        project = self.project.name if self.project else "Statement of Work"
        return f"{project} SOW {self.effective_date.year}"

    def get_absolute_url(self):
        return reverse("statementofwork_view", args=[self.id])


class TaskOrder(Agreement):
    """Subcontractor task order. With no project it covers all their work."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="task_orders",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    project = models.ForeignKey(
        Project,
        related_name="task_orders",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    rate = models.DecimalField(
        "Rate", blank=True, null=True, max_digits=12, decimal_places=2
    )

    class Meta(Agreement.Meta):
        verbose_name = "task order"
        verbose_name_plural = "task orders"

    def default_name(self):
        who = str(self.user) if self.user else "Subcontractor"
        return f"{who} TO {self.effective_date.year}"

    def save(self, *args, **kwargs):
        if self.rate is None and self.user is not None:
            self.rate = self.user.rate
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("taskorder_view", args=[self.id])


class Note(BaseModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="notes",
        blank=True,
        null=True,
        on_delete=models.SET_NULL,
    )
    # Generic foreign key fields to attach notes to any model
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        blank=True,
        null=True,
    )
    object_id = models.CharField(max_length=255, blank=True, null=True)
    content_object = GenericForeignKey("content_type", "object_id")
    # Testimonial fields
    is_testimonial = models.BooleanField(
        default=False,
        help_text="Check to display this note as a testimonial on the public site",
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Check to feature this testimonial on the homepage",
    )

    def __str__(self):
        if self.name:
            return self.name
        return (
            (self.description[:30] + "...") if self.description else f"Note {self.id}"
        )

    def get_absolute_url(self):
        return reverse("note_view", args=[self.id])


class Payment(BaseModel):
    """Track Stripe payments for invoices."""

    invoice = models.ForeignKey(
        Invoice,
        related_name="payments",
        on_delete=models.CASCADE,
        help_text="Invoice this payment is for",
    )
    stripe_payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        help_text="Stripe Payment Intent ID",
    )
    stripe_checkout_session_id = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Stripe Checkout Session ID",
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        help_text="Payment amount in dollars",
    )
    currency = models.CharField(
        max_length=3,
        default="usd",
        help_text="Payment currency (e.g., usd, eur)",
    )
    status = models.CharField(
        max_length=50,
        default="pending",
        help_text="Payment status (pending, succeeded, failed, canceled)",
    )
    customer_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Customer email from Stripe",
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional metadata from Stripe",
    )

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return (
            f"Payment {self.stripe_payment_intent_id} - ${self.amount} ({self.status})"
        )

    def get_absolute_url(self):
        return reverse("payment_view", args=[self.id])
