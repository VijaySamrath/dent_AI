import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import JsonResponse, StreamingHttpResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from .models import Patient, Visit, TreatmentPlan, RiskFlag, PatientEducation, DentistProfile
from ai_engine.engine import analyze_visit, check_drug_interactions, generate_patient_education, live_copilot_query


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        messages.error(request, 'Invalid credentials')
    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    dentist = get_object_or_404(DentistProfile, user=request.user)
    today = timezone.now().date()
    context = {
        'dentist': dentist,
        'total_patients': dentist.patients.count(),
        'today_visits': dentist.visits.filter(scheduled_at__date=today).count(),
        'pending_visits': dentist.visits.filter(status='scheduled').count(),
        'recent_visits': dentist.visits.filter(status__in=['completed','in_progress'])[:5],
        'upcoming_visits': dentist.visits.filter(
            scheduled_at__date=today, status='scheduled'
        ).select_related('patient')[:10],
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def patient_list(request):
    dentist = get_object_or_404(DentistProfile, user=request.user)
    q = request.GET.get('q', '')
    patients = dentist.patients.all()
    if q:
        patients = patients.filter(
            first_name__icontains=q
        ) | patients.filter(last_name__icontains=q)
    return render(request, 'dashboard/patients.html', {
        'patients': patients, 'dentist': dentist, 'query': q
    })


@login_required
def patient_detail(request, pk):
    dentist = get_object_or_404(DentistProfile, user=request.user)
    patient = get_object_or_404(Patient, pk=pk, dentist=dentist)
    visits = patient.visits.all()[:10]
    return render(request, 'dashboard/patient_detail.html', {
        'patient': patient, 'visits': visits, 'dentist': dentist
    })


@login_required
def visit_detail(request, pk):
    dentist = get_object_or_404(DentistProfile, user=request.user)
    visit = get_object_or_404(Visit, pk=pk, dentist=dentist)
    treatment_plans = visit.treatment_plans.all()
    risk_flags = visit.risk_flags.all()
    education = getattr(visit, 'education_doc', None)
    return render(request, 'dashboard/visit.html', {
        'visit': visit,
        'patient': visit.patient,
        'treatment_plans': treatment_plans,
        'risk_flags': risk_flags,
        'education': education,
        'dentist': dentist,
    })


@login_required
@require_POST
def api_analyze_visit(request, visit_pk):
    """Trigger AI analysis for a visit."""
    dentist = get_object_or_404(DentistProfile, user=request.user)
    visit = get_object_or_404(Visit, pk=visit_pk, dentist=dentist)

    patient = visit.patient
    patient_context = {
        'name': patient.full_name,
        'age': patient.age,
        'gender': patient.gender,
        'blood_type': patient.blood_type,
        'allergies': patient.allergies,
        'current_medications': patient.current_medications,
        'medical_history': patient.medical_history,
        'dental_history': patient.dental_history,
    }

    result = analyze_visit(
        patient_context=patient_context,
        chief_complaint=visit.chief_complaint,
        clinical_notes=visit.clinical_notes,
    )

    if 'error' not in result:
        # Save treatment plan
        plan, _ = TreatmentPlan.objects.get_or_create(visit=visit)
        plan.ai_suggestions = result.get('treatment_suggestions', [])
        plan.cdt_codes = [s.get('cdt_code') for s in result.get('treatment_suggestions', []) if s.get('cdt_code')]
        plan.icd_codes = result.get('icd_codes', [])
        plan.save()

        # Save risk flags
        visit.risk_flags.all().delete()
        for flag in result.get('risk_flags', []):
            RiskFlag.objects.create(
                visit=visit,
                severity=flag.get('severity', 'low'),
                category=flag.get('category', 'General'),
                description=flag.get('description', ''),
                recommendation=flag.get('recommendation', ''),
            )

    return JsonResponse(result)


@login_required
@require_POST
def api_copilot_query(request, visit_pk):
    """Live copilot question during a visit."""
    dentist = get_object_or_404(DentistProfile, user=request.user)
    visit = get_object_or_404(Visit, pk=visit_pk, dentist=dentist)

    data = json.loads(request.body)
    question = data.get('question', '')
    notes_so_far = data.get('notes', visit.clinical_notes)

    patient = visit.patient
    patient_context = {
        'name': patient.full_name,
        'age': patient.age,
        'allergies': patient.allergies,
        'medications': patient.current_medications,
        'history': patient.medical_history,
    }

    answer = live_copilot_query(patient_context, notes_so_far, question)
    return JsonResponse({'answer': answer})


@login_required
@require_POST
def api_generate_education(request, visit_pk):
    """Generate patient education document for a visit."""
    dentist = get_object_or_404(DentistProfile, user=request.user)
    visit = get_object_or_404(Visit, pk=visit_pk, dentist=dentist)

    plan = visit.treatment_plans.first()
    procedures = []
    if plan:
        procedures = [s.get('procedure', '') for s in plan.ai_suggestions]

    data = json.loads(request.body) if request.body else {}
    language = data.get('language', 'en')

    content = generate_patient_education(
        patient_name=visit.patient.first_name,
        procedures_done=procedures,
        special_instructions=visit.clinical_notes,
        language=language,
    )

    edu, _ = PatientEducation.objects.get_or_create(visit=visit)
    edu.content = content
    edu.language = language
    edu.save()

    return JsonResponse({'content': content})


@login_required
@require_POST
def api_update_visit_notes(request, visit_pk):
    """Save clinical notes during a visit."""
    dentist = get_object_or_404(DentistProfile, user=request.user)
    visit = get_object_or_404(Visit, pk=visit_pk, dentist=dentist)
    data = json.loads(request.body)
    visit.clinical_notes = data.get('notes', visit.clinical_notes)
    visit.chief_complaint = data.get('chief_complaint', visit.chief_complaint)
    visit.status = 'in_progress'
    visit.save()
    return JsonResponse({'status': 'saved'})
