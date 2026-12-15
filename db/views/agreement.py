"""Statement of work and terms of service views.

Both are agreements (see ``db.models.Agreement``) and share everything but
the party they are with, so each view here is a small subclass.
"""

from dateutil.relativedelta import relativedelta
from django import forms
from django.contrib.auth import get_user_model
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .base import (
    BaseView,
    ModelCopyMixin,
    RedirectToObjectViewMixin,
    SuperuserRequiredMixin,
)
from ..forms import StatementOfWorkForm, TermsOfServiceForm
from ..models import Project, StatementOfWork, TermsOfService


def project_chain(project):
    """A project followed by its client and company, for the Related section."""
    if project is None:
        return []
    related = [project]
    client = project.client
    if client:
        related.append(client)
        if client.company:
            related.append(client.company)
    return related


# --- Shared behaviour ---


class AgreementListMixin:
    template_name = "index.html"


class AgreementCreateMixin(RedirectToObjectViewMixin):
    """Start a one-year agreement, prefilled from ?project_id= if given."""

    def get_initial(self):
        initial = super().get_initial()
        today = timezone.localdate()
        initial.setdefault("effective_date", today)
        initial.setdefault("expiration_date", today + relativedelta(years=1, days=-1))
        project_id = self.request.GET.get("project_id")
        if project_id:
            project = Project.objects.filter(pk=project_id).first()
            if project:
                initial["project"] = project
        return initial


class AgreementDetailMixin:
    template_name = "view.html"

    def get_related(self, agreement):
        return project_chain(agreement.project)

    def get_context_data(self, **kwargs):
        agreement = self.get_object()
        related = self.get_related(agreement)
        if agreement.supersedes:
            related.append(agreement.supersedes)
        related.extend(agreement.renewals.all())
        if related:
            self._queryset_related = related
            self.has_related = True
        context = super().get_context_data(**kwargs)
        context["is_detail_view"] = True
        return context


class AgreementUpdateMixin(RedirectToObjectViewMixin):
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["pk"] = self.kwargs["pk"]
        return context


class AgreementDeleteMixin:
    template_name = "delete.html"
    # DeleteView only needs a confirmation POST with no fields (see
    # InvoiceDeleteView).
    form_class = forms.Form

    def get_success_url(self):
        return reverse_lazy(f"{self.model._meta.model_name}_index")


class AgreementCopyMixin(ModelCopyMixin, RedirectToObjectViewMixin):
    """Copy an agreement as a new draft: new number, nothing sent or signed."""

    def get_initial(self):
        initial = super().get_initial()
        initial.update(
            number=None,
            status=StatementOfWork.Status.DRAFT,
            sent_date=None,
            signed_date=None,
            supersedes=None,
        )
        return initial


# --- Statements of work ---


class BaseStatementOfWorkView(BaseView, SuperuserRequiredMixin):
    model = StatementOfWork
    form_model = StatementOfWorkForm
    form_class = StatementOfWorkForm
    template_name = "edit.html"
    related_title_fields = ["name", "title", "subject"]


class StatementOfWorkListView(AgreementListMixin, BaseStatementOfWorkView, ListView):
    field_values_include = [
        "number",
        "name",
        "project",
        "amount",
        "effective_date",
        "expiration_date",
        "status",
    ]

    def get_queryset(self):
        return StatementOfWork.objects.select_related("project")


class StatementOfWorkCreateView(
    AgreementCreateMixin, BaseStatementOfWorkView, CreateView
):
    def get_initial(self):
        initial = super().get_initial()
        project = initial.get("project")
        if project and project.default_task:
            initial.setdefault("task", project.default_task)
        return initial


class StatementOfWorkDetailView(
    AgreementDetailMixin, BaseStatementOfWorkView, DetailView
):
    pass


class StatementOfWorkUpdateView(
    AgreementUpdateMixin, BaseStatementOfWorkView, UpdateView
):
    pass


class StatementOfWorkDeleteView(
    AgreementDeleteMixin, BaseStatementOfWorkView, DeleteView
):
    pass


class StatementOfWorkCopyView(AgreementCopyMixin, BaseStatementOfWorkView, CreateView):
    pass


# --- Terms of service ---


class BaseTermsOfServiceView(BaseView, SuperuserRequiredMixin):
    model = TermsOfService
    form_model = TermsOfServiceForm
    form_class = TermsOfServiceForm
    template_name = "edit.html"
    related_title_fields = ["name", "title", "subject"]


class TermsOfServiceListView(AgreementListMixin, BaseTermsOfServiceView, ListView):
    field_values_include = [
        "number",
        "name",
        "user",
        "project",
        "rate",
        "effective_date",
        "expiration_date",
        "status",
    ]

    def get_queryset(self):
        return TermsOfService.objects.select_related("user", "project")


class TermsOfServiceCreateView(
    AgreementCreateMixin, BaseTermsOfServiceView, CreateView
):
    """Also prefilled from ?user_id=, taking the subcontractor's rate."""

    def get_initial(self):
        initial = super().get_initial()
        user_id = self.request.GET.get("user_id")
        if user_id:
            user = get_user_model().objects.filter(pk=user_id).first()
            if user:
                initial["user"] = user
                initial.setdefault("rate", user.rate)
        return initial


class TermsOfServiceDetailView(
    AgreementDetailMixin, BaseTermsOfServiceView, DetailView
):
    pass


class TermsOfServiceUpdateView(
    AgreementUpdateMixin, BaseTermsOfServiceView, UpdateView
):
    pass


class TermsOfServiceDeleteView(
    AgreementDeleteMixin, BaseTermsOfServiceView, DeleteView
):
    pass


class TermsOfServiceCopyView(AgreementCopyMixin, BaseTermsOfServiceView, CreateView):
    pass
