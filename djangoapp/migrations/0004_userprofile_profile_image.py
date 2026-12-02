from django.db import migrations, models
import djangoapp.models


class Migration(migrations.Migration):
    dependencies = [("djangoapp", "0003_uploadeddocument")]

    operations = [
        migrations.AddField(
            model_name="userprofile",
            name="profile_image",
            field=models.ImageField(blank=True, null=True, upload_to=djangoapp.models.profile_image_upload_path, validators=[djangoapp.models.validate_profile_image]),
        ),
    ]
