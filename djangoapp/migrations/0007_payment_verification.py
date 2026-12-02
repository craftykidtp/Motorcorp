from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0006_customisation_request"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="PaymentVerification",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("amount", models.DecimalField(decimal_places=2, max_digits=8)),
                ("upi_reference", models.CharField(max_length=80)),
                ("status", models.CharField(choices=[("pending", "Awaiting staff verification"), ("verified", "Verified"), ("rejected", "Not verified")], default="pending", max_length=10)),
                ("submitted_at", models.DateTimeField(auto_now_add=True)),
                ("verified_at", models.DateTimeField(blank=True, null=True)),
                ("appointment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="payment_submissions", to="djangoapp.serviceappointment")),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="payment_submissions", to=settings.AUTH_USER_MODEL)),
                ("verified_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="verified_motorcorp_payments", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-submitted_at"]},
        ),
        migrations.AddConstraint(model_name="paymentverification", constraint=models.CheckConstraint(condition=models.Q(("amount__gt", 0)), name="payment_amount_positive")),
        migrations.AddConstraint(model_name="paymentverification", constraint=models.UniqueConstraint(fields=("upi_reference",), name="uniq_motorcorp_upi_reference")),
    ]
