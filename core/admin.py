from django.contrib import admin
from .models import DentistProfile, Patient, Visit, TreatmentPlan, RiskFlag, PatientEducation


@admin.register(DentistProfile)
class DentistProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'specialty', 'clinic_name', 'license_number']


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'date_of_birth', 'gender', 'phone', 'dentist']
    search_fields = ['first_name', 'last_name', 'email']
    list_filter = ['gender', 'dentist']


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ['patient', 'dentist', 'scheduled_at', 'status']
    list_filter = ['status', 'dentist']
    search_fields = ['patient__first_name', 'patient__last_name']


@admin.register(TreatmentPlan)
class TreatmentPlanAdmin(admin.ModelAdmin):
    list_display = ['visit', 'status', 'created_at']
    list_filter = ['status']


@admin.register(RiskFlag)
class RiskFlagAdmin(admin.ModelAdmin):
    list_display = ['visit', 'severity', 'category', 'acknowledged']
    list_filter = ['severity', 'acknowledged']


@admin.register(PatientEducation)
class PatientEducationAdmin(admin.ModelAdmin):
    list_display = ['visit', 'language', 'generated_at']
