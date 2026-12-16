"""Tests for the update_selected_entries bulk action view."""

from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from db.models import Client, Invoice, StatementOfWork, Task, TaskOrder
from siteuser.models import SiteUser


class UpdateSelectedEntriesMarkPaidTests(TestCase):
    """Test the bulk 'mark_paid' action used by the invoice index page."""

    def setUp(self):
        self.superuser = SiteUser.objects.create_superuser(
            username="admin-bulk-mark-paid-test", password="testpass123"
        )
        self.client.force_login(self.superuser)

    def test_mark_paid_sets_paid_amount_for_selected_invoices(self):
        invoice1 = Invoice.objects.create(
            name="Bulk Paid 1", amount=Decimal("100.00")
        )
        invoice2 = Invoice.objects.create(
            name="Bulk Paid 2", amount=Decimal("200.00")
        )

        url = reverse("update-selected")
        response = self.client.post(
            url,
            {
                "model_name": "invoice",
                "action": "mark_paid",
                "entry_id": [str(invoice1.pk), str(invoice2.pk)],
            },
        )

        self.assertEqual(response.status_code, 302)
        invoice1.refresh_from_db()
        invoice2.refresh_from_db()
        self.assertEqual(invoice1.paid_amount, invoice1.amount)
        self.assertEqual(invoice2.paid_amount, invoice2.amount)
        self.assertEqual(invoice1.balance, 0)
        self.assertEqual(invoice2.balance, 0)

    def test_mark_paid_rejected_for_non_invoice_models(self):
        task = Task.objects.create(name="Some Task")

        url = reverse("update-selected")
        response = self.client.post(
            url,
            {
                "model_name": "task",
                "action": "mark_paid",
                "entry_id": [str(task.pk)],
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Task.objects.filter(pk=task.pk).exists())


class UpdateSelectedEntriesAgreementDeleteTests(TestCase):
    """Bulk delete from the SOW and TO index pages."""

    def setUp(self):
        self.superuser = SiteUser.objects.create_superuser(
            username="admin-bulk-agreement-test", password="testpass123"
        )
        self.user = SiteUser.objects.create_user(
            username="user-bulk-agreement-test", password="testpass123"
        )

    def _delete(self, model_name, pks):
        return self.client.post(
            reverse("update-selected"),
            {
                "model_name": model_name,
                "action": "delete",
                "entry_id": [str(pk) for pk in pks],
            },
        )

    def test_superuser_can_delete_statements_of_work(self):
        self.client.force_login(self.superuser)
        sow1 = StatementOfWork.objects.create(name="SOW 1")
        sow2 = StatementOfWork.objects.create(name="SOW 2")

        response = self._delete("statementofwork", [sow1.pk, sow2.pk])

        self.assertRedirects(
            response, reverse("statementofwork_index"), fetch_redirect_response=False
        )
        self.assertFalse(StatementOfWork.objects.exists())

    def test_superuser_can_delete_task_orders(self):
        self.client.force_login(self.superuser)
        to1 = TaskOrder.objects.create(name="TO 1", user=self.user)
        to2 = TaskOrder.objects.create(name="TO 2")

        response = self._delete("taskorder", [to1.pk, to2.pk])

        self.assertRedirects(
            response, reverse("taskorder_index"), fetch_redirect_response=False
        )
        self.assertFalse(TaskOrder.objects.exists())

    def test_non_superuser_cannot_delete_own_task_order(self):
        self.client.force_login(self.user)
        task_order = TaskOrder.objects.create(name="TO", user=self.user)

        self._delete("taskorder", [task_order.pk])

        self.assertTrue(TaskOrder.objects.filter(pk=task_order.pk).exists())

    def test_non_superuser_cannot_delete_statements_of_work(self):
        self.client.force_login(self.user)
        sow = StatementOfWork.objects.create(name="SOW")

        self._delete("statementofwork", [sow.pk])

        self.assertTrue(StatementOfWork.objects.filter(pk=sow.pk).exists())

    def test_anonymous_cannot_bulk_delete(self):
        client = Client.objects.create(name="Client")

        response = self._delete("client", [client.pk])

        self.assertEqual(response.status_code, 302)
        self.assertNotEqual(response.url, reverse("client_index"))
        self.assertTrue(Client.objects.filter(pk=client.pk).exists())
