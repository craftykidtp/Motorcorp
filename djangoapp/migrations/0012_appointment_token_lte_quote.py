from django.db import migrations, models
from django.db.models import F, Q


def repair_legacy_quote_snapshots(apps, schema_editor):
    Appointment = apps.get_model("djangoapp", "ServiceAppointment")
    database = schema_editor.connection.alias
    Appointment.objects.using(database).filter(token_amount__gt=F("quoted_total")).update(quoted_total=F("token_amount"))


class Migration(migrations.Migration):
    dependencies = [("djangoapp", "0011_sparepart_inventory_constraint")]

    operations = [
        migrations.RunPython(repair_legacy_quote_snapshots, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="serviceappointment",
            constraint=models.CheckConstraint(
                condition=Q(token_amount__lte=F("quoted_total")),
                name="appointment_token_lte_quote",
            ),
        ),
    ]
