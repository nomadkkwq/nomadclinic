from django.contrib import admin
from .models import Patient, Doctor, Appointment


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'iin', 'birth_date', 'phone', 'created_at']
    search_fields = ['full_name', 'iin']
    list_filter = ['created_at']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'specialization', 'experience_years', 'phone']
    search_fields = ['full_name']
    list_filter = ['specialization']


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ['patient', 'doctor', 'appointment_date', 'status']
    search_fields = ['patient__full_name', 'patient__iin', 'doctor__full_name']
    list_filter = ['status', 'appointment_date', 'doctor']
    date_hierarchy = 'appointment_date'
