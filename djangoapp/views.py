from pathlib import Path
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.db.models import Q
from django.http import FileResponse
from django.shortcuts import render,redirect,get_object_or_404
from .permissions import (can_add_spares, can_manage_spare, can_manage_document,
                          can_view_document, get_user_role, is_document_admin)
from django.views.decorators.http import require_POST
from django.utils import timezone
from .models import *
from .forms import *

def role_of(user):
    if user.is_superuser: return "admin"
    profile,_=UserProfile.objects.get_or_create(user=user)
    return profile.role

def staff_required(view):
    from functools import wraps
    @wraps(view)
    def wrapped(request,*args,**kwargs):
        if not request.user.is_authenticated: return redirect("login")
        if role_of(request.user) not in ("staff","admin"): raise PermissionDenied
        return view(request,*args,**kwargs)
    return wrapped

def register(request):
    if request.user.is_authenticated: return redirect("home")
    form=SignUpForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        form.save(); messages.success(request,"Your Motorcorp account is ready. Sign in to continue.")
        return redirect("login")
    return render(request,"registration/register.html",{"form":form})

@login_required
def home(request):
    role=role_of(request.user)
    if role in ("staff","admin"):
        appointments=ServiceAppointment.objects.select_related("motorcycle","motorcycle__model","motorcycle__owner").all()[:8]
        return render(request,"staff_dashboard.html",{"appointments":appointments,"bike_count":CustomerMotorcycle.objects.count(),"customer_count":UserProfile.objects.filter(role="customer").count(),"pending_count":ServiceAppointment.objects.exclude(status__in=["completed","cancelled"]).count()})
    bikes=CustomerMotorcycle.objects.filter(owner=request.user).select_related("model")
    appointments=ServiceAppointment.objects.filter(motorcycle__owner=request.user).select_related("motorcycle","motorcycle__model")[:5]
    records=ServiceRecord.objects.filter(motorcycle__owner=request.user).select_related("motorcycle","motorcycle__model")[:4]
    payments=PaymentVerification.objects.filter(customer=request.user).select_related("appointment","appointment__motorcycle").order_by("-submitted_at")[:5]
    return render(request,"customer_dashboard.html",{"bikes":bikes,"appointments":appointments,"records":records,"payments":payments,"bike_count":bikes.count()})

@login_required
def motorcycle_add(request):
    form=MotorcycleForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        bike=form.save(commit=False); bike.owner=request.user
        try: bike.save()
        except IntegrityError:
            form.add_error("registration_number","This registration number is already registered.")
        else:
            # One maintenance item per motorcycle/component, matching the database constraint.
            component_for_item = {
                "Engine oil & filter": "engine",
                "Brake pads": "brakes",
                "Front tyre": "front-wheel",
                "Rear tyre": "rear-wheel",
            }
            for name, slug in component_for_item.items():
                component = MotorcycleComponent.objects.filter(slug=slug).first()
                if component:
                    MaintenanceItem.objects.get_or_create(
                        motorcycle=bike,
                        component=component,
                        defaults={"item_name": name},
                    )
                else:
                    MaintenanceItem.objects.get_or_create(
                        motorcycle=bike,
                        component=None,
                        item_name=name,
                    )
            messages.success(
                request,
                "Your bike has been successfully added to your Motorcorp profile.",
            )
            return redirect("home")
    return render(request,"form_page.html",{"form":form,"page_title":"Add a motorcycle","eyebrow":"MY GARAGE","back_url":"home","submit_label":"Add motorcycle"})

@login_required
def motorcycle_detail(request,pk):
    bike=get_object_or_404(CustomerMotorcycle.objects.select_related("model","owner"),pk=pk)
    if bike.owner_id!=request.user.id and role_of(request.user) not in ("staff","admin"): raise PermissionDenied
    records=bike.service_records.all()
    appointments=bike.appointments.all()
    items=bike.maintenance_items.all()
    return render(request,"motorcycle_detail.html",{"bike":bike,"records":records,"appointments":appointments,"items":items})

@login_required
def appointment_add(request):
    form=AppointmentForm(request.POST or None,user=request.user)
    if request.method=="POST" and form.is_valid():
        appointment=form.save(commit=False)
        if appointment.motorcycle.owner_id!=request.user.id: raise PermissionDenied
        if not appointment.service_pricing or appointment.service_pricing.motorcycle_model_id != appointment.motorcycle.model_id:
            raise PermissionDenied
        # Snapshot the estimate and advance token so later price edits do not rewrite old bookings.
        appointment.token_amount = appointment.service_pricing.token_amount
        appointment.quoted_total = appointment.service_pricing.estimated_price
        appointment.save(); messages.success(request,"Service request submitted. Review the booking token instructions to reserve your slot.")
        return redirect("payment_submit", pk=appointment.pk)
    return render(request,"form_page.html",{"form":form,"page_title":"Book a service","eyebrow":"WORKSHOP","back_url":"home","submit_label":"Request appointment"})

@login_required
def feedback_add(request):
    form=FeedbackForm(request.POST or None,user=request.user)
    if request.method=="POST" and form.is_valid():
        obj=form.save(commit=False)
        if obj.motorcycle.owner_id!=request.user.id: raise PermissionDenied
        obj.save(); messages.success(request,"Thank you. Your feedback has been received."); return redirect("home")
    return render(request,"form_page.html",{"form":form,"page_title":"Share feedback","eyebrow":"YOUR EXPERIENCE","back_url":"home","submit_label":"Submit feedback"})

@staff_required
def workshop(request):
    q=request.GET.get("q","").strip()
    appointments=ServiceAppointment.objects.select_related("motorcycle","motorcycle__model","motorcycle__owner")
    if q: appointments=appointments.filter(Q(motorcycle__registration_number__icontains=q)|Q(motorcycle__owner__username__icontains=q)|Q(motorcycle__model__model_name__icontains=q))
    return render(request,"workshop.html",{"appointments":appointments,"query":q})

@staff_required
@require_POST
def appointment_status(request,pk):
    appointment=get_object_or_404(ServiceAppointment,pk=pk)
    status=request.POST.get("status")
    if status not in ServiceAppointment.Status.values: raise PermissionDenied
    appointment.status=status; appointment.save(update_fields=["status","updated_at"])
    messages.success(request,f"Appointment #{appointment.pk} updated to {appointment.get_status_display()}.")
    return redirect("workshop")

@staff_required
def service_record_add(request):
    form=ServiceRecordForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        record=form.save(commit=False); record.technician=request.user
        if role_of(request.user)=="staff" and record.motorcycle.owner_id is None: raise PermissionDenied
        record.save()
        bike=record.motorcycle
        bike.current_odometer=max(bike.current_odometer,record.odometer_reading); bike.save(update_fields=["current_odometer"])
        if record.appointment_id:
            record.appointment.status=ServiceAppointment.Status.COMPLETED; record.appointment.save(update_fields=["status","updated_at"])
        messages.success(request,"Service record saved."); return redirect("workshop")
    return render(request,"form_page.html",{"form":form,"page_title":"Record completed service","eyebrow":"WORKSHOP CONSOLE","back_url":"workshop","submit_label":"Save service record"})

@login_required
def spares(request):
    role = role_of(request.user)
    may_add = can_add_spares(request.user)
    form = SpareForm()
    if request.method == "POST":
        if not may_add:
            raise PermissionDenied("Customers have read-only inventory access.")
        form = SpareForm(request.POST)
        if form.is_valid():
            spare = form.save(commit=False)
            spare.owner = request.user
            spare.save()
            messages.success(request, "The spare part has been added.")
            return redirect("spares")
        messages.error(request, "Please correct the errors in the form.")
    spare_list = Spare.objects.select_related("owner").all()
    return render(request, "spares.html", {"spares": spare_list, "form": form,
                  "role": role, "can_add": may_add})

@login_required
def contact(request):
    UserProfile.objects.get_or_create(user=request.user)
    return render(request, "contact.html")

@login_required
def edit(request, id):
    spare = get_object_or_404(Spare, pk=id)
    if not can_manage_spare(request.user, spare):
        raise PermissionDenied("You do not have permission to edit this spare part.")
    if request.method == "POST":
        form = SpareForm(request.POST, instance=spare)
        if form.is_valid():
            form.save()
            messages.success(request, "The spare part has been updated.")
            return redirect("spares")
    else:
        form = SpareForm(instance=spare)
    return render(request, "edit.html", {"form": form, "spare": spare})

@login_required
@require_POST
def delete(request, id):
    spare = get_object_or_404(Spare, pk=id)
    if not can_manage_spare(request.user, spare):
        raise PermissionDenied("You do not have permission to delete this spare part.")
    spare.delete()
    messages.success(request, "The spare part has been deleted.")
    return redirect("spares")

@login_required
def documents(request):
    role = role_of(request.user)
    admin_access = is_document_admin(request.user)
    visible_documents = UploadedDocument.objects.select_related("owner")
    if not admin_access:
        visible_documents = visible_documents.filter(Q(visibility=UploadedDocument.Visibility.SHARED) | Q(owner=request.user))
    scope = request.GET.get("scope", "all")
    if scope == "mine":
        visible_documents = visible_documents.filter(owner=request.user)
    elif scope == "shared":
        visible_documents = visible_documents.filter(visibility=UploadedDocument.Visibility.SHARED)
    search_query = request.GET.get("q", "").strip()
    if search_query:
        visible_documents = visible_documents.filter(Q(title__icontains=search_query) | Q(original_name__icontains=search_query) | Q(description__icontains=search_query))
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.owner = request.user
            document.original_name = Path(form.cleaned_data["file"].name).name[:255]
            document.save()
            messages.success(request, f'"{document.title}" was uploaded successfully.')
            return redirect("documents")
        messages.error(request, "Please review the upload form and try again.")
    else:
        form = DocumentUploadForm()
    context = {"form": form, "documents": visible_documents, "role": role,
        "is_document_admin": admin_access, "scope": scope, "search_query": search_query,
        "visible_count": visible_documents.count(),
        "my_document_count": UploadedDocument.objects.filter(owner=request.user).count(),
        "shared_document_count": UploadedDocument.objects.filter(visibility=UploadedDocument.Visibility.SHARED).count()}
    return render(request, "documents.html", context)

@login_required
def document_download(request, id):
    document = get_object_or_404(UploadedDocument, pk=id)
    if not can_view_document(request.user, document):
        raise PermissionDenied("You do not have permission to download this document.")
    try:
        file_handle = document.file.open("rb")
    except (FileNotFoundError, OSError, ValueError):
        messages.error(request, "The stored file could not be found. Please contact an administrator.")
        return redirect("documents")
    download_name = document.original_name or Path(document.file.name).name
    response = FileResponse(file_handle, as_attachment=True, filename=download_name)
    response["X-Content-Type-Options"] = "nosniff"
    return response

@login_required
@require_POST
def document_delete(request, id):
    document = get_object_or_404(UploadedDocument, pk=id)
    if not can_manage_document(request.user, document):
        raise PermissionDenied("You can delete only your own documents.")
    title = document.title
    document.delete()
    messages.success(request, f'"{title}" was deleted.')
    return redirect("documents")


@staff_required
def workshop_inventory(request):
    form = SparePartForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Spare part added to the workshop inventory.")
        return redirect("workshop_inventory")
    parts = SparePart.objects.all()
    return render(request, "workshop_inventory.html", {"parts": parts, "form": form})

@staff_required
def sparepart_edit(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    form = SparePartForm(request.POST or None, instance=part)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Inventory item updated.")
        return redirect("workshop_inventory")
    return render(request, "workshop_inventory_edit.html", {"form": form, "part": part})

@staff_required
@require_POST
def sparepart_delete(request, pk):
    part = get_object_or_404(SparePart, pk=pk)
    from django.db.models.deletion import ProtectedError
    try:
        part.delete()
    except ProtectedError:
        messages.error(request, "This part is referenced by a completed service record and cannot be deleted. Set its stock to zero instead.")
        return redirect("workshop_inventory")
    messages.success(request, "Inventory item deleted.")
    return redirect("workshop_inventory")

@login_required
def profile(request):
    profile,_=UserProfile.objects.get_or_create(user=request.user)
    form=ProfileImageForm(request.POST or None,request.FILES or None,instance=profile)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Profile updated."); return redirect("profile")
    return render(request,"profile.html",{"profile":profile,"form":form})

def permission_denied(request,exception=None):
    return render(request,"403.html",status=403)

# Public-facing Motorcorp pages: browsing never requires an account.
def landing(request):
    featured_bikes = MotorcycleModel.objects.all()[:3]
    return render(request, "index.html", {"featured_bikes": featured_bikes})

def catalogue(request):
    bikes = MotorcycleModel.objects.all()
    query = request.GET.get("q", "").strip()
    if query:
        bikes = bikes.filter(Q(manufacturer__icontains=query) | Q(model_name__icontains=query) | Q(category__icontains=query))
    return render(request, "catalogue.html", {"bikes": bikes, "query": query})

def journal(request):
    articles = [
        {"category":"WORKSHOP NOTES", "title":"The quiet importance of clean oil", "summary":"Why the right grade, correct interval and a careful inspection matter more than a flashy bottle.", "read":"A good service begins with the manufacturer's specification. Oil viscosity and performance standards should match the motorcycle and its operating conditions. Keep the service date, odometer reading and product specification together; a clear record makes the next inspection more useful."},
        {"category":"ENGINEERING", "title":"A short guide to the braking system", "summary":"Pads, discs and fluid each have a different job — and a different inspection story.", "read":"Brake performance depends on the condition of the friction material, disc surface, hydraulic fluid and system integrity. Wear limits and fluid replacement intervals vary by model. A visual check is not a substitute for a proper workshop inspection."},
        {"category":"OWNERSHIP", "title":"Build a service history worth keeping", "summary":"A consistent record helps owners understand what has been done and what needs attention.", "read":"Record the date, odometer, work performed, parts used and next recommended check. Keep invoices and notes together. The goal is not to guess at maintenance but to make each decision traceable."},
        {"category":"CUSTOM CULTURE", "title":"Make modifications with a plan", "summary":"Good custom work starts with fitment, safety and a clear idea of the intended result.", "read":"Before choosing wheels, tyres, suspension, exhaust or paint, confirm fitment and local road requirements. Discuss compatibility with a qualified technician and keep original parts where practical."},
    ]
    return render(request, "journal.html", {"articles": articles})

def engineering(request):
    catalog = MotorcycleModel.objects.all()
    requested_model_id = request.GET.get("model", "")
    selected_model = None
    if requested_model_id.isdigit():
        selected_model = catalog.filter(pk=int(requested_model_id)).first()
    if selected_model is None:
        selected_model = catalog.first()
    if selected_model:
        component_specs = MotorcycleModelComponent.objects.filter(motorcycle_model=selected_model).select_related("component").order_by("component__display_order")
        components = [spec.component for spec in component_specs]
    else:
        components = list(MotorcycleComponent.objects.all())
    return render(request, "engineering.html", {"catalog_models": catalog, "selected_model": selected_model, "components": components})

def custom_studio(request):
    from .models import CustomisationRequest
    if request.method == "POST" and not request.user.is_authenticated:
        messages.info(request, "Sign in or create an account to submit a custom department enquiry.")
        return redirect("login")
    bikes = CustomerMotorcycle.objects.filter(owner=request.user) if request.user.is_authenticated else CustomerMotorcycle.objects.none()
    if request.method == "POST":
        bike_id = request.POST.get("motorcycle") or None
        bike = get_object_or_404(bikes, pk=bike_id) if bike_id else None
        request_type = request.POST.get("request_type", "paint")
        if request_type not in CustomisationRequest.RequestType.values:
            request_type = "paint"
        paint_hex = request.POST.get("paint_hex", "")
        import re
        if paint_hex and not re.fullmatch(r"#[0-9A-Fa-f]{6}", paint_hex):
            messages.error(request, "Please choose a valid paint colour.")
            return redirect("custom_studio")
        details = request.POST.get("details", "").strip()
        if len(details) < 10:
            messages.error(request, "Please describe your idea in at least 10 characters.")
            return redirect("custom_studio")
        CustomisationRequest.objects.create(customer=request.user, motorcycle=bike, request_type=request_type,
            paint_finish=request.POST.get("paint_finish", "")[:40], paint_hex=paint_hex, details=details[:1000])
        messages.success(request, "Your custom department enquiry has been sent to the workshop.")
        return redirect("custom_studio")
    requests = CustomisationRequest.objects.filter(customer=request.user)[:5] if request.user.is_authenticated else []
    return render(request, "custom_studio.html", {"bikes": bikes, "requests": requests})

@login_required
def payment_submit(request, pk):
    appointment = get_object_or_404(ServiceAppointment.objects.select_related("motorcycle", "motorcycle__model"), pk=pk)
    if appointment.motorcycle.owner_id != request.user.id:
        raise PermissionDenied
    active_payment = PaymentVerification.objects.filter(
        appointment=appointment,
        status__in=[PaymentVerification.Status.PENDING, PaymentVerification.Status.VERIFIED],
    ).first()
    if active_payment:
        messages.info(request, "A payment reference is already on file for this appointment. Check your dashboard for its verification status.")
        return redirect("home")
    if request.method == "POST":
        amount = request.POST.get("amount", "")
        reference = request.POST.get("upi_reference", "").strip()
        from decimal import Decimal, InvalidOperation
        try:
            amount_value = Decimal(amount)
        except (InvalidOperation, TypeError, ValueError):
            amount_value = Decimal("0")
        if (not amount_value.is_finite() or amount_value <= 0
                or amount_value != appointment.token_amount
                or not reference or len(reference) > 80):
            messages.error(request, "Enter the exact appointment token amount and a valid UPI transaction reference.")
        else:
            try:
                PaymentVerification.objects.create(appointment=appointment, customer=request.user, amount=amount_value, upi_reference=reference)
            except IntegrityError:
                messages.error(request, "That UPI reference has already been submitted. Check the reference and try again.")
            else:
                messages.success(request, "Payment reference submitted. It will remain pending until workshop staff verifies it.")
                return redirect("home")
    return render(request, "payment_submit.html", {"appointment": appointment})

@staff_required
def custom_request_queue(request):
    from .models import CustomisationRequest
    requests = CustomisationRequest.objects.select_related("customer", "motorcycle", "motorcycle__model").all()
    return render(request, "custom_request_queue.html", {"requests": requests})


@staff_required
@require_POST
def custom_request_status(request, pk):
    from .models import CustomisationRequest
    item = get_object_or_404(CustomisationRequest, pk=pk)
    status = request.POST.get("status")
    if status not in CustomisationRequest.Status.values:
        raise PermissionDenied
    item.status = status
    item.save(update_fields=["status"])
    messages.success(request, f"Custom request #{item.pk} updated to {item.get_status_display()}.")
    return redirect("custom_request_queue")


@staff_required
def payment_queue(request):
    payments = PaymentVerification.objects.select_related("appointment", "appointment__motorcycle", "customer").all()
    return render(request, "payment_queue.html", {"payments": payments})

@staff_required
@require_POST
def payment_verify(request, pk):
    from django.db import transaction
    payment = get_object_or_404(PaymentVerification.objects.select_related("appointment"), pk=pk)
    action = request.POST.get("action")
    if action not in (PaymentVerification.Status.VERIFIED, PaymentVerification.Status.REJECTED):
        raise PermissionDenied
    if payment.status != PaymentVerification.Status.PENDING:
        messages.warning(request, "This payment submission has already been reviewed.")
        return redirect("payment_queue")
    with transaction.atomic():
        payment.status = action
        payment.verified_by = request.user
        payment.verified_at = timezone.now()
        payment.save(update_fields=["status", "verified_by", "verified_at"])
        if action == PaymentVerification.Status.VERIFIED:
            appointment = payment.appointment
            if appointment.status == ServiceAppointment.Status.REQUESTED:
                appointment.status = ServiceAppointment.Status.CONFIRMED
                appointment.save(update_fields=["status", "updated_at"])
    messages.success(request, f"Payment #{payment.pk} marked {payment.get_status_display().lower()}.")
    return redirect("payment_queue")

def superbike_showcase(request):
    """Public GLB-powered superbike gallery; independent of the ownership catalogue."""
    bikes = [
        {"slug":"1989-kawasaki-gpz-900r-ninja","name":"GPZ 900R Ninja","make":"Kawasaki","year":"1989","type":"Classic superbike","engine":"908 cc inline-four","power":"Approx. 115 PS","price":"₹8–20 lakh*","price_note":"Collector/restoration market; condition and provenance dominate value.","glb":"1989 Kawasaki GPZ-900R Ninja.glb","description":"The original Ninja-era icon that helped define the modern high-performance sportbike."},
        {"slug":"2008-kawasaki-ninja-zx-10r","name":"Ninja ZX-10R","make":"Kawasaki","year":"2008","type":" litre-class supersport","engine":"998 cc inline-four","power":"Approx. 188 PS","price":"₹4–7 lakh*","price_note":"Indicative used-market band; varies significantly by condition and registration.","glb":"2008 Kawasaki Ninja ZX-10R.glb","description":"A focused litre-class machine from Kawasaki's celebrated ZX-R lineage."},
        {"slug":"2021-kawasaki-ninja-h2r","name":"Ninja H2R","make":"Kawasaki","year":"2021","type":"Track-only hyperbike","engine":"998 cc supercharged inline-four","power":"Approx. 310 PS (326 PS with ram air)","price":"₹79–85 lakh*","price_note":"Indicative historical India price reference; track-only and availability varies.","glb":"2021 Kawasaki Ninja H2R.glb","description":"A carbon-bodied, supercharged track machine built without road-legal compromises."},
        {"slug":"2024-ducati-streetfighter-v4-s","name":"Streetfighter V4 S","make":"Ducati","year":"2024","type":"Naked superbike","engine":"1,103 cc V4","power":"Approx. 208 PS","price":"₹28–30 lakh*","price_note":"Indicative ex-showroom reference; confirm current variant and local pricing.","glb":"2024 Ducati StreetFighter V4 S.glb","description":"Panigale-derived V4 performance in an aggressive naked-bike package."},
        {"slug":"aprilia-rsv4","name":"RSV4","make":"Aprilia","year":"Model year varies","type":"V4 superbike","engine":"1,099 cc V4 (recent generation)","power":"Approx. 217 PS (recent generation)","price":"₹31–33 lakh*","price_note":"Indicative recent-model ex-showroom reference; model year and availability matter.","glb":"APRILIA+RSV4.glb","description":"Aprilia's flagship V4 superbike, shaped by the brand's racing development."},
        {"slug":"ducati-panigale-v4-r","name":"Panigale V4 R","make":"Ducati","year":"Model year varies","type":"Homologation superbike","engine":"998 cc Desmosedici Stradale R V4","power":"Varies by model year and exhaust configuration","price":"₹60 lakh+*","price_note":"Indicative premium-market reference; confirm exact model year and import status.","glb":"ducati_v4r.glb","description":"A road-going homologation special closely tied to Ducati's WorldSBK programme."},
        {"slug":"honda-cb175","name":"CB175","make":"Honda","year":"Classic","type":"Classic road motorcycle","engine":"174 cc parallel twin","power":"Model/market specification varies","price":"Market-dependent*","price_note":"Vintage-bike value depends on originality, restoration and registration.","glb":"honda_cb175_motorcycle_-_download.glb","description":"A lightweight classic Honda twin with a simple, enduring period design."},
        {"slug":"1994-honda-nr750","name":"NR750","make":"Honda","year":"1994","type":"Collector superbike","engine":"747 cc oval-piston V4","power":"Approx. 125 PS","price":"Collector valuation*","price_note":"Rare collectible; no reliable fixed retail price. Specialist valuation recommended.","glb":"honda_nr750_1994.glb","description":"An extraordinary limited-production Honda featuring oval pistons and carbon-fibre bodywork."},
        {"slug":"2010-honda-shadow-rs","name":"Shadow RS","make":"Honda","year":"2010","type":"Classic-style cruiser","engine":"745 cc V-twin","power":"Market specification varies","price":"Market-dependent*","price_note":"Discontinued model; indicative used-market pricing depends on condition and location.","glb":"honda_shadow_rs_2010.glb","description":"A mid-sized cruiser with relaxed ergonomics and understated custom-bike proportions."},
        {"slug":"2010-honda-shadow-rs-gold","name":"Shadow RS Gold Edition","make":"Honda","year":"2010","type":"Classic-style cruiser","engine":"745 cc V-twin (base Shadow RS reference)","power":"Market specification varies","price":"Market-dependent*","price_note":"Model/edition identification and provenance should be verified before valuation.","glb":"honda_shadow_rs-gold_2010_by_al.glb","description":"A gold-finished Shadow RS model with a limited-edition aesthetic package and similar mechanicals to the base RS."},
    ]
    if request.method == "POST":
        if not request.user.is_authenticated:
            messages.info(request, "Please sign in to request a purchase meeting with Motorcorp.")
            return redirect("/login/?next=/superbikes/")
        bike_slug = request.POST.get("bike_slug", "").strip()
        selected_bike = next((item for item in bikes if item["slug"] == bike_slug), None)
        if selected_bike is None:
            messages.error(request, "Please select a valid motorcycle from the showcase.")
            return redirect("superbike_showcase")
        meeting_mode = request.POST.get("meeting_mode", "in_person")
        if meeting_mode not in ("in_person", "video", "phone"):
            meeting_mode = "in_person"
        preferred_date = request.POST.get("preferred_date", "").strip()[:10]
        phone = request.POST.get("phone", "").strip()[:30]
        notes = request.POST.get("notes", "").strip()[:700]
        enquiry_details = (
            "SUPERBIKE PURCHASE / MEETING REQUEST\\n"
            f"Motorcycle: {selected_bike['make']} {selected_bike['name']} ({selected_bike['year']})\\n"
            f"Indicative price shown: {selected_bike['price']}\\n"
            f"Preferred meeting format: {meeting_mode.replace('_', ' ').title()}\\n"
            f"Preferred date: {preferred_date or 'Customer has not specified'}\\n"
            f"Contact phone: {phone or 'Not provided'}\\n"
            f"Customer notes: {notes or 'No additional notes'}"
        )
        CustomisationRequest.objects.create(
            customer=request.user,
            motorcycle=None,
            request_type=CustomisationRequest.RequestType.FULL_BUILD,
            paint_finish="Superbike purchase meeting",
            details=enquiry_details,
        )
        messages.success(
            request,
            f"Your meeting request for the {selected_bike['make']} {selected_bike['name']} has been sent to Motorcorp. Our team will contact you.",
        )
        return redirect(f"/superbikes/#{bike_slug}")
    return render(request, "superbike_showcase.html", {"bikes": bikes})

