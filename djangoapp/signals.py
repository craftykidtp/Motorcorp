from django.contrib.auth import get_user_model
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import UploadedDocument, UserProfile


@receiver(post_save, sender=get_user_model())
def create_user_profile(sender, instance, created, **kwargs):
    """Create a default Customer profile whenever a Django user is created."""
    if created:
        UserProfile.objects.get_or_create(
            user=instance,
            defaults={
                "role": (
                    UserProfile.Role.ADMIN
                    if instance.is_superuser
                    else UserProfile.Role.CUSTOMER
                )
            },
        )


@receiver(post_delete, sender=UploadedDocument)
def delete_uploaded_document_file(sender, instance, **kwargs):
    """Remove the stored file when its database record is deleted."""
    if instance.file:
        instance.file.delete(save=False)
