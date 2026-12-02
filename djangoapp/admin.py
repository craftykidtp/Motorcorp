from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import *
class ProfileInline(admin.StackedInline):
    model=UserProfile; can_delete=False; extra=0; max_num=1
class MotorcorpUserAdmin(UserAdmin):
    inlines=(ProfileInline,)
admin.site.unregister(User); admin.site.register(User,MotorcorpUserAdmin)
for model in [MotorcycleModel,MotorcycleComponent,MotorcycleModelComponent,WorkshopService,MotorcycleServicePricing,CustomerMotorcycle,ServiceAppointment,ServiceRecord,MaintenanceItem,SparePart,ServiceRecordPart,Feedback,Spare,UserProfile,UploadedDocument]:
    try: admin.site.register(model)
    except admin.sites.AlreadyRegistered: pass

from .models import CustomisationRequest
try:
    admin.site.register(CustomisationRequest)
except admin.sites.AlreadyRegistered:
    pass

from .models import PaymentVerification
try:
    admin.site.register(PaymentVerification)
except admin.sites.AlreadyRegistered:
    pass
