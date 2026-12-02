from decimal import Decimal, ROUND_HALF_UP
from django.core.management.base import BaseCommand
from djangoapp.models import (
    MotorcycleModel, SparePart, MotorcycleComponent, MotorcycleModelComponent,
    WorkshopService, MotorcycleServicePricing,
)


class Command(BaseCommand):
    help = "Seed Motorcorp's illustrative motorcycle, component, workshop-service and spare-part catalogues."

    def handle(self, *args, **kwargs):
        bikes = [
            ("Triumph", "Speed 400", 398, "Roadster", "triumph_speed_400.webp"),
            ("Triumph", "Scrambler 400 X", 398, "Scrambler", "triumph_scrambler_400x.webp"),
            ("Royal Enfield", "Classic 350", 349, "Roadster", "royal_enfield_classic_350.webp"),
            ("Royal Enfield", "Continental GT 650", 648, "Cafe Racer", "royal_enfield_continental_gt_650.webp"),
            ("Royal Enfield", "Himalayan 450", 452, "Adventure", "royal_enfield_himalayan_450.webp"),
            ("KTM", "390 Duke", 399, "Naked", "ktm_390_duke.webp"),
            ("KTM", "RC 390", 373, "Sport", "ktm_rc_390.webp"),
            ("Yamaha", "MT-15", 155, "Naked", "yamaha_mt15.webp"),
            ("TVS", "Apache RTR 310", 312, "Naked", "tvs_apache_rtr310.webp"),
            ("BMW", "G 310 R", 313, "Naked", "bmw_g310r.webp"),
        ]
        models = []
        for make, name, cc, category, image_name in bikes:
            bike, _ = MotorcycleModel.objects.update_or_create(
                manufacturer=make, model_name=name, displacement_cc=cc,
                defaults={
                    "category": category,
                    # These are local static assets bundled with the project; no manual upload is needed.
                    "image_url": f"/static/images/bikes/{image_name}",
                },
            )
            models.append(bike)

        components = [
            ("frame", "Main frame", "Chassis / structure", "The central structure connects the steering head, engine mounts, swingarm pivot and seating area. Frame geometry influences rigidity, packaging and handling.", 1),
            ("engine", "Engine & crankcase", "Powertrain", "The engine converts fuel energy into mechanical output. The crankcase supports internal rotating parts; lubrication and cooling specifications are model-specific.", 2),
            ("tank", "Fuel tank", "Fuel system", "Stores fuel and feeds the fuel-delivery system. Tank capacity, venting, pump and hose layouts vary between models.", 3),
            ("front-fork", "Front fork", "Front suspension", "Guides the front wheel and absorbs road inputs. Fork seals, oil, alignment and steering-head bearings require model-specific inspection.", 4),
            ("front-wheel", "Front wheel & tyre", "Front wheels / tyres", "The rim, spokes or cast structure, hub and tyre form the rolling assembly. Check approved tyre size, pressure, load and speed ratings for the exact motorcycle.", 5),
            ("rear-wheel", "Rear wheel & tyre", "Rear wheels / tyres", "The rear wheel transfers drive to the road. Wheel alignment, bearings, tyre condition and chain adjustment should be checked together.", 6),
            ("brakes", "Brake discs & calipers", "Braking system", "Discs, pads and calipers convert hydraulic pressure into braking force. Pad wear, disc condition and fluid quality must be checked against manufacturer limits.", 7),
            ("swingarm", "Swingarm", "Rear chassis", "Connects the rear axle to the frame through a pivot and supports rear-wheel movement. Pivot bearings, alignment and chain adjustment matter.", 8),
            ("rear-shock", "Rear shock absorbers", "Rear suspension", "Controls rear-wheel movement and helps maintain tyre contact. Spring preload and damping should follow the rider, load and model guidance.", 9),
            ("exhaust", "Exhaust system", "Exhaust / emissions", "Routes exhaust gases through the header and silencer. Heat shields, mounts, leaks and noise/emissions compliance should be checked.", 10),
            ("drivetrain", "Chain & sprockets", "Final drive", "Transfers output from the gearbox to the rear wheel. Chain slack, lubrication, alignment and sprocket wear should be checked together.", 11),
            ("controls", "Handlebar & controls", "Rider interface", "Carries the grips, throttle, levers, switches and mirrors. Control free play, cable routing and fasteners are safety-critical.", 12),
            ("bodywork", "Seat, lights & bodywork", "Body / electrical", "The seat and body panels shape rider contact and protect systems. Lighting, connectors, mounting tabs and fasteners need periodic checks.", 13),
        ]
        component_objects = []
        for slug, name, system, description, order in components:
            item, _ = MotorcycleComponent.objects.update_or_create(
                slug=slug,
                defaults={"name": name, "system": system, "description": description, "display_order": order},
            )
            component_objects.append(item)

        for bike in models:
            for component in component_objects:
                MotorcycleModelComponent.objects.get_or_create(
                    motorcycle_model=bike, component=component,
                    defaults={"model_notes": "Generic educational component mapping only; confirm exact equipment and specifications in the official model manual."},
                )

        parts = [
            ("Engine oil 10W-40", "Lubricants", "850.00", 30),
            ("Engine oil 10W-50", "Lubricants", "950.00", 24),
            ("Oil filter", "Filters", "250.00", 25),
            ("Air filter", "Filters", "420.00", 18),
            ("Front brake pads", "Brakes", "950.00", 12),
            ("Rear brake pads", "Brakes", "750.00", 12),
            ("Brake fluid DOT 4", "Fluids", "380.00", 20),
            ("Spark plug", "Ignition", "550.00", 15),
            ("Chain lubricant", "Final drive", "320.00", 22),
        ]
        for name, category, price, quantity in parts:
            SparePart.objects.update_or_create(
                name=name,
                defaults={"category": category, "unit_price": Decimal(price), "stock_quantity": quantity},
            )

        services = [
            ("periodic", "Periodic maintenance", "Routine workshop checks, adjustments and service record update.", "2500.00", "500.00", 1),
            ("oil-filter", "Engine oil & filter service", "Drain and replace engine oil and filter using the motorcycle's specified products.", "1600.00", "350.00", 2),
            ("brake-inspection", "Brake inspection & service", "Inspect pads, discs, hoses and fluid; any replacement is quoted separately.", "1200.00", "250.00", 3),
            ("comprehensive", "Comprehensive inspection", "Broader inspection of major systems with a written findings summary.", "4200.00", "800.00", 4),
        ]
        service_objects = []
        for code, name, description, base, token, order in services:
            service, _ = WorkshopService.objects.update_or_create(
                service_code=code,
                defaults={
                    "name": name, "description": description,
                    "base_price": Decimal(base), "default_token_amount": Decimal(token),
                    "is_active": True, "display_order": order,
                },
            )
            service_objects.append(service)

        # Demo pricing only. Staff should replace these example rates with the workshop's actual rates.
        for bike in models:
            cc = bike.displacement_cc
            if cc <= 200:
                factor = Decimal("0.88")
            elif cc <= 350:
                factor = Decimal("1.00")
            elif cc <= 400:
                factor = Decimal("1.10")
            elif cc <= 500:
                factor = Decimal("1.18")
            else:
                factor = Decimal("1.28")
            for service in service_objects:
                estimated = (service.base_price * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                token = (service.default_token_amount * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                token = min(token, estimated)
                MotorcycleServicePricing.objects.update_or_create(
                    motorcycle_model=bike, service=service,
                    defaults={"estimated_price": estimated, "token_amount": token, "is_active": True},
                )

        self.stdout.write(self.style.SUCCESS(
            f"Motorcorp seed complete: {len(models)} motorcycle models, {len(component_objects)} components, "
            f"{len(models) * len(component_objects)} model-component links, {len(service_objects)} services, "
            f"{len(models) * len(service_objects)} model-specific demo prices and {len(parts)} spare parts."
        ))
        self.stdout.write(self.style.WARNING(
            "Pricing is illustrative academic demo data. Set real workshop prices and manufacturer-specific intervals before real use."
        ))
