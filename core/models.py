from django.db import models
from django.contrib.auth.models import User
import uuid


class DentistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    license_number = models.CharField(max_length=50, blank=True)
    specialty = models.CharField(max_length=100, default='General Dentistry')
    clinic_name = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.user.get_full_name() or self.user.username}"


class Patient(models.Model):
    BLOOD_TYPES = [('A+','A+'),('A-','A-'),('B+','B+'),('B-','B-'),
                   ('AB+','AB+'),('AB-','AB-'),('O+','O+'),('O-','O-'),('Unknown','Unknown')]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dentist = models.ForeignKey(DentistProfile, on_delete=models.CASCADE, related_name='patients')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=20, choices=[('M','Male'),('F','Female'),('O','Other')])
    blood_type = models.CharField(max_length=10, choices=BLOOD_TYPES, default='Unknown')
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    emergency_contact = models.CharField(max_length=200, blank=True)
    allergies = models.TextField(blank=True, help_text='Comma-separated list of allergies')
    current_medications = models.TextField(blank=True, help_text='Current medications list')
    medical_history = models.TextField(blank=True)
    dental_history = models.TextField(blank=True)
    insurance_provider = models.CharField(max_length=100, blank=True)
    insurance_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        from datetime import date
        today = date.today()
        return today.year - self.date_of_birth.year - (
            (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
        )


class Visit(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Scheduled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='visits')
    dentist = models.ForeignKey(DentistProfile, on_delete=models.CASCADE, related_name='visits')
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled')
    chief_complaint = models.TextField(blank=True)
    clinical_notes = models.TextField(blank=True)
    vitals_bp = models.CharField(max_length=20, blank=True)
    vitals_pulse = models.IntegerField(null=True, blank=True)
    pain_level = models.IntegerField(null=True, blank=True, help_text='0-10 scale')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-scheduled_at']

    def __str__(self):
        return f"{self.patient} - {self.scheduled_at.strftime('%Y-%m-%d')}"


class TreatmentPlan(models.Model):
    STATUS_CHOICES = [
        ('ai_suggested', 'AI Suggested'),
        ('dentist_reviewed', 'Dentist Reviewed'),
        ('approved', 'Approved'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    visit = models.ForeignKey(Visit, on_delete=models.CASCADE, related_name='treatment_plans')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ai_suggested')
    ai_suggestions = models.JSONField(default=dict)
    dentist_notes = models.TextField(blank=True)
    cdt_codes = models.JSONField(default=list)
    icd_codes = models.JSONField(default=list)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Plan for {self.visit}"


class RiskFlag(models.Model):
    SEVERITY_CHOICES = [('low','Low'),('medium','Medium'),('high','High'),('critical','Critical')]

    visit = models.ForeignKey(Visit, on_delete=models.CASCADE, related_name='risk_flags')
    severity = models.CharField(max_length=10, choices=SEVERITY_CHOICES)
    category = models.CharField(max_length=50)
    description = models.TextField()
    recommendation = models.TextField()
    acknowledged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-severity', '-created_at']

    def __str__(self):
        return f"[{self.severity.upper()}] {self.category} - {self.visit.patient}"


class PatientEducation(models.Model):
    visit = models.OneToOneField(Visit, on_delete=models.CASCADE, related_name='education_doc')
    content = models.TextField()
    language = models.CharField(max_length=10, default='en')
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Education for {self.visit.patient} - {self.visit.scheduled_at.date()}"
