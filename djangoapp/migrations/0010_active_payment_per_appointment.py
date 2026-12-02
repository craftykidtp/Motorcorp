from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0009_model_images_service_pricing"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="paymentverification",
            constraint=models.UniqueConstraint(
                fields=("appointment",),
                condition=models.Q(status__in=["pending", "verified"]),
                name="one_active_payment_per_appointment",
            ),
        ),
    ]
