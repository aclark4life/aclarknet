import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("db", "0004_agreements"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # A rename rather than delete-and-create, so existing records survive.
        migrations.RenameModel(old_name="TermsOfService", new_name="TaskOrder"),
        migrations.AlterModelOptions(
            name="taskorder",
            options={
                "abstract": False,
                "ordering": ["-effective_date", "name"],
                "verbose_name": "task order",
                "verbose_name_plural": "task orders",
            },
        ),
        migrations.AlterField(
            model_name="taskorder",
            name="project",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="task_orders",
                to="db.project",
            ),
        ),
        migrations.AlterField(
            model_name="taskorder",
            name="user",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="task_orders",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
