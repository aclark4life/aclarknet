from crispy_forms.helper import FormHelper
from crispy_forms.layout import Column, Div, Field, Layout, Row
from django import forms
from django.forms import inlineformset_factory
from django.utils import timezone

from .models import (
    Client,
    Company,
    Contact,
    Expense,
    Invoice,
    Note,
    Project,
    StatementOfWork,
    Task,
    TaskOrder,
    Time,
)


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = (
            "name",
            "company",
            "address",
            "description",
            "url",
            "featured",
            "category",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Div(
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(Field("url", css_class="form-control"), css_class="col-sm-6"),
            Div(
                Field("address", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(
                Field("description", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(Field("featured", css_class="form-check-input"), css_class="col-sm-4"),
            Div(Field("category", css_class="form-control"), css_class="col-sm-4"),
            Div(Field("company", css_class="form-control"), css_class="col-sm-4"),
            css_class="row",
        )


class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = (
            "name",
            "address",
            "description",
            "url",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Div(
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(Field("url", css_class="form-control"), css_class="col-sm-6"),
            Div(
                Field("address", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(
                Field("description", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            css_class="row",
        )


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = (
            "first_name",
            "last_name",
            "name",
            "email",
            "number",
            "client",
            "address",
            "description",
            "url",
        )
        labels = {
            "name": "Full name",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Div(
            Div(
                Field("first_name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(
                Field("last_name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(Field("email", css_class="form-control"), css_class="col-sm-6"),
            Div(
                Field("number", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(
                Field("url", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            css_class="row",
        )


class InvoiceForm(forms.ModelForm):
    class Meta:
        model = Invoice
        fields = (
            "invoice_number",
            "name",
            "project",
            "issue_date",
            "start_date",
            "end_date",
            "due_date",
            "amount",
            "paid_amount",
            "balance",
            "net",
            "cost",
            "hours",
            "currency",
        )
        widgets = {
            field: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for field in ("issue_date", "start_date", "end_date", "due_date")
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make balance read-only since it's calculated from amount - paid_amount
        if "balance" in self.fields:
            self.fields["balance"].disabled = True
        # Make invoice_number read-only since it's auto-generated
        if "invoice_number" in self.fields:
            self.fields["invoice_number"].disabled = True
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        # Show the date fields two to a row.
        self.helper.layout = Layout(
            "invoice_number",
            "name",
            "project",
            Row(Column("start_date"), Column("end_date")),
            Row(Column("issue_date"), Column("due_date")),
            "amount",
            "paid_amount",
            "balance",
            "net",
            "cost",
            "hours",
            "currency",
        )


AGREEMENT_DATE_FIELDS = (
    "effective_date",
    "expiration_date",
    "sent_date",
    "signed_date",
)


class AgreementFormMixin:
    """Shared layout for statements of work and task orders.

    ``party_fields`` are the fields that differ between the two: who the
    agreement is with and what it pays.
    """

    party_fields = ()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Assigned on save, like invoice numbers.
        self.fields["number"].disabled = True
        # Only offer active projects, plus the one already chosen if it has
        # since ended.
        self.fields["project"].queryset = Project.objects.current(
            include=self.instance.project_id
        )
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Layout(
            Row(Column("number"), Column("status")),
            "name",
            Row(*(Column(f) for f in self.party_fields)),
            Row(Column("effective_date"), Column("expiration_date")),
            Row(Column("sent_date"), Column("signed_date")),
            Field("body", rows=20),
        )


class StatementOfWorkForm(AgreementFormMixin, forms.ModelForm):
    party_fields = ("project", "task", "amount")

    class Meta:
        model = StatementOfWork
        fields = (
            "number",
            "name",
            "project",
            "task",
            "amount",
            "status",
            *AGREEMENT_DATE_FIELDS,
            "body",
        )
        widgets = {
            field: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for field in AGREEMENT_DATE_FIELDS
        }


class TaskOrderForm(AgreementFormMixin, forms.ModelForm):
    party_fields = ("user", "project", "rate")

    class Meta:
        model = TaskOrder
        fields = (
            "number",
            "name",
            "user",
            "project",
            "rate",
            "status",
            *AGREEMENT_DATE_FIELDS,
            "body",
        )
        widgets = {
            field: forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d")
            for field in AGREEMENT_DATE_FIELDS
        }
        labels = {"user": "Subcontractor"}


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = (
            "name",
            "description",
            "user",
            "content_type",
            "object_id",
            "is_testimonial",
            "is_featured",
        )
        widgets = {
            "content_type": forms.HiddenInput(),
            "object_id": forms.HiddenInput(),
            "user": forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Div(
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(
                Field("description", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(
                Field("is_testimonial"),
                css_class="col-sm-6",
            ),
            Div(
                Field("is_featured"),
                css_class="col-sm-6",
            ),
            css_class="row",
        )


class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = (
            "name",
            "client",
            "description",
            "start_date",
            "end_date",
            "amount",
            "default_task",
        )
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.fields["client"].empty_label = "Select a client"
        self.fields[
            "client"
        ].queryset = Client.objects.all()  # Fetch all clients for the dropdown
        self.helper.layout = Div(
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-6",
            ),
            Div(Field("client", css_class="form-control"), css_class="col-sm-6"),
            Div(Field("start_date", css_class="form-control"), css_class="col-sm-6"),
            Div(Field("end_date", css_class="form-control"), css_class="col-sm-6"),
            Div(
                Field("description", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            css_class="row",
        )


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = (
            "name",
            "project",
            "rate",
            "unit",
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False
        self.helper.layout = Div(
            Div(
                Field("name", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            ),
            Div(Field("project", css_class="form-control"), css_class="col-sm-12"),
            Div(Field("rate", css_class="form-control"), css_class="col-sm-6"),
            Div(Field("unit", css_class="form-control"), css_class="col-sm-6"),
            css_class="row",
        )


class TimeForm(forms.ModelForm):
    """ """

    class Meta:
        model = Time
        fields = [
            "project",
            "task",
            "user",
            "invoice",
            "date",
            "hours",
            "description",
        ]
        widgets = {
            "user": forms.HiddenInput(),
        }

    def __init__(self, *args, **kwargs):
        # Extract user from kwargs (if provided)
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        # For admin users, make the user field visible (not hidden)
        # For non-admin users, keep it hidden and remove admin-only fields.
        # When no user is provided at all (backwards compatibility, e.g.
        # generic field introspection in db/views/base.py), show all fields.
        if user and user.is_superuser:
            # Make user field visible for admins by replacing the HiddenInput widget
            # with a Select widget. The ModelChoiceField already has the queryset set up.
            from django.contrib.auth import get_user_model

            User = get_user_model()
            # Replace the widget while preserving the field's queryset
            self.fields["user"].widget = forms.Select()
            self.fields["user"].queryset = User.objects.all().order_by("username")
        elif user is not None:
            # Remove invoice, task, and name fields for non-admin users
            self.fields.pop("invoice", None)
            self.fields.pop("task", None)
            self.fields.pop("name", None)

        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_class = "form-inline"
        self.helper.form_tag = False

        # Build layout conditionally based on available fields
        layout_fields = [
            Div(Field("date", css_class="form-control"), css_class="col-sm-6"),
            Div(Field("hours", css_class="form-control"), css_class="col-sm-6"),
        ]

        # Only add admin-only fields if they exist (i.e., for admins)
        if "name" in self.fields:
            layout_fields.append(
                Div(Field("name", css_class="form-control"), css_class="col-sm-6")
            )
        if "user" in self.fields and user and user.is_superuser:
            layout_fields.append(
                Div(Field("user", css_class="form-control"), css_class="col-sm-6")
            )
        if "project" in self.fields:
            layout_fields.append(
                Div(Field("project", css_class="form-control"), css_class="col-sm-6")
            )
        if "invoice" in self.fields:
            layout_fields.append(
                Div(Field("invoice", css_class="form-control"), css_class="col-sm-6")
            )
        if "task" in self.fields:
            layout_fields.append(
                Div(Field("task", css_class="form-control"), css_class="col-sm-6")
            )

        layout_fields.append(
            Div(
                Field("description", css_class="form-control bg-transparent border"),
                css_class="col-sm-12",
            )
        )

        self.helper.layout = Div(*layout_fields, css_class="row")

    date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        required=False,
        initial=timezone.now,
    )


class TimeEntryForm(forms.ModelForm):
    """Simplified form for Time entries in the invoice formset."""

    class Meta:
        model = Time
        fields = ["date", "hours", "description", "project", "task", "user"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "hours": forms.NumberInput(attrs={"class": "form-control", "step": "0.25"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "project": forms.Select(attrs={"class": "form-control"}),
            "task": forms.Select(attrs={"class": "form-control"}),
            "user": forms.Select(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["date"].initial = timezone.now
        self.fields["description"].required = False
        self.fields["project"].required = False
        self.fields["task"].required = False
        self.fields["user"].required = False


# Create the inline formset for Time entries on Invoice
TimeEntryFormSet = inlineformset_factory(
    Invoice,
    Time,
    form=TimeEntryForm,
    extra=0,  # Number of empty forms to display
    can_delete=True,
    fields=["date", "hours", "description", "project", "task", "user"],
)


class ExpenseForm(forms.ModelForm):
    """Form for expenses (hosting fees, reimbursements) on an invoice."""

    class Meta:
        model = Expense
        fields = ["date", "name", "description", "amount", "cost"]
        labels = {"name": "Item"}
        widgets = {
            "date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d"
            ),
            "name": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "e.g. Hosting"}
            ),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2}),
            "amount": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "cost": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
        }

    def has_changed(self):
        # The blank row is pre-filled with today's date, which never compares
        # equal to its datetime default; ignore it so an untouched row is
        # skipped instead of failing validation.
        return bool(set(self.changed_data) - {"date"})


ExpenseFormSet = inlineformset_factory(
    Invoice,
    Expense,
    form=ExpenseForm,
    extra=1,  # One blank row for adding an expense; left blank, it's ignored
    can_delete=True,
)
