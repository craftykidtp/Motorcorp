from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from pathlib import Path
from .models import (UserProfile, Spare, UploadedDocument, CustomerMotorcycle,
    ServiceAppointment, Feedback, MotorcycleModel, MotorcycleServicePricing, SparePart,
    ALLOWED_DOCUMENT_EXTENSIONS, MAX_DOCUMENT_SIZE)

class StyledModelForm(forms.ModelForm):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class","form-control")

class SignUpForm(UserCreationForm):
    email=forms.EmailField()
    first_name=forms.CharField(max_length=150,required=False)
    last_name=forms.CharField(max_length=150,required=False)
    class Meta:
        model=User
        fields=("username","first_name","last_name","email")
    def clean_email(self):
        email=self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists(): raise forms.ValidationError("This email is already registered.")
        return email
    def save(self,commit=True):
        user=super().save(commit=False)
        user.email=self.cleaned_data["email"]
        user.first_name=self.cleaned_data.get("first_name","")
        user.last_name=self.cleaned_data.get("last_name","")
        if commit:
            user.save()
            UserProfile.objects.update_or_create(user=user,defaults={"role":UserProfile.Role.CUSTOMER})
        return user

class ProfileImageForm(StyledModelForm):
    class Meta:
        model=UserProfile
        fields=("profile_image",)

class MotorcycleForm(StyledModelForm):
    class Meta:
        model=CustomerMotorcycle
        fields=("model","registration_number","nickname","purchase_date","current_odometer","colour")
        widgets={"purchase_date":forms.DateInput(attrs={"type":"date"}),"current_odometer":forms.NumberInput(attrs={"min":0})}
    def clean_registration_number(self):
        return self.cleaned_data["registration_number"].strip().upper()

class AppointmentForm(StyledModelForm):
    class Meta:
        model=ServiceAppointment
        fields=("motorcycle","service_pricing","requested_date","concern")
        widgets={"requested_date":forms.DateInput(attrs={"type":"date"}),"concern":forms.Textarea(attrs={"rows":3})}
    def __init__(self,*args,user=None,**kwargs):
        super().__init__(*args,**kwargs)
        if user is not None:
            bikes = CustomerMotorcycle.objects.filter(owner=user).select_related("model")
            model_ids = bikes.values_list("model_id", flat=True)
            self.fields["motorcycle"].queryset = bikes
            self.fields["service_pricing"].queryset = MotorcycleServicePricing.objects.filter(
                motorcycle_model_id__in=model_ids, service__is_active=True, is_active=True
            ).select_related("motorcycle_model", "service").order_by("motorcycle_model__manufacturer", "service__display_order")
            self.fields["service_pricing"].label = "Service and model-specific estimate"
            self.fields["service_pricing"].required = True
    def clean(self):
        cleaned = super().clean()
        motorcycle = cleaned.get("motorcycle")
        pricing = cleaned.get("service_pricing")
        if not pricing:
            self.add_error("service_pricing", "Choose a service estimate before submitting the appointment.")
        elif motorcycle and pricing.motorcycle_model_id != motorcycle.model_id:
            self.add_error("service_pricing", "Choose a service estimate for the selected motorcycle model.")
        return cleaned

class FeedbackForm(StyledModelForm):
    class Meta:
        model=Feedback
        fields=("motorcycle","rating","message")
        widgets={"message":forms.Textarea(attrs={"rows":3}),"rating":forms.NumberInput(attrs={"min":1,"max":5})}
    def __init__(self,*args,user=None,**kwargs):
        super().__init__(*args,**kwargs)
        if user is not None: self.fields["motorcycle"].queryset=CustomerMotorcycle.objects.filter(owner=user)

class ServiceUpdateForm(StyledModelForm):
    class Meta:
        model=ServiceAppointment
        fields=("status",)

class ServiceRecordForm(StyledModelForm):
    class Meta:
        from .models import ServiceRecord
        model=ServiceRecord
        fields=("motorcycle","service_date","odometer_reading","work_summary","oil_brand_grade","brake_pad_type","brake_fluid_type","next_service_odometer","next_service_date")
        widgets={"service_date":forms.DateInput(attrs={"type":"date"}),"next_service_date":forms.DateInput(attrs={"type":"date"})}

class SpareForm(StyledModelForm):
    class Meta:
        model=Spare
        fields=("name","category","price","stock")

class SparePartForm(StyledModelForm):
    class Meta:
        model = SparePart
        fields = ("name", "category", "unit_price", "stock_quantity")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Front brake pads"}),
            "category": forms.TextInput(attrs={"placeholder": "Brakes, Lubricants, Filters..."}),
            "unit_price": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "stock_quantity": forms.NumberInput(attrs={"min": "0", "step": "1"}),
        }
    def clean_name(self):
        return self.cleaned_data["name"].strip()
    def clean_unit_price(self):
        value = self.cleaned_data["unit_price"]
        if value < 0:
            raise forms.ValidationError("Unit price cannot be negative.")
        return value

class DocumentUploadForm(StyledModelForm):
    class Meta:
        model=UploadedDocument
        fields=("title","description","visibility","file")
    def clean_file(self):
        f=self.cleaned_data["file"]
        if Path(f.name).suffix.lower() not in ALLOWED_DOCUMENT_EXTENSIONS: raise forms.ValidationError("Unsupported file type.")
        if f.size>MAX_DOCUMENT_SIZE: raise forms.ValidationError("Maximum upload size is 10 MB.")
        return f
