import json
import os
import anthropic
from django.conf import settings


DENTAL_SYSTEM_PROMPT = """You are DentAI Copilot, an expert AI clinical assistant for dentists. 
You have deep knowledge of:
- Dental procedures, anatomy, and pathology
- CDT (Current Dental Terminology) billing codes
- ICD-10-CM diagnostic codes used in dentistry
- Drug interactions relevant to dental procedures
- ADA clinical practice guidelines
- Patient risk stratification for dental procedures

Always respond in structured JSON unless asked otherwise.
Be precise, evidence-based, and flag any critical safety concerns immediately.
Never replace clinical judgment — always recommend the dentist confirms findings."""


def get_client():
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def analyze_visit(patient_context: dict, chief_complaint: str, clinical_notes: str) -> dict:
    """
    Main AI analysis: given patient info + visit notes, return structured clinical insights.
    Returns: treatment suggestions, risk flags, CDT codes, ICD codes.
    """
    client = get_client()

    prompt = f"""Analyze this dental visit and return a JSON object with the following keys:
- treatment_suggestions: list of objects with {{procedure, rationale, priority (1-5), cdt_code, estimated_cost_usd}}
- risk_flags: list of objects with {{severity (low/medium/high/critical), category, description, recommendation}}
- icd_codes: list of objects with {{code, description}}
- clinical_summary: string (2-3 sentence clinical summary)
- follow_up_timeline: string (recommended follow-up)

PATIENT CONTEXT:
{json.dumps(patient_context, indent=2)}

CHIEF COMPLAINT:
{chief_complaint}

CLINICAL NOTES:
{clinical_notes}

Return ONLY valid JSON, no markdown, no explanation."""

    message = client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=2000,
        system=DENTAL_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: return raw text wrapped
        return {"error": "Could not parse AI response", "raw": raw}


def check_drug_interactions(medications: list, planned_procedures: list) -> dict:
    """
    Check for drug interactions given current meds and planned dental procedures.
    """
    client = get_client()

    prompt = f"""Check for drug interactions and contraindications between these medications and planned dental procedures.
Return JSON with:
- interactions: list of {{drug, interaction_type, severity, description, recommendation}}
- safe_to_proceed: boolean
- pre_procedure_notes: list of strings

CURRENT MEDICATIONS: {json.dumps(medications)}
PLANNED PROCEDURES: {json.dumps(planned_procedures)}

Return ONLY valid JSON."""

    message = client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=1000,
        system=DENTAL_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = message.content[0].text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"error": "Parse error", "raw": raw}


def generate_patient_education(
    patient_name: str,
    procedures_done: list,
    special_instructions: str = "",
    language: str = "en"
) -> str:
    """
    Generate a personalized post-visit patient education document.
    """
    client = get_client()

    lang_instruction = f"Write in {language}." if language != "en" else ""

    prompt = f"""Generate a friendly, clear post-visit care instruction document for a dental patient.
{lang_instruction}
Use simple, plain language a patient can understand. Include:
1. What was done today (brief, non-technical)
2. Post-procedure care instructions (specific to procedures)
3. Warning signs to watch for
4. When to call the dentist
5. Next appointment reminder note

PATIENT NAME: {patient_name}
PROCEDURES: {json.dumps(procedures_done)}
SPECIAL INSTRUCTIONS FROM DENTIST: {special_instructions}

Write as a friendly document addressed to the patient. Use headings and bullet points."""

    message = client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=1500,
        system="You are a friendly dental patient educator. Write warm, clear, empathetic instructions.",
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text


def live_copilot_query(
    patient_context: dict,
    visit_notes_so_far: str,
    dentist_question: str
) -> str:
    """
    Real-time Q&A: dentist asks a specific clinical question during the visit.
    Returns a plain-text answer (suitable for streaming display).
    """
    client = get_client()

    context_str = json.dumps(patient_context, indent=2)
    prompt = f"""PATIENT CONTEXT:
{context_str}

VISIT NOTES SO FAR:
{visit_notes_so_far}

DENTIST QUESTION:
{dentist_question}

Answer concisely and clinically. If referencing a drug, code, or guideline, cite it.
Flag any safety concerns prominently."""

    message = client.messages.create(
        model=settings.CLAUDE_MODEL,
        max_tokens=800,
        system=DENTAL_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text
