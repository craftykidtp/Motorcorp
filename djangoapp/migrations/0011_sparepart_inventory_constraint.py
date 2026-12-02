from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0010_active_payment_per_appointment"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="sparepart",
            options={"ordering": ["category", "name"]},
        ),
        migrations.AddConstraint(
            model_name="sparepart",
            constraint=models.CheckConstraint(
                condition=models.Q(("unit_price__gte", 0)),
                name="spare_part_price_nonnegative",
            ),
        ),
    ]
