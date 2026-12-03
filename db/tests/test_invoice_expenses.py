"""Tests for expenses (hosting fees, reimbursements) on invoices."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from db.models import Expense, Invoice


class InvoiceExpenseTotalsTest(TestCase):
    """Expenses count toward invoice totals but not hours."""

    def setUp(self):
        self.invoice = Invoice.objects.create(name="Invoice", paid_amount=0)

    def refresh(self):
        self.invoice.refresh_from_db()
        return self.invoice

    def test_expense_adds_to_totals(self):
        Expense.objects.create(
            invoice=self.invoice, name="Hosting", amount=Decimal("50"), cost=0
        )
        invoice = self.refresh()
        self.assertEqual(invoice.amount, Decimal("50"))
        self.assertEqual(invoice.cost, Decimal("0"))
        self.assertEqual(invoice.net, Decimal("50"))
        self.assertEqual(invoice.balance, Decimal("50"))
        self.assertEqual(invoice.hours, Decimal("0"))

    def test_pass_through_expense_nets_to_zero(self):
        Expense.objects.create(
            invoice=self.invoice,
            name="Reimbursement",
            amount=Decimal("120"),
            cost=Decimal("120"),
        )
        invoice = self.refresh()
        self.assertEqual(invoice.amount, Decimal("120"))
        self.assertEqual(invoice.net, Decimal("0"))

    def test_deleting_expense_updates_totals(self):
        expense = Expense.objects.create(
            invoice=self.invoice, name="Hosting", amount=Decimal("50")
        )
        expense.delete()
        self.assertEqual(self.refresh().amount, Decimal("0"))

    def test_deleting_invoice_deletes_expenses(self):
        Expense.objects.create(invoice=self.invoice, amount=Decimal("50"))
        self.invoice.delete()
        self.assertFalse(Expense.objects.exists())


class InvoiceExpenseViewsTest(TestCase):
    """Expenses can be added on the edit page and appear on the invoice."""

    def setUp(self):
        self.user = get_user_model().objects.create_superuser(
            username="admin", email="admin@example.com", password="pass"
        )
        self.client.force_login(self.user)
        self.invoice = Invoice.objects.create(
            name="Invoice", issue_date="2026-12-01", paid_amount=0
        )
        self.url = reverse("invoice_edit", args=[self.invoice.pk])

    def post_data(self, **expense):
        data = {
            "invoice_number": self.invoice.invoice_number,
            "name": "Invoice",
            "issue_date": "2026-12-01",
            "paid_amount": "0",
            "currency": "USD",
            "hours": "0",
            "times-TOTAL_FORMS": "0",
            "times-INITIAL_FORMS": "0",
            "expenses-TOTAL_FORMS": "1",
            "expenses-INITIAL_FORMS": "0",
            "expenses-0-date": "2026-12-01",
            "expenses-0-name": "",
            "expenses-0-description": "",
            "expenses-0-amount": "",
            "expenses-0-cost": "0",
        }
        data.update({f"expenses-0-{k}": v for k, v in expense.items()})
        return data

    def test_edit_page_shows_blank_expense_form(self):
        response = self.client.get(self.url)
        self.assertContains(response, "Expenses")
        self.assertContains(response, 'name="expenses-0-amount"')

    def test_blank_expense_row_is_ignored(self):
        response = self.client.post(self.url, self.post_data())
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Expense.objects.exists())

    def test_add_expense(self):
        response = self.client.post(
            self.url,
            self.post_data(name="Hosting", description="December", amount="50"),
        )
        self.assertEqual(response.status_code, 302)
        expense = Expense.objects.get()
        self.assertEqual(expense.invoice, self.invoice)
        self.assertEqual(expense.amount, Decimal("50"))
        self.invoice.refresh_from_db()
        self.assertEqual(self.invoice.amount, Decimal("50"))

    def test_expense_listed_on_invoice(self):
        Expense.objects.create(
            invoice=self.invoice,
            name="Hosting",
            description="December hosting",
            amount=Decimal("50"),
        )
        response = self.client.get(reverse("invoice_view", args=[self.invoice.pk]))
        self.assertContains(response, "Hosting")
        self.assertContains(response, "December hosting")

    def test_expense_in_pdf_context(self):
        Expense.objects.create(invoice=self.invoice, name="Hosting", amount=50)
        response = self.client.get(
            reverse("invoice_export_pdf", args=[self.invoice.pk])
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")

    def test_expenses_in_total_section(self):
        Expense.objects.create(
            invoice=self.invoice, name="Hosting", amount=50, cost=20
        )
        response = self.client.get(reverse("invoice_view", args=[self.invoice.pk]))
        self.assertEqual(
            response.context["expense_calculation"],
            {
                "amount": Decimal("50"),
                "cost": Decimal("20"),
                "difference": Decimal("30"),
            },
        )
        self.assertEqual(response.context["calc_total_amount"], Decimal("50"))
        self.assertEqual(response.context["calc_total_difference"], Decimal("30"))
        self.assertContains(response, 'id="totals-table"')
        self.assertContains(response, "<td>Expenses</td>", html=False)
