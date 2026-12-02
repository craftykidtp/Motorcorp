from pathlib import Path
from uuid import uuid4
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf",".doc",".docx",".xls",".xlsx",".ppt",".pptx",".txt",".csv",".jpg",".jpeg",".png",".zip"}
MAX_DOCUMENT_SIZE = 10 * 1024 * 1024
ALLOWED_PROFILE_IMAGE_EXTENSIONS = {".jpg",".jpeg",".png",".webp"}
MAX_PROFILE_IMAGE_SIZE = 3 * 1024 * 1024

def validate_profile_image(f):
    ext=Path(f.name).suffix.lower()
    if ext not in ALLOWED_PROFILE_IMAGE_EXTENSIONS: raise ValidationError("Use JPG, PNG or WEBP.")
    if f.size > MAX_PROFILE_IMAGE_SIZE: raise ValidationError("Maximum profile image size is 3 MB.")
def profile_image_upload_path(instance, filename):
    return f"profiles/{instance.user_id}/{uuid4().hex}{Path(filename).suffix.lower()}"
def validate_document_file(f):
    if Path(f.name).suffix.lower() not in ALLOWED_DOCUMENT_EXTENSIONS: raise ValidationError("Unsupported file type.")
    if f.size > MAX_DOCUMENT_SIZE: raise ValidationError("Maximum upload size is 10 MB.")
def document_upload_path(instance, filename):
    return f"documents/{instance.owner_id}/{timezone.localtime():%Y/%m}/{uuid4().hex}{Path(filename).suffix.lower()}"

class UserProfile(models.Model):
    class Role(models.TextChoices):
        ADMIN="admin","Administrator"
        STAFF="staff","Workshop staff"
        CUSTOMER="customer","Customer"
    user=models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="profile")
    role=models.CharField(max_length=12,choices=Role.choices,default=Role.CUSTOMER)
    profile_image=models.ImageField(upload_to=profile_image_upload_path,validators=[validate_profile_image],blank=True,null=True)
    def __str__(self): return f"{self.user.username} — {self.get_role_display()}"

class Spare(models.Model):
    name=models.CharField(max_length=100)
    category=models.CharField(max_length=100)
    price=models.DecimalField(max_digits=10,decimal_places=2)
    stock=models.CharField(max_length=50)
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,related_name="spares",null=True,blank=True)
    class Meta:
        ordering=["id"]
        permissions=[("view_all_spares","Can view all spare parts")]
    def __str__(self): return self.name

class Student(models.Model):
    name=models.CharField(max_length=100)
    course=models.CharField(max_length=100)
    def __str__(self): return self.name

class UploadedDocument(models.Model):
    class Visibility(models.TextChoices):
        PRIVATE="private","Private"
        SHARED="shared","Shared"
    title=models.CharField(max_length=120)
    description=models.CharField(max_length=300,blank=True)
    original_name=models.CharField(max_length=255)
    file=models.FileField(upload_to=document_upload_path,validators=[validate_document_file])
    visibility=models.CharField(max_length=10,choices=Visibility.choices,default=Visibility.PRIVATE)
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="uploaded_documents")
    uploaded_at=models.DateTimeField(auto_now_add=True)
    class Meta: ordering=["-uploaded_at","title"]
    def save(self,*args,**kwargs):
        if self.file and not self.original_name: self.original_name=Path(self.file.name).name[:255]
        super().save(*args,**kwargs)
    @property
    def extension(self):
        return Path(self.original_name or self.file.name).suffix.lstrip(".").upper() or "FILE"
    def __str__(self): return self.title

class MotorcycleModel(models.Model):
    manufacturer=models.CharField(max_length=60)
    model_name=models.CharField(max_length=80)
    displacement_cc=models.PositiveIntegerField()
    category=models.CharField(max_length=40,default="Roadster")
    image_url=models.URLField(blank=True)
    catalogue_image=models.ImageField(upload_to="catalogue/bikes/", blank=True, null=True)
    class Meta:
        ordering=["manufacturer","model_name"]
        constraints=[models.UniqueConstraint(fields=["manufacturer","model_name","displacement_cc"],name="uniq_motorcycle_catalogue_entry")]
    def __str__(self): return f"{self.manufacturer} {self.model_name} ({self.displacement_cc} cc)"

class WorkshopService(models.Model):
    """A service offered by the independent Motorcorp workshop."""
    service_code = models.SlugField(max_length=40, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(max_length=600, blank=True)
    base_price = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    default_token_amount = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]
        constraints = [
            models.CheckConstraint(condition=Q(base_price__gte=0), name="workshop_service_price_nonnegative"),
            models.CheckConstraint(condition=Q(default_token_amount__gte=0), name="workshop_service_token_nonnegative"),
            models.CheckConstraint(condition=Q(default_token_amount__lte=F("base_price")), name="workshop_service_token_lte_price"),
        ]

    def __str__(self):
        return self.name


class MotorcycleServicePricing(models.Model):
    """Model-specific illustrative pricing; staff should set actual workshop rates."""
    motorcycle_model = models.ForeignKey(MotorcycleModel, on_delete=models.CASCADE, related_name="service_prices")
    service = models.ForeignKey(WorkshopService, on_delete=models.CASCADE, related_name="model_prices")
    estimated_price = models.DecimalField(max_digits=9, decimal_places=2)
    token_amount = models.DecimalField(max_digits=8, decimal_places=2)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["motorcycle_model__manufacturer", "motorcycle_model__model_name", "service__display_order"]
        constraints = [
            models.UniqueConstraint(fields=["motorcycle_model", "service"], name="uniq_model_service_price"),
            models.CheckConstraint(condition=Q(estimated_price__gte=0), name="model_service_price_nonnegative"),
            models.CheckConstraint(condition=Q(token_amount__gte=0), name="model_service_token_nonnegative"),
            models.CheckConstraint(condition=Q(token_amount__lte=F("estimated_price")), name="model_service_token_lte_price"),
        ]

    def __str__(self):
        return f"{self.motorcycle_model} · {self.service.name} · ₹{self.estimated_price} (token ₹{self.token_amount})"


class MotorcycleComponent(models.Model):
    """Reusable engineering component catalogue used by the Engineering Lab."""
    slug = models.SlugField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    system = models.CharField(max_length=80)
    description = models.TextField(max_length=700)
    display_order = models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering = ["display_order", "name"]
    def __str__(self): return self.name

class MotorcycleModelComponent(models.Model):
    """Model-to-component junction table; interval values stay blank until sourced."""
    motorcycle_model = models.ForeignKey(MotorcycleModel, on_delete=models.CASCADE, related_name="component_specs")
    component = models.ForeignKey(MotorcycleComponent, on_delete=models.CASCADE, related_name="model_specs")
    recommended_interval_km = models.PositiveIntegerField(blank=True, null=True)
    recommended_interval_months = models.PositiveSmallIntegerField(blank=True, null=True)
    model_notes = models.CharField(max_length=240, blank=True)
    class Meta:
        ordering = ["motorcycle_model__manufacturer", "motorcycle_model__model_name", "component__display_order"]
        constraints = [
            models.UniqueConstraint(fields=["motorcycle_model", "component"], name="uniq_model_component_spec"),
            models.CheckConstraint(condition=Q(recommended_interval_km__isnull=True) | Q(recommended_interval_km__gt=0), name="mc_spec_km_pos"),
            models.CheckConstraint(condition=Q(recommended_interval_months__isnull=True) | Q(recommended_interval_months__gt=0), name="mc_spec_month_pos"),
        ]
    def __str__(self): return f"{self.motorcycle_model} / {self.component}"

class CustomerMotorcycle(models.Model):
    owner=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="motorcycles")
    model=models.ForeignKey(MotorcycleModel,on_delete=models.PROTECT,related_name="registered_bikes")
    registration_number=models.CharField(max_length=20,unique=True)
    nickname=models.CharField(max_length=50,blank=True)
    purchase_date=models.DateField(blank=True,null=True)
    current_odometer=models.PositiveIntegerField(default=0)
    colour=models.CharField(max_length=40,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["-created_at"]
        constraints=[models.CheckConstraint(condition=Q(current_odometer__gte=0),name="motorcycle_odometer_nonnegative")]
    def __str__(self): return f"{self.registration_number} — {self.model}"

class ServiceAppointment(models.Model):
    class Status(models.TextChoices):
        REQUESTED="requested","Requested"
        CONFIRMED="confirmed","Confirmed"
        IN_PROGRESS="in_progress","In progress"
        READY="ready","Ready for pickup"
        COMPLETED="completed","Completed"
        CANCELLED="cancelled","Cancelled"
    motorcycle=models.ForeignKey(CustomerMotorcycle,on_delete=models.CASCADE,related_name="appointments")
    requested_date=models.DateField()
    concern=models.TextField(max_length=800)
    status=models.CharField(max_length=16,choices=Status.choices,default=Status.REQUESTED)
    token_amount=models.DecimalField(max_digits=8,decimal_places=2,default=0)
    quoted_total=models.DecimalField(max_digits=9,decimal_places=2,default=0)
    service_pricing=models.ForeignKey(MotorcycleServicePricing,on_delete=models.PROTECT,related_name="appointments",null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=["-requested_date","-created_at"]
        constraints=[
            models.CheckConstraint(condition=Q(token_amount__gte=0),name="appointment_token_nonnegative"),
            models.CheckConstraint(condition=Q(token_amount__lte=F("quoted_total")),name="appointment_token_lte_quote"),
        ]
    def __str__(self): return f"Appointment #{self.pk} — {self.motorcycle.registration_number}"

class ServiceRecord(models.Model):
    motorcycle=models.ForeignKey(CustomerMotorcycle,on_delete=models.CASCADE,related_name="service_records")
    appointment=models.OneToOneField(ServiceAppointment,on_delete=models.SET_NULL,related_name="service_record",null=True,blank=True)
    service_date=models.DateField(default=timezone.localdate)
    odometer_reading=models.PositiveIntegerField()
    work_summary=models.TextField(max_length=1200)
    oil_brand_grade=models.CharField(max_length=100,blank=True)
    brake_pad_type=models.CharField(max_length=100,blank=True)
    brake_fluid_type=models.CharField(max_length=100,blank=True)
    next_service_odometer=models.PositiveIntegerField(blank=True,null=True)
    next_service_date=models.DateField(blank=True,null=True)
    technician=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="motorcorp_services")
    class Meta:
        ordering=["-service_date","-id"]
        constraints=[models.CheckConstraint(condition=Q(odometer_reading__gte=0),name="service_odometer_nonnegative")]
    def __str__(self): return f"{self.motorcycle.registration_number} — {self.service_date}"

class MaintenanceItem(models.Model):
    class Condition(models.TextChoices):
        GOOD="good","Good"
        MONITOR="monitor","Monitor"
        DUE="due","Due for replacement"
        REPLACED="replaced","Replaced"
    motorcycle=models.ForeignKey(CustomerMotorcycle,on_delete=models.CASCADE,related_name="maintenance_items")
    component=models.ForeignKey(MotorcycleComponent,on_delete=models.PROTECT,related_name="maintenance_items",null=True,blank=True)
    item_name=models.CharField(max_length=80)
    condition=models.CharField(max_length=12,choices=Condition.choices,default=Condition.GOOD)
    last_replaced_on=models.DateField(blank=True,null=True)
    next_due_odometer=models.PositiveIntegerField(blank=True,null=True)
    notes=models.CharField(max_length=240,blank=True)
    class Meta:
        ordering=["item_name"]
        constraints=[models.UniqueConstraint(fields=["motorcycle", "component"], condition=Q(component__isnull=False), name="uniq_bike_component")]
    def __str__(self): return f"{self.motorcycle.registration_number} — {self.item_name}"

class SparePart(models.Model):
    name=models.CharField(max_length=100,unique=True)
    category=models.CharField(max_length=60)
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
    stock_quantity=models.PositiveIntegerField(default=0)
    class Meta:
        ordering=["category", "name"]
        constraints=[models.CheckConstraint(condition=Q(unit_price__gte=0),name="spare_part_price_nonnegative")]
    @property
    def image_asset(self):
        assets = {
            "Engine oil 10W-40": "engine_oil_10w40.webp",
            "Engine oil 10W-50": "engine_oil_10w50.webp",
            "Oil filter": "oil_filter.webp",
            "Air filter": "air_filter.webp",
            "Front brake pads": "front_brake_pads.webp",
            "Rear brake pads": "rear_brake_pads.webp",
            "Brake fluid DOT 4": "brake_fluid_dot4.webp",
            "Chain lubricant": "chain_lubricant.webp",
        }
        return assets.get(self.name, "")

    def __str__(self): return self.name

class ServiceRecordPart(models.Model):
    service_record=models.ForeignKey(ServiceRecord,on_delete=models.CASCADE,related_name="parts_used")
    spare_part=models.ForeignKey(SparePart,on_delete=models.PROTECT,related_name="service_usages")
    quantity=models.PositiveIntegerField(default=1)
    unit_price_at_service=models.DecimalField(max_digits=10,decimal_places=2)
    class Meta:
        constraints=[
            models.UniqueConstraint(fields=["service_record","spare_part"],name="uniq_part_per_service"),
            models.CheckConstraint(condition=Q(quantity__gt=0),name="service_part_quantity_positive"),
        ]
    def __str__(self): return f"{self.spare_part} × {self.quantity}"

class Feedback(models.Model):
    motorcycle=models.ForeignKey(CustomerMotorcycle,on_delete=models.CASCADE,related_name="feedback")
    rating=models.PositiveSmallIntegerField()
    message=models.TextField(max_length=700)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering=["-created_at"]
        constraints=[models.CheckConstraint(condition=Q(rating__gte=1,rating__lte=5),name="feedback_rating_1_to_5")]
    def __str__(self): return f"{self.motorcycle.registration_number} — {self.rating}/5"

class CustomisationRequest(models.Model):
    class Status(models.TextChoices):
        RECEIVED = "received", "Received"
        REVIEWING = "reviewing", "Under review"
        QUOTED = "quoted", "Quotation prepared"
        APPROVED = "approved", "Approved"
        COMPLETED = "completed", "Completed"
        DECLINED = "declined", "Declined"
    class RequestType(models.TextChoices):
        PAINT = "paint", "Paint and finish"
        WHEELS = "wheels", "Wheels and tyres"
        ERGONOMICS = "ergonomics", "Ergonomics"
        PERFORMANCE = "performance", "Performance parts"
        FULL_BUILD = "full_build", "Custom build consultation"
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="customisation_requests")
    motorcycle = models.ForeignKey(CustomerMotorcycle, on_delete=models.SET_NULL, null=True, blank=True, related_name="customisation_requests")
    request_type = models.CharField(max_length=16, choices=RequestType.choices)
    paint_finish = models.CharField(max_length=40, blank=True)
    paint_hex = models.CharField(max_length=7, blank=True)
    details = models.TextField(max_length=1000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.RECEIVED)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["-created_at"]
    def __str__(self):
        return f"Custom request #{self.pk} — {self.customer.username}"


class PaymentVerification(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Awaiting staff verification"
        VERIFIED = "verified", "Verified"
        REJECTED = "rejected", "Not verified"
    appointment = models.ForeignKey(ServiceAppointment, on_delete=models.CASCADE, related_name="payment_submissions")
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="payment_submissions")
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    upi_reference = models.CharField(max_length=80)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    submitted_at = models.DateTimeField(auto_now_add=True)
    verified_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="verified_motorcorp_payments")
    verified_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        ordering = ["-submitted_at"]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="payment_amount_positive"),
            models.UniqueConstraint(fields=["upi_reference"], name="uniq_motorcorp_upi_reference"),
            models.UniqueConstraint(
                fields=["appointment"],
                condition=Q(status__in=["pending", "verified"]),
                name="one_active_payment_per_appointment",
            ),
        ]
    def __str__(self):
        return f"Payment {self.pk} · {self.get_status_display()}"
