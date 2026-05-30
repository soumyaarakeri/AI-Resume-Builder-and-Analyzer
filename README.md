# ⚡ CareerForge AI — Intelligent Resume Builder & ATS Optimization Platform

> A production-ready Django SaaS application for AI-powered resume building, ATS analysis, and career optimization.

![Django](https://img.shields.io/badge/Django-4.2-green?logo=django)
![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-orange?logo=openai)
![TailwindCSS](https://img.shields.io/badge/Tailwind-CDN-38bdf8?logo=tailwindcss)

---

## 🌟 Features

### 🤖 AI Resume Builder
- **OpenAI GPT-4 Integration** — Generate ATS-friendly professional summaries, rewrite experience bullets with strong action verbs, and suggest quantified achievements
- **5 Premium Templates** — Tech, Corporate, Minimal, Creative, and Modern
- **Domain Targeting** — Specialized optimization for Data Science, Web Dev, Finance, MBA, Marketing, DevOps, and more
- **Custom Accent Colors** — Personalize resume color themes
- **Real-time Live Preview** — See changes instantly as you type
- **High-quality PDF Export** — Professional-grade PDF generation via ReportLab

### 📊 ATS Score Analyzer
- **File Upload** — PDF and DOCX parsing via pdfplumber and python-docx
- **ATS Score (0–100)** — Weighted composite score from keyword match, format, content, and section quality
- **Keyword Analysis** — Matched vs. missing keywords with frequency-based prioritization
- **Section Detection** — Automatic detection of Summary, Experience, Education, Skills sections
- **Improvement Suggestions** — Actionable tips with specific missing keywords
- **Scan History** — Track all past analyses with filterable dashboard

### 🔀 Version Control System
- **Multiple Resume Versions** — Save and manage version history per resume
- **Side-by-side Diff** — Compare any two versions with colored unified diff output
- **One-click Restore** — Restore any previous version (always creates a new version, never destructive)
- **Version Metadata** — Track creation date, ATS score, and completion status per version

### 🎨 Premium SaaS UI/UX
- **Dark Theme** — Deep space dark with electric violet/cyan accents
- **Glassmorphism** — Layered glass cards with backdrop blur
- **Animated Components** — Smooth slide-up animations, glow effects, counter animations
- **Responsive Sidebar** — Fixed navigation with collapsible mobile menu
- **Loading States** — Skeleton loading, AI overlay animation, progress indicators
- **Real-time Feedback** — Live resume preview, character counters, completion percentages

---

## 🏗️ Architecture

```
careerforge/
├── apps/
│   ├── accounts/          # User auth (AbstractUser), registration, profiles
│   ├── resumes/           # Resume CRUD, builder, PDF export, version control
│   ├── ats_analyzer/      # ATS scoring engine, keyword analysis, report management
│   └── api/               # Django REST Framework endpoints
├── templates/
│   ├── base.html          # Master layout with sidebar, glassmorphism UI
│   ├── accounts/          # Login, Register, Profile
│   ├── dashboard/         # Main analytics dashboard
│   ├── resumes/           # Builder, Detail, List, Versions
│   └── ats/               # Analyzer, Results, History
├── static/                # CSS, JS assets
├── media/                 # Uploaded files
└── careerforge/           # Django project settings, URLs, WSGI
```

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 4.2, Django REST Framework |
| Database | SQLite (dev) / PostgreSQL (prod) |
| AI | OpenAI GPT-4 (with intelligent mock fallback) |
| PDF Parsing | pdfplumber (PDF), python-docx (DOCX) |
| PDF Generation | ReportLab |
| Frontend | Tailwind CSS CDN, Vanilla JS |
| Fonts | Syne (display) + DM Sans (body) + JetBrains Mono |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- pip

### Installation

```bash
# 1. Clone or unzip the project
cd careerforge

# 2. Run automated setup
bash setup.sh

# 3. Or manually:
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# 5. Database setup
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser

# 6. Run the server
python manage.py runserver
```

### Environment Variables

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
OPENAI_API_KEY=sk-your-openai-api-key    # Optional — uses mock AI if empty
ALLOWED_HOSTS=localhost,127.0.0.1
DATABASE_URL=sqlite:///db.sqlite3        # Or PostgreSQL URL for production
```

> **Note:** The platform works without an OpenAI key using intelligent mock responses for demo purposes.

---

## 📡 REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET/POST | `/api/resumes/` | List/Create resumes |
| GET/PUT/DELETE | `/api/resumes/{id}/` | Resume CRUD |
| POST | `/api/resumes/{id}/ai_optimize/` | AI optimize a resume |
| GET | `/api/ats-reports/` | List ATS reports |
| POST | `/api/generate-summary/` | Generate AI summary |
| GET | `/api/dashboard-stats/` | Analytics data |

All endpoints require session authentication (login first).

---

## 🧠 AI Integration

The `AIResumeService` class in `apps/resumes/ai_service.py` handles:
- **Professional Summary Generation** — Domain-aware, quantified, ATS-optimized
- **Experience Bullet Rewriting** — Action verb replacement, metric injection
- **Skills Optimization** — Domain-specific skill gap analysis
- **Mock Mode** — Returns realistic demo content when no API key is provided

---

## 📊 ATS Scoring Algorithm

Scores are computed as a weighted composite:

| Component | Weight | Method |
|-----------|--------|--------|
| Keyword Match | 40% | TF-IDF-style keyword extraction + matching |
| Section Completeness | 25% | Detection of 5 critical resume sections |
| Content Quality | 25% | Action verbs + quantified achievements |
| Format Quality | 10% | Special character / length checks |

---

## 🚢 Production Deployment

```bash
# PostgreSQL
pip install psycopg2-binary
# Set DATABASE_URL=postgresql://user:pass@host/dbname

# Gunicorn
pip install gunicorn
gunicorn careerforge.wsgi:application

# Static files (WhiteNoise already configured)
python manage.py collectstatic
```

---

## 👨‍💻 Author

Built as a portfolio-defining, production-ready Django SaaS project demonstrating:
- **AI Integration** (OpenAI GPT-4)
- **File Processing** (pdfplumber, python-docx, ReportLab)
- **REST API Design** (Django REST Framework)
- **Advanced Django Patterns** (Custom User, Version Control, Signals)
- **Premium Frontend** (Glassmorphism, Animations, Dark UI)

---

*CareerForge AI — Built with ❤️ and Django*
