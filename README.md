# DentAI Copilot 🦷

**AI-powered clinical assistant for dentists** — the first real-time copilot that sits beside you during patient visits.

## What It Does

| Feature | Description |
|---|---|
| **Live AI Analysis** | Type clinical notes → AI returns treatment plan, ICD codes, CDT codes instantly |
| **Drug Interaction Checker** | Auto-cross-references patient medications vs planned procedures |
| **Risk Flag Engine** | Flags critical risks (anticoagulants, allergies, systemic conditions) |
| **CDT/ICD Auto-coding** | AI suggests billing codes from the treatment plan |
| **Patient Education Generator** | Personalized post-visit care instructions, any language |
| **AI Copilot Q&A** | Ask any clinical question during a visit, with full patient context |

## Quick Start

```bash
# 1. Clone and install
cd dentai_copilot
pip install -r requirements.txt

# 2. Configure
cp .env.example .env
# Edit .env — add your ANTHROPIC_API_KEY

# 3. Set up database
python manage.py migrate
python manage.py createsuperuser

# 4. Run
python manage.py runserver
```

Visit: http://127.0.0.1:8000/  
Demo login: `demo` / `demo1234`

## Project Structure

```
dentai_copilot/
├── core/               # Patient, Visit, TreatmentPlan, RiskFlag models + views
├── ai_engine/          # Claude API integration (engine.py)
│   └── engine.py       # analyze_visit(), check_drug_interactions(), live_copilot_query()
├── clinical/           # Clinical logic (extend here)
├── education/          # Patient education module (extend here)
├── templates/
│   └── dashboard/      # All HTML templates
├── dentai_copilot/
│   ├── settings.py     # Django settings
│   └── urls.py         # URL routing
└── .env.example        # Environment config
```

## API Endpoints

| Method | URL | Description |
|---|---|---|
| POST | `/api/visits/<id>/analyze/` | Run full AI clinical analysis |
| POST | `/api/visits/<id>/copilot/` | Ask AI a question with patient context |
| POST | `/api/visits/<id>/education/` | Generate patient education doc |
| POST | `/api/visits/<id>/notes/` | Auto-save clinical notes |

## Environment Variables

```env
ANTHROPIC_API_KEY=sk-ant-...
SECRET_KEY=your-django-secret-key
DEBUG=True
# DB_NAME=dentai      # Uncomment for PostgreSQL
# DB_USER=postgres
# DB_PASSWORD=
# DB_HOST=localhost
# REDIS_URL=redis://localhost:6379/0  # For Celery
```

## Production Roadmap

- [ ] Switch SQLite → PostgreSQL + pgvector for embeddings
- [ ] Add RAG over ADA clinical guidelines PDF corpus  
- [ ] Implement Celery background tasks for heavy AI jobs
- [ ] Add voice-to-text note dictation (Whisper API)
- [ ] X-ray image analysis integration (vision model)
- [ ] Multi-clinic / multi-dentist support
- [ ] HIPAA-compliant audit logging
- [ ] Patient portal (appointment booking, education doc download)

## Tech Stack

- **Backend**: Django 5 + Django REST Framework
- **AI**: Anthropic Claude (claude-sonnet-4-20250514)
- **Database**: SQLite (dev) / PostgreSQL (prod)
- **Frontend**: Vanilla JS + custom CSS (no framework needed)
- **Task Queue**: Celery + Redis (optional)

---
Built with Claude API · DentAI Copilot v1.0
