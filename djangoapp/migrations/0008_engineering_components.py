from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0007_payment_verification"),
    ]
    operations = [
        migrations.CreateModel(
            name="MotorcycleComponent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("slug", models.SlugField(max_length=50, unique=True)),
                ("name", models.CharField(max_length=100)),
                ("system", models.CharField(max_length=80)),
                ("description", models.TextField(max_length=700)),
                ("display_order", models.PositiveSmallIntegerField(default=0)),
            ],
            options={"ordering": ["display_order", "name"]},
        ),
        migrations.CreateModel(
            name="MotorcycleModelComponent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("recommended_interval_km", models.PositiveIntegerField(blank=True, null=True)),
                ("recommended_interval_months", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("model_notes", models.CharField(blank=True, max_length=240)),
                ("component", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="model_specs", to="djangoapp.motorcyclecomponent")),
                ("motorcycle_model", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="component_specs", to="djangoapp.motorcyclemodel")),
            ],
            options={"ordering": ["motorcycle_model__manufacturer", "motorcycle_model__model_name", "component__display_order"]},
        ),
        migrations.AddField(
            model_name="maintenanceitem",
            name="component",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="maintenance_items", to="djangoapp.motorcyclecomponent"),
        ),
        migrations.AddConstraint(
            model_name="motorcyclemodelcomponent",
            constraint=models.UniqueConstraint(fields=("motorcycle_model", "component"), name="uniq_model_component_spec"),
        ),
        migrations.AddConstraint(
            model_name="motorcyclemodelcomponent",
            constraint=models.CheckConstraint(condition=models.Q(("recommended_interval_km__isnull", True), ("recommended_interval_km__gt", 0), _connector="OR"), name="mc_spec_km_pos"),
        ),
        migrations.AddConstraint(
            model_name="motorcyclemodelcomponent",
            constraint=models.CheckConstraint(condition=models.Q(("recommended_interval_months__isnull", True), ("recommended_interval_months__gt", 0), _connector="OR"), name="mc_spec_month_pos"),
        ),
        migrations.AddConstraint(
            model_name="maintenanceitem",
            constraint=models.UniqueConstraint(condition=models.Q(("component__isnull", False)), fields=("motorcycle", "component"), name="uniq_bike_component"),
        ),
    ]
