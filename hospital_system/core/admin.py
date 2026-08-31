from django.contrib import admin
from .models import Department, DoctorProfile, PatientProfile, Appointment, Prescription, Bill

admin.site.register(Department)
admin.site.register(DoctorProfile)
admin.site.register(PatientProfile)
admin.site.register(Appointment)
admin.site.register(Prescription)
admin.site.register(Bill)
