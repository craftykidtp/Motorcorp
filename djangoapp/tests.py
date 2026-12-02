import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Spare, UploadedDocument, UserProfile


class AuthenticationAndRoleTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            username="customer1",
            email="customer@example.com",
            password="StrongPass123!",
        )
        self.staff = User.objects.create_user(
            username="staff1",
            email="staff@example.com",
            password="StrongPass123!",
        )
        self.other_staff = User.objects.create_user(
            username="staff2",
            email="staff2@example.com",
            password="StrongPass123!",
        )
        self.admin = User.objects.create_superuser(
            username="admin1",
            email="admin@example.com",
            password="StrongPass123!",
        )

        self.customer.profile.role = UserProfile.Role.CUSTOMER
        self.customer.profile.save()
        self.staff.profile.role = UserProfile.Role.STAFF
        self.staff.profile.save()
        self.other_staff.profile.role = UserProfile.Role.STAFF
        self.other_staff.profile.save()

        self.staff_spare = Spare.objects.create(
            name="Brake Pad",
            category="Brakes",
            price="500.00",
            stock="In Stock",
            owner=self.staff,
        )
        self.other_spare = Spare.objects.create(
            name="Helmet",
            category="Safety",
            price="2500.00",
            stock="In Stock",
            owner=self.other_staff,
        )

    def test_superuser_gets_administrator_role(self):
        self.assertEqual(self.admin.profile.role, UserProfile.Role.ADMIN)

    def test_public_signup_creates_customer_role(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "newcustomer",
                "first_name": "New",
                "last_name": "Customer",
                "email": "newcustomer@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("login"))
        new_user = User.objects.get(username="newcustomer")
        self.assertEqual(new_user.profile.role, UserProfile.Role.CUSTOMER)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_customer_can_view_inventory_but_cannot_add(self):
        self.client.login(username="customer1", password="StrongPass123!")
        response = self.client.get(reverse("spares"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Brake Pad")

        response = self.client.post(
            reverse("spares"),
            {
                "name": "New Tyre",
                "category": "Tyres",
                "price": "1200.00",
                "stock": "In Stock",
            },
        )
        self.assertEqual(response.status_code, 403)
        self.assertFalse(Spare.objects.filter(name="New Tyre").exists())

    def test_staff_can_add_and_manage_own_spares(self):
        self.client.login(username="staff1", password="StrongPass123!")
        response = self.client.post(
            reverse("spares"),
            {
                "name": "Chain Kit",
                "category": "Transmission",
                "price": "1800.00",
                "stock": "In Stock",
            },
        )
        self.assertRedirects(response, reverse("spares"))
        chain_kit = Spare.objects.get(name="Chain Kit")
        self.assertEqual(chain_kit.owner, self.staff)

        response = self.client.get(reverse("edit", args=[self.staff_spare.id]))
        self.assertEqual(response.status_code, 200)

        response = self.client.get(reverse("edit", args=[self.other_spare.id]))
        self.assertEqual(response.status_code, 403)

    def test_staff_cannot_delete_another_staff_members_spare(self):
        self.client.login(username="staff1", password="StrongPass123!")
        response = self.client.post(reverse("delete", args=[self.other_spare.id]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Spare.objects.filter(pk=self.other_spare.pk).exists())

    def test_admin_can_manage_another_users_spare(self):
        self.client.login(username="admin1", password="StrongPass123!")
        response = self.client.get(reverse("edit", args=[self.other_spare.id]))
        self.assertEqual(response.status_code, 200)

        response = self.client.post(reverse("delete", args=[self.other_spare.id]))
        self.assertRedirects(response, reverse("spares"))
        self.assertFalse(Spare.objects.filter(pk=self.other_spare.pk).exists())

    def test_logout_is_post_only_and_logs_user_out(self):
        self.client.login(username="customer1", password="StrongPass123!")
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("landing"))
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)


class DocumentCentreTests(TestCase):
    def setUp(self):
        self.media_dir = tempfile.mkdtemp(prefix="motorcorp-test-media-")
        self.media_settings = override_settings(MEDIA_ROOT=self.media_dir)
        self.media_settings.enable()

        self.owner = User.objects.create_user(
            username="fileowner", password="StrongPass123!", email="owner@example.com"
        )
        self.other_user = User.objects.create_user(
            username="fileviewer", password="StrongPass123!", email="viewer@example.com"
        )
        self.admin = User.objects.create_superuser(
            username="fileadmin", password="StrongPass123!", email="admin@example.com"
        )

    def tearDown(self):
        self.media_settings.disable()
        shutil.rmtree(self.media_dir, ignore_errors=True)

    @staticmethod
    def make_upload(name="service-manual.txt", content=b"Motorcorp service manual"):
        return SimpleUploadedFile(name, content, content_type="text/plain")

    def upload_as_owner(self, visibility="private", name="service-manual.txt"):
        self.client.login(username="fileowner", password="StrongPass123!")
        return self.client.post(
            reverse("documents"),
            {
                "title": "Service Manual",
                "description": "Workshop reference document",
                "visibility": visibility,
                "file": self.make_upload(name=name),
            },
        )

    def test_authenticated_user_can_upload_and_download_a_file(self):
        response = self.upload_as_owner()
        self.assertRedirects(response, reverse("documents"))

        document = UploadedDocument.objects.get(title="Service Manual")
        self.assertEqual(document.owner, self.owner)
        self.assertEqual(document.original_name, "service-manual.txt")
        self.assertTrue(document.file.storage.exists(document.file.name))

        download = self.client.get(reverse("document_download", args=[document.pk]))
        self.assertEqual(download.status_code, 200)
        self.assertIn("attachment", download["Content-Disposition"])
        self.assertIn("service-manual.txt", download["Content-Disposition"])
        self.assertEqual(b"".join(download.streaming_content), b"Motorcorp service manual")

    def test_private_file_is_not_visible_or_downloadable_by_another_user(self):
        self.upload_as_owner(visibility="private")
        document = UploadedDocument.objects.get(title="Service Manual")

        self.client.logout()
        self.client.login(username="fileviewer", password="StrongPass123!")
        library = self.client.get(reverse("documents"))
        self.assertNotContains(library, "Service Manual")
        download = self.client.get(reverse("document_download", args=[document.pk]))
        self.assertEqual(download.status_code, 403)

    def test_shared_file_can_be_viewed_and_downloaded_by_signed_in_users(self):
        self.upload_as_owner(visibility="shared")
        document = UploadedDocument.objects.get(title="Service Manual")

        self.client.logout()
        self.client.login(username="fileviewer", password="StrongPass123!")
        library = self.client.get(reverse("documents"))
        self.assertContains(library, "Service Manual")
        download = self.client.get(reverse("document_download", args=[document.pk]))
        self.assertEqual(download.status_code, 200)
        self.assertEqual(b"".join(download.streaming_content), b"Motorcorp service manual")

    def test_only_owner_or_administrator_can_delete_a_document(self):
        self.upload_as_owner(visibility="shared")
        document = UploadedDocument.objects.get(title="Service Manual")
        stored_name = document.file.name
        storage = document.file.storage

        self.client.logout()
        self.client.login(username="fileviewer", password="StrongPass123!")
        denied = self.client.post(reverse("document_delete", args=[document.pk]))
        self.assertEqual(denied.status_code, 403)
        self.assertTrue(UploadedDocument.objects.filter(pk=document.pk).exists())

        self.client.logout()
        self.client.login(username="fileowner", password="StrongPass123!")
        deleted = self.client.post(reverse("document_delete", args=[document.pk]))
        self.assertRedirects(deleted, reverse("documents"))
        self.assertFalse(UploadedDocument.objects.filter(pk=document.pk).exists())
        self.assertFalse(storage.exists(stored_name))

    def test_administrator_can_download_and_delete_private_documents(self):
        self.upload_as_owner(visibility="private")
        document = UploadedDocument.objects.get(title="Service Manual")

        self.client.logout()
        self.client.login(username="fileadmin", password="StrongPass123!")
        self.assertEqual(
            self.client.get(reverse("document_download", args=[document.pk])).status_code,
            200,
        )
        self.assertEqual(
            self.client.post(reverse("document_delete", args=[document.pk])).status_code,
            302,
        )
        self.assertFalse(UploadedDocument.objects.filter(pk=document.pk).exists())

    def test_unsupported_file_type_is_rejected(self):
        self.client.login(username="fileowner", password="StrongPass123!")
        response = self.client.post(
            reverse("documents"),
            {
                "title": "Unexpected file",
                "description": "Should not be accepted",
                "visibility": "private",
                "file": self.make_upload(name="payload.exe", content=b"not executable"),
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(UploadedDocument.objects.filter(title="Unexpected file").exists())
        self.assertContains(response, "Unsupported file type")

    def test_oversized_file_is_rejected(self):
        self.client.login(username="fileowner", password="StrongPass123!")
        large_file = self.make_upload(
            name="oversized.txt", content=b"x" * (10 * 1024 * 1024 + 1)
        )
        response = self.client.post(
            reverse("documents"),
            {
                "title": "Too large",
                "description": "Should be rejected",
                "visibility": "private",
                "file": large_file,
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(UploadedDocument.objects.filter(title="Too large").exists())
        self.assertContains(response, "Maximum upload size is 10 MB")

    def test_document_centre_requires_login(self):
        response = self.client.get(reverse("documents"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)
