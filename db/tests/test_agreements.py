"""Tests for statements of work and task orders."""

import datetime
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.template import Context, Template
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone

from db.forms import StatementOfWorkForm, TaskOrderForm
from db.models import Client, Project, StatementOfWork, TaskOrder
from db.views.base import BaseView

User = get_user_model()


class AgreementFormsTest(SimpleTestCase):
    def test_number_is_read_only(self):
        for form_class in (StatementOfWorkForm, TaskOrderForm):
            with self.subTest(form=form_class.__name__):
                self.assertTrue(form_class().fields["number"].disabled)

    def test_party_fields(self):
        self.assertIn("project", StatementOfWorkForm().fields)
        self.assertIn("amount", StatementOfWorkForm().fields)
        self.assertIn("user", TaskOrderForm().fields)
        self.assertIn("rate", TaskOrderForm().fields)

    def test_related_cards_find_multi_word_forms(self):
        view = BaseView()
        self.assertIn("body", view._get_model_form_fields(StatementOfWork()))
        self.assertIn("rate", view._get_model_form_fields(TaskOrder()))


class AgreementUrlsTest(SimpleTestCase):
    def test_urls(self):
        for model_name, prefix in (
            ("statementofwork", "/sow/"),
            ("taskorder", "/to/"),
        ):
            with self.subTest(model=model_name):
                self.assertTrue(reverse(f"{model_name}_index").endswith(prefix))
                self.assertTrue(
                    reverse(f"{model_name}_create").endswith(f"{prefix}create/")
                )


class VerboseModelNameFilterTest(SimpleTestCase):
    def render(self, model_name):
        return Template(
            "{% load text_filters %}{{ model_name|verbose_model_name }}"
        ).render(Context({"model_name": model_name}))

    def test_multi_word_models(self):
        self.assertEqual(self.render("statementofwork"), "Statement Of Work")
        self.assertEqual(self.render("taskorder"), "Task Order")

    def test_single_word_model(self):
        self.assertEqual(self.render("invoice"), "Invoice")

    def test_unknown_name_passes_through(self):
        self.assertEqual(self.render("nosuchmodel"), "Nosuchmodel")


class AgreementModelTest(TestCase):
    def setUp(self):
        self.client_obj = Client.objects.create(name="Acme")
        self.project = Project.objects.create(name="Website", client=self.client_obj)
        self.user = User.objects.create_user(username="sub", rate=Decimal("90"))

    def test_numbers_increment_per_model(self):
        first = StatementOfWork.objects.create(project=self.project)
        second = StatementOfWork.objects.create(project=self.project)
        task_order = TaskOrder.objects.create(user=self.user)
        self.assertEqual(second.number, first.number + 1)
        self.assertEqual(task_order.number, 1)

    def test_runs_one_year_by_default(self):
        sow = StatementOfWork.objects.create(
            project=self.project, effective_date=datetime.date(2027, 1, 1)
        )
        self.assertEqual(sow.expiration_date, datetime.date(2027, 12, 31))

    def test_default_names(self):
        sow = StatementOfWork.objects.create(
            project=self.project, effective_date=datetime.date(2027, 1, 1)
        )
        task_order = TaskOrder.objects.create(
            user=self.user, effective_date=datetime.date(2027, 1, 1)
        )
        self.assertEqual(sow.name, "Website SOW 2027")
        self.assertEqual(task_order.name, "sub TO 2027")

    def test_tos_rate_defaults_to_user_rate(self):
        task_order = TaskOrder.objects.create(user=self.user)
        self.assertEqual(task_order.rate, Decimal("90"))


class AgreementViewsTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(username="admin", password="pw")
        self.client.force_login(self.admin)
        self.project = Project.objects.create(name="Website")
        self.sow = StatementOfWork.objects.create(
            project=self.project, body="Line one\nLine two"
        )

    def test_list_and_detail(self):
        response = self.client.get(reverse("statementofwork_index"))
        self.assertContains(response, self.sow.name)
        response = self.client.get(reverse("statementofwork_view", args=[self.sow.pk]))
        self.assertContains(response, "Line one\nLine two")
        self.assertContains(response, "copy-description-btn")

    def test_create_prefills_project(self):
        response = self.client.get(
            reverse("taskorder_create") + f"?project_id={self.project.pk}"
        )
        self.assertEqual(response.context["form"].initial["project"], self.project)

    def test_copy_starts_new_draft(self):
        self.sow.status = StatementOfWork.Status.SIGNED
        self.sow.signed_date = datetime.date(2026, 1, 15)
        self.sow.save()
        response = self.client.get(reverse("statementofwork_copy", args=[self.sow.pk]))
        initial = response.context["form"].initial
        self.assertIsNone(initial["number"])
        self.assertEqual(initial["status"], StatementOfWork.Status.DRAFT)
        self.assertIsNone(initial["signed_date"])
        self.assertEqual(initial["body"], self.sow.body)

    def test_project_shows_agreements(self):
        task_order = TaskOrder.objects.create(project=self.project)
        response = self.client.get(reverse("project_view", args=[self.project.pk]))
        self.assertContains(response, self.sow.name)
        self.assertContains(response, task_order.name)

    def test_delete(self):
        response = self.client.post(
            reverse("statementofwork_delete", args=[self.sow.pk])
        )
        self.assertRedirects(response, reverse("statementofwork_index"))
        self.assertFalse(StatementOfWork.objects.filter(pk=self.sow.pk).exists())


class CurrentProjectsTest(TestCase):
    def setUp(self):
        self.today = datetime.date(2026, 12, 14)
        day = datetime.timedelta(days=1)
        self.active = Project.objects.create(name="Active", end_date=self.today)
        self.ended = Project.objects.create(name="Ended", end_date=self.today - day)
        self.recent = Project.objects.create(
            name="Recent", start_date=self.today - 365 * day
        )
        self.stale = Project.objects.create(
            name="Stale", start_date=self.today - 366 * day
        )
        # No dates: counts as current for a year after it was created.
        self.undated = Project.objects.create(name="Undated")

    def test_matches_is_current(self):
        today = timezone.localdate()
        current = set(Project.objects.current(today=today))
        for project in Project.objects.all():
            with self.subTest(project=project.name):
                self.assertEqual(project in current, project.is_current(today))

    def test_current_on_a_fixed_date(self):
        names = {p.name for p in Project.objects.current(today=self.today)} - {
            "Undated"
        }
        self.assertEqual(names, {"Active", "Recent"})

    def test_form_offers_only_current_projects(self):
        form = StatementOfWorkForm()
        self.assertNotIn(self.ended, form.fields["project"].queryset)
        self.assertIn(self.undated, form.fields["project"].queryset)

    def test_form_keeps_chosen_project_that_has_ended(self):
        sow = StatementOfWork.objects.create(project=self.ended)
        form = TaskOrderForm(instance=TaskOrder(project=self.ended))
        self.assertIn(self.ended, form.fields["project"].queryset)
        form = StatementOfWorkForm(instance=sow)
        self.assertIn(self.ended, form.fields["project"].queryset)
