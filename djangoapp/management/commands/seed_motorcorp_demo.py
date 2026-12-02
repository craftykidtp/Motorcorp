from datetime import timedelta
from decimal import Decimal
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from djangoapp.models import (
    CustomerMotorcycle, Feedback, MaintenanceItem, MotorcycleComponent, MotorcycleModel,
    MotorcycleServicePricing, PaymentVerification, ServiceAppointment, ServiceRecord,
    ServiceRecordPart, SparePart, UserProfile, CustomisationRequest,
)

class Command(BaseCommand):
    help = "Create clearly labelled synthetic customer, workshop and DBMS demonstration records."

    def handle(self, *args, **options):
        User = get_user_model()
        def user_account(username, email, role, password):
            user, created = User.objects.get_or_create(username=username, defaults={"email": email, "is_active": True})
            if created:
                user.set_password(password)
                user.save()
            else:
                if not user.email:
                    user.email = email
                    user.save(update_fields=["email"])
            UserProfile.objects.update_or_create(user=user, defaults={"role": role})
            return user

        customer = user_account("rider.demo", "rider.demo@example.invalid", UserProfile.Role.CUSTOMER, "MotorcorpRider@2026!")
        staff = user_account("workshop.demo", "workshop.demo@example.invalid", UserProfile.Role.STAFF, "MotorcorpWorkshop@2026!")
        speed = MotorcycleModel.objects.get(manufacturer="Triumph", model_name="Speed 400")
        classic = MotorcycleModel.objects.get(manufacturer="Royal Enfield", model_name="Classic 350")
        today = timezone.localdate()
        bike1, _ = CustomerMotorcycle.objects.update_or_create(
            registration_number="KA03MC2401",
            defaults={"owner": customer, "model": speed, "nickname": "The Roadster", "purchase_date": today - timedelta(days=420), "current_odometer": 12450, "colour": "Phantom Black"},
        )
        bike2, _ = CustomerMotorcycle.objects.update_or_create(
            registration_number="KA05MC3502",
            defaults={"owner": customer, "model": classic, "nickname": "Classic", "purchase_date": today - timedelta(days=280), "current_odometer": 6850, "colour": "Gunmetal Grey"},
        )
        components = {c.slug: c for c in MotorcycleComponent.objects.all()}
        maintenance = [
            (bike1, "Engine oil & filter", "engine", MaintenanceItem.Condition.MONITOR, 13000, "Inspect at the next scheduled service; exact grade must follow the model manual."),
            (bike1, "Brake pads", "brakes", MaintenanceItem.Condition.DUE, None, "Workshop inspection required; replace only if measured wear reaches the model limit."),
            (bike1, "Drive chain", "drivetrain", MaintenanceItem.Condition.MONITOR, 13500, "Check slack, alignment and lubrication."),
            (bike1, "Front tyre", "front-wheel", MaintenanceItem.Condition.GOOD, None, "Inspect tread, pressure and sidewall condition."),
            (bike2, "Engine oil & filter", "engine", MaintenanceItem.Condition.GOOD, 8500, "Service interval is illustrative; confirm from owner's manual."),
            (bike2, "Brake pads", "brakes", MaintenanceItem.Condition.MONITOR, None, "Inspect pad thickness during workshop visit."),
        ]
        for bike, name, slug, condition, due_km, notes in maintenance:
            MaintenanceItem.objects.update_or_create(
                motorcycle=bike, component=components[slug],
                defaults={"item_name": name, "condition": condition, "next_due_odometer": due_km, "notes": notes},
            )

        pending_price = MotorcycleServicePricing.objects.get(motorcycle_model=speed, service__service_code="periodic")
        pending_concern = "Synthetic DBMS demonstration: periodic maintenance and brake inspection."
        pending_defaults = {"requested_date": today + timedelta(days=1),
            "status": ServiceAppointment.Status.REQUESTED, "service_pricing": pending_price,
            "quoted_total": pending_price.estimated_price, "token_amount": pending_price.token_amount}
        pending_ap = ServiceAppointment.objects.filter(motorcycle=bike1, concern=pending_concern).order_by("id").first()
        if pending_ap:
            for field, value in pending_defaults.items(): setattr(pending_ap, field, value)
            pending_ap.save()
        else:
            pending_ap = ServiceAppointment.objects.create(motorcycle=bike1, concern=pending_concern, **pending_defaults)
        PaymentVerification.objects.update_or_create(
            upi_reference="DEMO-NOT-A-REAL-UPI-REF-001",
            defaults={"appointment": pending_ap, "customer": customer, "amount": pending_ap.token_amount,
                      "status": PaymentVerification.Status.PENDING, "verified_by": None, "verified_at": None},
        )

        active_price = MotorcycleServicePricing.objects.get(motorcycle_model=classic, service__service_code="brake-inspection")
        active_concern = "Synthetic DBMS demonstration: inspect front and rear braking system."
        active_defaults = {"requested_date": today,
            "status": ServiceAppointment.Status.IN_PROGRESS, "service_pricing": active_price,
            "quoted_total": active_price.estimated_price, "token_amount": active_price.token_amount}
        active_ap = ServiceAppointment.objects.filter(motorcycle=bike2, concern=active_concern).order_by("id").first()
        if active_ap:
            for field, value in active_defaults.items(): setattr(active_ap, field, value)
            active_ap.save()
        else:
            active_ap = ServiceAppointment.objects.create(motorcycle=bike2, concern=active_concern, **active_defaults)
        PaymentVerification.objects.update_or_create(
            upi_reference="DEMO-NOT-A-REAL-UPI-REF-002",
            defaults={"appointment": active_ap, "customer": customer, "amount": active_ap.token_amount,
                      "status": PaymentVerification.Status.VERIFIED, "verified_by": staff, "verified_at": timezone.now()},
        )

        historic_price = MotorcycleServicePricing.objects.get(motorcycle_model=speed, service__service_code="oil-filter")
        historic_concern = "Synthetic DBMS demonstration: previous oil and filter service."
        historic_defaults = {"requested_date": today - timedelta(days=60),
            "status": ServiceAppointment.Status.COMPLETED, "service_pricing": historic_price,
            "quoted_total": historic_price.estimated_price, "token_amount": historic_price.token_amount}
        old_ap = ServiceAppointment.objects.filter(motorcycle=bike1, concern=historic_concern).order_by("id").first()
        if old_ap:
            for field, value in historic_defaults.items(): setattr(old_ap, field, value)
            old_ap.save()
        else:
            old_ap = ServiceAppointment.objects.create(motorcycle=bike1, concern=historic_concern, **historic_defaults)
        record, _ = ServiceRecord.objects.update_or_create(
            appointment=old_ap,
            defaults={"motorcycle": bike1, "service_date": today - timedelta(days=60), "odometer_reading": 10300,
                      "work_summary": "DEMO RECORD — Engine oil and filter replaced; general inspection completed.",
                      "oil_brand_grade": "Illustrative 10W-40 (verify OEM specification)",
                      "brake_pad_type": "Inspected; not replaced", "brake_fluid_type": "Not changed",
                      "next_service_odometer": 13000, "next_service_date": today + timedelta(days=30), "technician": staff},
        )
        oil = SparePart.objects.get(name="Engine oil 10W-40")
        oil_filter = SparePart.objects.get(name="Oil filter")
        ServiceRecordPart.objects.get_or_create(service_record=record, spare_part=oil, defaults={"quantity": 1, "unit_price_at_service": oil.unit_price})
        ServiceRecordPart.objects.get_or_create(service_record=record, spare_part=oil_filter, defaults={"quantity": 1, "unit_price_at_service": oil_filter.unit_price})
        CustomisationRequest.objects.get_or_create(
            customer=customer, motorcycle=bike1, request_type=CustomisationRequest.RequestType.PAINT,
            details="DEMO REQUEST — Please discuss a satin turquoise tank finish and compatible trim accents.",
            defaults={"paint_finish": "Satin", "paint_hex": "#02A0A0", "status": CustomisationRequest.Status.REVIEWING},
        )
        Feedback.objects.get_or_create(motorcycle=bike1, rating=5,
            message="DEMO FEEDBACK — Clear service notes and a helpful workshop update.")

        self.stdout.write(self.style.SUCCESS("Demo data ready: 2 demo users, 2 customer motorcycles, maintenance items, 3 appointments, 2 payment states, 1 service record, parts usage, custom request and feedback."))
        self.stdout.write(self.style.WARNING("All DEMO UPI references and sample customer/maintenance data are synthetic. Do not treat them as real payments or manufacturer maintenance guidance."))
