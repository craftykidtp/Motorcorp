from decimal import Decimal
from django.db import migrations, models
import django.db.models.deletion
import django.db.models.expressions


class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0008_engineering_components"),
    ]

    operations = [
        migrations.AddField(
            model_name="motorcyclemodel",
            name="catalogue_image",
            field=models.ImageField(blank=True, null=True, upload_to="catalogue/bikes/"),
        ),
        migrations.CreateModel(
            name="WorkshopService",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("service_code", models.SlugField(max_length=40, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("description", models.TextField(blank=True, max_length=600)),
                ("base_price", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=9)),
                ("default_token_amount", models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=8)),
                ("is_active", models.BooleanField(default=True)),
                ("display_order", models.PositiveSmallIntegerField(default=0)),
            ],
            options={"ordering": ["display_order", "name"]},
        ),
        migrations.AddConstraint(
            model_name="workshopservice",
            constraint=models.CheckConstraint(condition=models.Q(("base_price__gte", 0)), name="workshop_service_price_nonnegative"),
        ),
        migrations.AddConstraint(
            model_name="workshopservice",
            constraint=models.CheckConstraint(condition=models.Q(("default_token_amount__gte", 0)), name="workshop_service_token_nonnegative"),
        ),
        migrations.AddConstraint(
            model_name="workshopservice",
            constraint=models.CheckConstraint(
                condition=models.Q(default_token_amount__lte=django.db.models.expressions.F("base_price")),
                name="workshop_service_token_lte_price",
            ),
        ),
        migrations.CreateModel(
            name="MotorcycleServicePricing",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("estimated_price", models.DecimalField(decimal_places=2, max_digits=9)),
                ("token_amount", models.DecimalField(decimal_places=2, max_digits=8)),
                ("is_active", models.BooleanField(default=True)),
                ("motorcycle_model", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="service_prices", to="djangoapp.motorcyclemodel")),
                ("service", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="model_prices", to="djangoapp.workshopservice")),
            ],
            options={"ordering": ["motorcycle_model__manufacturer", "motorcycle_model__model_name", "service__display_order"]},
        ),
        migrations.AddConstraint(
            model_name="motorcycleservicepricing",
            constraint=models.UniqueConstraint(fields=("motorcycle_model", "service"), name="uniq_model_service_price"),
        ),
        migrations.AddConstraint(
            model_name="motorcycleservicepricing",
            constraint=models.CheckConstraint(condition=models.Q(("estimated_price__gte", 0)), name="model_service_price_nonnegative"),
        ),
        migrations.AddConstraint(
            model_name="motorcycleservicepricing",
            constraint=models.CheckConstraint(condition=models.Q(("token_amount__gte", 0)), name="model_service_token_nonnegative"),
        ),
        migrations.AddConstraint(
            model_name="motorcycleservicepricing",
            constraint=models.CheckConstraint(
                condition=models.Q(token_amount__lte=django.db.models.expressions.F("estimated_price")),
                name="model_service_token_lte_price",
            ),
        ),
        migrations.AddField(
            model_name="serviceappointment",
            name="quoted_total",
            field=models.DecimalField(decimal_places=2, default=Decimal("0"), max_digits=9),
        ),
        migrations.AddField(
            model_name="serviceappointment",
            name="service_pricing",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="appointments", to="djangoapp.motorcycleservicepricing"),
        ),
    ]
