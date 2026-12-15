from django.urls import include, path

# Company Views
from .views import (
    CompanyCopyView,
    CompanyCreateView,
    CompanyDeleteView,
    CompanyDetailView,
    CompanyListView,
    CompanyUpdateView,
)

# Time Views
from .views import (
    TimeCopyView,
    TimeCreateView,
    TimeDeleteView,
    TimeDetailView,
    TimeListView,
    TimeUpdateView,
)

# Task Views
from .views import (
    TaskCopyView,
    TaskCreateView,
    TaskDeleteView,
    TaskDetailView,
    TaskListView,
    TaskUpdateView,
)

# Project Views
from .views import (
    ProjectCopyView,
    ProjectCreateView,
    ProjectDeleteView,
    ProjectDetailView,
    ProjectListView,
    ProjectUpdateView,
)

# Contact Views
from .views import (
    ContactCopyView,
    ContactCreateView,
    ContactDeleteView,
    ContactDetailView,
    ContactListView,
    ContactUpdateView,
)

# Note Views
from .views import (
    NoteAddToObjectView,
    NoteCopyView,
    NoteCreateView,
    NoteDeleteView,
    NoteDetailView,
    NoteListFullScreen,
    NoteListView,
    NoteUpdateView,
)

# Client Views
from .views import (
    ClientCopyView,
    ClientCreateView,
    ClientDeleteView,
    ClientDetailView,
    ClientListView,
    ClientUpdateView,
)

# Invoice Views
from .views import (
    InvoiceCopyView,
    InvoiceCreateView,
    InvoiceDeleteView,
    InvoiceDetailView,
    InvoiceExportPDFView,
    InvoiceListView,
    InvoiceMarkPaidView,
    InvoiceUpdateView,
)

# Agreement Views
from .views import (
    StatementOfWorkCopyView,
    StatementOfWorkCreateView,
    StatementOfWorkDeleteView,
    StatementOfWorkDetailView,
    StatementOfWorkListView,
    StatementOfWorkUpdateView,
    TermsOfServiceCopyView,
    TermsOfServiceCreateView,
    TermsOfServiceDeleteView,
    TermsOfServiceDetailView,
    TermsOfServiceListView,
    TermsOfServiceUpdateView,
)

# Payment Views
from .views import (
    CreateCheckoutSessionView,
    PaymentSuccessView,
    PublicInvoicePaymentView,
    StripeWebhookView,
)

# Other Views
from .views import DashboardView
from .views import AnalyticsView
from .views import SearchView
from .views import trigger_500
from .views import update_related_entries
from .views import update_selected_entries
from .views import time_api_invoice, time_api_project, time_api_task


urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
]

urlpatterns += [
    path("analytics/", AnalyticsView.as_view(), name="analytics"),
]

urlpatterns += [
    path("accounts/", include("allauth.socialaccount.providers.github.urls")),
]

urlpatterns += [
    path("search", SearchView.as_view(), name="search_index"),
]

urlpatterns += [
    path("company", CompanyListView.as_view(), name="company_index"),
    path("company", CompanyListView.as_view(), name="company_cancel"),
    path("company/create/", CompanyCreateView.as_view(), name="company_create"),
    path("company/<object_id:pk>/", CompanyDetailView.as_view(), name="company_view"),
    path(
        "company/<object_id:pk>/update/",
        CompanyUpdateView.as_view(),
        name="company_edit",
    ),
    path(
        "company/<object_id:pk>/delete/",
        CompanyDeleteView.as_view(),
        name="company_delete",
    ),
    path(
        "company/<object_id:pk>/copy/", CompanyCopyView.as_view(), name="company_copy"
    ),
]

urlpatterns += [
    path("time", TimeListView.as_view(), name="time_index"),
    path("time", TimeListView.as_view(), name="time_cancel"),
    path("time/create/", TimeCreateView.as_view(), name="time_create"),
    path("time/<object_id:pk>/", TimeDetailView.as_view(), name="time_view"),
    path("time/<object_id:pk>/update/", TimeUpdateView.as_view(), name="time_edit"),
    path("time/<object_id:pk>/delete/", TimeDeleteView.as_view(), name="time_delete"),
    path("time/<object_id:pk>/copy/", TimeCopyView.as_view(), name="time_copy"),
]

urlpatterns += [
    path("task", TaskListView.as_view(), name="task_index"),
    path("task", TaskListView.as_view(), name="task_cancel"),
    path("task/create/", TaskCreateView.as_view(), name="task_create"),
    path("task/<object_id:pk>/", TaskDetailView.as_view(), name="task_view"),
    path("task/<object_id:pk>/update/", TaskUpdateView.as_view(), name="task_edit"),
    path("task/<object_id:pk>/delete/", TaskDeleteView.as_view(), name="task_delete"),
    path("task/<object_id:pk>/copy/", TaskCopyView.as_view(), name="task_copy"),
]

urlpatterns += [
    path("project", ProjectListView.as_view(), name="project_index"),
    path("project", ProjectListView.as_view(), name="project_cancel"),
    path("project/create/", ProjectCreateView.as_view(), name="project_create"),
    path("project/<object_id:pk>/", ProjectDetailView.as_view(), name="project_view"),
    path(
        "project/<object_id:pk>/update/",
        ProjectUpdateView.as_view(),
        name="project_edit",
    ),
    path(
        "project/<object_id:pk>/delete/",
        ProjectDeleteView.as_view(),
        name="project_delete",
    ),
    path(
        "project/<object_id:pk>/copy/", ProjectCopyView.as_view(), name="project_copy"
    ),
]

urlpatterns += [
    path("contact", ContactListView.as_view(), name="contact_index"),
    path("contact", ContactListView.as_view(), name="contact_cancel"),
    path("contact/create/", ContactCreateView.as_view(), name="contact_create"),
    path("contact/<object_id:pk>/", ContactDetailView.as_view(), name="contact_view"),
    path(
        "contact/<object_id:pk>/update/",
        ContactUpdateView.as_view(),
        name="contact_edit",
    ),
    path(
        "contact/<object_id:pk>/delete/",
        ContactDeleteView.as_view(),
        name="contact_delete",
    ),
    path(
        "contact/<object_id:pk>/copy/", ContactCopyView.as_view(), name="contact_copy"
    ),
]

urlpatterns += [
    path("note", NoteListView.as_view(), name="note_index"),
    path("note", NoteListView.as_view(), name="note_cancel"),
    path("note/fullscreen", NoteListFullScreen.as_view(), name="note-fullscreen"),
    path("note/create/", NoteCreateView.as_view(), name="note_create"),
    path(
        "note/add-to-object/", NoteAddToObjectView.as_view(), name="note_add_to_object"
    ),
    path("note/<object_id:pk>/", NoteDetailView.as_view(), name="note_view"),
    path("note/<object_id:pk>/update/", NoteUpdateView.as_view(), name="note_edit"),
    path("note/<object_id:pk>/delete/", NoteDeleteView.as_view(), name="note_delete"),
    path("note/<object_id:pk>/copy/", NoteCopyView.as_view(), name="note_copy"),
]

urlpatterns += [
    path("client", ClientListView.as_view(), name="client_index"),
    path("client", ClientListView.as_view(), name="client_cancel"),
    path("client/create/", ClientCreateView.as_view(), name="client_create"),
    path("client/<object_id:pk>/", ClientDetailView.as_view(), name="client_view"),
    path(
        "client/<object_id:pk>/update/", ClientUpdateView.as_view(), name="client_edit"
    ),
    path(
        "client/<object_id:pk>/delete/",
        ClientDeleteView.as_view(),
        name="client_delete",
    ),
    path("client/<object_id:pk>/copy/", ClientCopyView.as_view(), name="client_copy"),
]

urlpatterns += [
    path("invoice/", InvoiceListView.as_view(), name="invoice_index"),
    path("invoice/", InvoiceListView.as_view(), name="invoice_cancel"),
    path("invoice/create/", InvoiceCreateView.as_view(), name="invoice_create"),
    path("invoice/<object_id:pk>/", InvoiceDetailView.as_view(), name="invoice_view"),
    path(
        "invoice/<object_id:pk>/update/",
        InvoiceUpdateView.as_view(),
        name="invoice_edit",
    ),
    path(
        "invoice/<object_id:pk>/delete/",
        InvoiceDeleteView.as_view(),
        name="invoice_delete",
    ),
    path(
        "invoice/<object_id:pk>/copy/", InvoiceCopyView.as_view(), name="invoice_copy"
    ),
    path(
        "invoice/<object_id:pk>/mark-paid/",
        InvoiceMarkPaidView.as_view(),
        name="invoice_mark_paid",
    ),
    path(
        "invoice/export-pdf/<object_id:object_id>",
        InvoiceExportPDFView.as_view(),
        name="invoice_export_pdf",
    ),
]

urlpatterns += [
    path("sow/", StatementOfWorkListView.as_view(), name="statementofwork_index"),
    path("sow/", StatementOfWorkListView.as_view(), name="statementofwork_cancel"),
    path(
        "sow/create/",
        StatementOfWorkCreateView.as_view(),
        name="statementofwork_create",
    ),
    path(
        "sow/<object_id:pk>/",
        StatementOfWorkDetailView.as_view(),
        name="statementofwork_view",
    ),
    path(
        "sow/<object_id:pk>/update/",
        StatementOfWorkUpdateView.as_view(),
        name="statementofwork_edit",
    ),
    path(
        "sow/<object_id:pk>/delete/",
        StatementOfWorkDeleteView.as_view(),
        name="statementofwork_delete",
    ),
    path(
        "sow/<object_id:pk>/copy/",
        StatementOfWorkCopyView.as_view(),
        name="statementofwork_copy",
    ),
]

urlpatterns += [
    path("tos/", TermsOfServiceListView.as_view(), name="termsofservice_index"),
    path("tos/", TermsOfServiceListView.as_view(), name="termsofservice_cancel"),
    path(
        "tos/create/", TermsOfServiceCreateView.as_view(), name="termsofservice_create"
    ),
    path(
        "tos/<object_id:pk>/",
        TermsOfServiceDetailView.as_view(),
        name="termsofservice_view",
    ),
    path(
        "tos/<object_id:pk>/update/",
        TermsOfServiceUpdateView.as_view(),
        name="termsofservice_edit",
    ),
    path(
        "tos/<object_id:pk>/delete/",
        TermsOfServiceDeleteView.as_view(),
        name="termsofservice_delete",
    ),
    path(
        "tos/<object_id:pk>/copy/",
        TermsOfServiceCopyView.as_view(),
        name="termsofservice_copy",
    ),
]

urlpatterns += [
    path("update-selected/", update_selected_entries, name="update-selected"),
]

urlpatterns += [
    path("update-related/", update_related_entries, name="update-related"),
]

urlpatterns += [
    path("time/api/invoice/<str:pk>/", time_api_invoice, name="time_api_invoice"),
    path("time/api/project/<str:pk>/", time_api_project, name="time_api_project"),
    path("time/api/task/<str:pk>/", time_api_task, name="time_api_task"),
]

urlpatterns += [
    path("search/", SearchView.as_view(), name="search"),
]

# Payment URLs
urlpatterns += [
    path(
        "payment/invoice/<object_id:invoice_id>/",
        PublicInvoicePaymentView.as_view(),
        name="public_invoice_payment",
    ),
    path(
        "payment/create-checkout-session/<object_id:invoice_id>/",
        CreateCheckoutSessionView.as_view(),
        name="create_checkout_session",
    ),
    path(
        "payment/success/",
        PaymentSuccessView.as_view(),
        name="payment_success",
    ),
    path(
        "payment/webhook/",
        StripeWebhookView.as_view(),
        name="stripe_webhook",
    ),
]

urlpatterns += [path("trigger_500/", trigger_500, name="trigger_500")]

handler403 = "db.views.custom_403"
handler404 = "db.views.custom_404"
handler500 = "db.views.custom_500"
