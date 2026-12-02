from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import (
    CustomerMotorcycle, MotorcycleComponent, MotorcycleModel,
    MotorcycleModelComponent, MotorcycleServicePricing, PaymentVerification,
    ServiceAppointment, SparePart, UserProfile, WorkshopService, CustomisationRequest,
)


class MotorcorpPublicAndEngineeringTests(TestCase):
    def setUp(self):
        self.model = MotorcycleModel.objects.create(
            manufacturer="Triumph", model_name="Speed 400", displacement_cc=398,
            category="Roadster",
        )
        self.component = MotorcycleComponent.objects.create(
            slug="engine", name="Engine & crankcase", system="Powertrain",
            description="A model-specific engine assembly.", display_order=1,
        )
        MotorcycleModelComponent.objects.create(
            motorcycle_model=self.model, component=self.component,
        )

    def test_homepage_is_public_and_shows_brand(self):
        response = self.client.get(reverse("landing"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "MOTORCORP")
        self.assertContains(response, "For the love of")

    def test_engineering_page_loads_component_index_from_database(self):
        response = self.client.get(reverse("engineering"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Engine &amp; crankcase")
        self.assertContains(response, "COMPONENT MAP FROM THE MOTORCORP DATABASE")
        self.assertContains(response, "INTERACTIVE 2D BLUEPRINT")
        self.assertNotContains(response, "motorcycle3D")
        self.assertNotContains(response, "GLTFLoader")


    def test_catalogue_renders_bundled_motorcycle_image_path(self):
        self.model.image_url = "/static/images/bikes/triumph_speed_400.webp"
        self.model.save(update_fields=["image_url"])
        response = self.client.get(reverse("catalogue"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "/static/images/bikes/triumph_speed_400.webp")

    def test_custom_department_is_publicly_explorable(self):
        response = self.client.get(reverse("custom_studio"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Make it yours.")
        self.assertContains(response, "Selected colour")


class MotorcorpBookingPaymentTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            username="rider", password="StrongPass123!", email="rider@example.com"
        )
        self.staff = User.objects.create_user(
            username="technician", password="StrongPass123!", email="tech@example.com"
        )
        self.staff.profile.role = UserProfile.Role.STAFF
        self.staff.profile.save()
        self.model = MotorcycleModel.objects.create(
            manufacturer="Triumph", model_name="Speed 400", displacement_cc=398,
            category="Roadster",
        )
        self.bike = CustomerMotorcycle.objects.create(
            owner=self.customer, model=self.model, registration_number="KA01AB1234",
            current_odometer=1200,
        )
        self.service = WorkshopService.objects.create(
            service_code="periodic", name="Periodic service", base_price=Decimal("2500.00"),
            default_token_amount=Decimal("500.00"),
        )
        self.pricing = MotorcycleServicePricing.objects.create(
            motorcycle_model=self.model, service=self.service,
            estimated_price=Decimal("2750.00"), token_amount=Decimal("550.00"),
        )

    def test_customer_booking_snapshots_model_specific_price(self):
        self.client.login(username="rider", password="StrongPass123!")
        response = self.client.post(reverse("appointment_add"), {
            "motorcycle": self.bike.pk,
            "service_pricing": self.pricing.pk,
            "requested_date": date.today().isoformat(),
            "concern": "Periodic maintenance and inspection requested.",
        })
        appointment = ServiceAppointment.objects.get(motorcycle=self.bike)
        self.assertEqual(appointment.quoted_total, Decimal("2750.00"))
        self.assertEqual(appointment.token_amount, Decimal("550.00"))
        self.assertRedirects(response, reverse("payment_submit", args=[appointment.pk]))

    def test_payment_is_pending_until_staff_verifies_and_then_confirms_booking(self):
        appointment = ServiceAppointment.objects.create(
            motorcycle=self.bike, requested_date=date.today(),
            concern="Brake inspection requested.", service_pricing=self.pricing,
            quoted_total=self.pricing.estimated_price, token_amount=self.pricing.token_amount,
        )
        self.client.login(username="rider", password="StrongPass123!")
        response = self.client.post(reverse("payment_submit", args=[appointment.pk]), {
            "amount": "550.00", "upi_reference": "TESTUTR123456789",
        })
        self.assertRedirects(response, reverse("home"))
        payment = PaymentVerification.objects.get(appointment=appointment)
        self.assertEqual(payment.status, PaymentVerification.Status.PENDING)
        self.assertEqual(appointment.status, ServiceAppointment.Status.REQUESTED)

        self.client.logout()
        self.client.login(username="technician", password="StrongPass123!")
        response = self.client.post(reverse("payment_verify", args=[payment.pk]), {
            "action": "verified",
        })
        self.assertRedirects(response, reverse("payment_queue"))
        payment.refresh_from_db()
        appointment.refresh_from_db()
        self.assertEqual(payment.status, PaymentVerification.Status.VERIFIED)
        self.assertEqual(payment.verified_by, self.staff)
        self.assertEqual(appointment.status, ServiceAppointment.Status.CONFIRMED)

    def test_customer_cannot_book_another_customers_motorcycle(self):
        other = User.objects.create_user(
            username="other_rider", password="StrongPass123!", email="other@example.com"
        )
        other_bike = CustomerMotorcycle.objects.create(
            owner=other, model=self.model, registration_number="KA02CD5678",
        )
        self.client.login(username="rider", password="StrongPass123!")
        response = self.client.post(reverse("appointment_add"), {
            "motorcycle": other_bike.pk,
            "service_pricing": self.pricing.pk,
            "requested_date": date.today().isoformat(),
            "concern": "Trying to book somebody else's bike.",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(ServiceAppointment.objects.filter(motorcycle=other_bike).exists())


class MotorcorpInventoryTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="stockstaff", password="StrongPass123!", email="stock@example.com"
        )
        self.staff.profile.role = UserProfile.Role.STAFF
        self.staff.profile.save()
        self.customer = User.objects.create_user(
            username="stockcustomer", password="StrongPass123!", email="customer2@example.com"
        )

    def test_staff_can_create_edit_and_delete_spare_part(self):
        self.client.login(username="stockstaff", password="StrongPass123!")
        response = self.client.post(reverse("workshop_inventory"), {
            "name": "Demo brake pads", "category": "Brakes",
            "unit_price": "850.00", "stock_quantity": "8",
        })
        self.assertRedirects(response, reverse("workshop_inventory"))
        part = SparePart.objects.get(name="Demo brake pads")
        response = self.client.post(reverse("sparepart_edit", args=[part.pk]), {
            "name": "Demo brake pads", "category": "Brakes",
            "unit_price": "900.00", "stock_quantity": "6",
        })
        self.assertRedirects(response, reverse("workshop_inventory"))
        part.refresh_from_db()
        self.assertEqual(part.unit_price, Decimal("900.00"))
        self.client.post(reverse("sparepart_delete", args=[part.pk]))
        self.assertFalse(SparePart.objects.filter(pk=part.pk).exists())

    def test_customer_cannot_access_workshop_inventory(self):
        self.client.login(username="stockcustomer", password="StrongPass123!")
        response = self.client.get(reverse("workshop_inventory"))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_review_and_update_custom_enquiry(self):
        motorcycle_model = MotorcycleModel.objects.create(
            manufacturer="Triumph", model_name="Speed 400", displacement_cc=398,
        )
        bike = CustomerMotorcycle.objects.create(
            owner=self.customer, model=motorcycle_model, registration_number="KA01ZZ9999",
        )
        enquiry = CustomisationRequest.objects.create(
            customer=self.customer, motorcycle=bike, request_type=CustomisationRequest.RequestType.PAINT,
            paint_finish="Metallic", paint_hex="#02A0A0", details="Please discuss a turquoise custom finish.",
        )
        self.client.login(username="stockstaff", password="StrongPass123!")
        response = self.client.get(reverse("custom_request_queue"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "turquoise custom finish")
        response = self.client.post(reverse("custom_request_status", args=[enquiry.pk]), {"status": "reviewing"})
        self.assertRedirects(response, reverse("custom_request_queue"))
        enquiry.refresh_from_db()
        self.assertEqual(enquiry.status, CustomisationRequest.Status.REVIEWING)
