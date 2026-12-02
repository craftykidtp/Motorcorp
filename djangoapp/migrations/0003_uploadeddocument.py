import djangoapp.models
from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("djangoapp", "0002_spare_userprofile"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="UploadedDocument",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("title", models.CharField(max_length=120)),
                ("description", models.CharField(blank=True, max_length=300)),
                ("original_name", models.CharField(max_length=255)),
                (
                    "file",
                    models.FileField(
                        upload_to=djangoapp.models.document_upload_path,
                        validators=[djangoapp.models.validate_document_file],
                    ),
                ),
                (
                    "visibility",
                    models.CharField(
                        choices=[
                            ("private", "Private — only me and administrators"),
                            ("shared", "Shared — visible to signed-in users"),
                        ],
                        default="private",
                        max_length=10,
                    ),
                ),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                (
                    "owner",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="uploaded_documents",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-uploaded_at", "title"],
                "indexes": [
                    models.Index(
                        fields=["visibility", "-uploaded_at"],
                        name="dapp_doc_vis_date_idx",
                    ),
                    models.Index(
                        fields=["owner", "-uploaded_at"],
                        name="dapp_doc_owner_date_idx",
                    ),
                ],
            },
        ),
    ]
