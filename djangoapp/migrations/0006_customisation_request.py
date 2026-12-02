from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0005_motorcorp_domain"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="CustomisationRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("request_type", models.CharField(choices=[("paint", "Paint and finish"), ("wheels", "Wheels and tyres"), ("ergonomics", "Ergonomics"), ("performance", "Performance parts"), ("full_build", "Custom build consultation")], max_length=16)),
                ("paint_finish", models.CharField(blank=True, max_length=40)),
                ("paint_hex", models.CharField(blank=True, max_length=7)),
                ("details", models.TextField(max_length=1000)),
                ("status", models.CharField(choices=[("received", "Received"), ("reviewing", "Under review"), ("quoted", "Quotation prepared"), ("approved", "Approved"), ("completed", "Completed"), ("declined", "Declined")], default="received", max_length=12)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="customisation_requests", to=settings.AUTH_USER_MODEL)),
                ("motorcycle", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="customisation_requests", to="djangoapp.customermotorcycle")),
            ],
            options={"ordering": ["-created_at"]},
        ),
    ]
