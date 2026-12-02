from getpass import getpass
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from djangoapp.models import UserProfile

class Command(BaseCommand):
    help = "Create or securely set the dedicated Motorcorp administrator account (username: admin)."
    def handle(self, *args, **options):
        User = get_user_model()
        username = "admin"
        user = User.objects.filter(username=username).first()
        if user and not user.is_superuser:
            raise CommandError("An account named 'admin' already exists but is not a superuser. Rename or review it before proceeding.")
        if user and user.is_superuser:
            UserProfile.objects.update_or_create(user=user, defaults={"role": UserProfile.Role.ADMIN})
            self.stdout.write(self.style.SUCCESS("Existing Motorcorp administrator 'admin' is ready; password unchanged."))
            return
        password = getpass("Set password for Motorcorp admin: ")
        confirm = getpass("Confirm password: ")
        if len(password) < 12 or password != confirm:
            raise CommandError("Passwords must match and contain at least 12 characters.")
        with transaction.atomic():
            if user is None:
                user = User(username=username, is_staff=True, is_superuser=True, is_active=True)
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.set_password(password)
            user.save()
            UserProfile.objects.update_or_create(user=user, defaults={"role": UserProfile.Role.ADMIN})
        self.stdout.write(self.style.SUCCESS("Motorcorp administrator account 'admin' is ready."))
