# HireTech – AI Interview Assistance Management System
# Interview Preparation Assistant using Artificial Intelligence (HireTech)

**HireTech** is an intelligent, text-based AI Interview Assistance Management System built using **Python Flask**, **SQLite**, **Bootstrap 5**, and the **Google Gemini API**. It is designed specifically as a realistic, professional, and achievable project for a **3rd Semester MCA Minor Project** ("Practice • Improve • Get Hired").
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![SQLite](https://img.shields.io/badge/SQLite-3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-AI-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://aistudio.google.com/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![Chart.js](https://img.shields.io/badge/Chart.js-Analytics-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org/)

The application features three distinct portals (Candidate, Recruiter, and Admin) and integrates step-by-step AI question generation and evaluation with structured scoring and feedback, alongside automated PDF report generation.
> **"Practice • Improve • Get Hired"**  
> An intelligent, end-to-end AI-powered interview preparation, simulation, and talent acquisition platform designed to bridge the gap between job seekers and recruiters.

---

## 🚀 Key Features
## 📌 Table of Contents
- [Overview](#-overview)
- [System Architecture](#-system-architecture)
- [Key Features & Portals](#-key-features--portals)
  - [Candidate Portal](#1-candidate-portal)
  - [Recruiter Portal](#2-recruiter-portal)
  - [Administrator Portal](#3-administrator-portal)
- [AI Engine & Intelligence Pipeline](#-ai-engine--intelligence-pipeline)
- [Technology Stack](#-technology-stack)
- [Project Directory Structure](#-project-directory-structure)
- [Getting Started & Installation](#-getting-started--installation)
- [Demo Credentials](#-demo-credentials)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Screenshots & Visuals](#-screenshots--visuals)
- [License & Authors](#-license--authors)

### 👤 User Roles & Dashboards
* **Candidate Panel**: Setup practice sessions, complete profile folders, upload resumes (PDF/DOCX), track score progression using interactive line charts, view question-by-question evaluations, and download PDF reports.
* **Recruiter Panel**: Search candidates by name/skills, filter by CGPA, view profile cards and resumes, review detailed AI interview logs, shortlist or reject candidates (which triggers candidate notifications), and append evaluation remarks.
* **Admin Panel**: Manage user accounts (reset passwords, block/unblock, delete), create categories, manage the Question Bank (CRUD + CSV import/export), backup and restore the SQLite database, and view registration and completion statistics.
---

### 🤖 AI interview Module (Google Gemini & Local Fallback)
* **Text-Based AI Interview**: Evaluates accuracy, grammar, completeness, technical knowledge, and communication.
* **Question Bank Priority Fallback**:
  1. The system first checks the local SQLite `QuestionBank` database for matching questions.
  2. If local questions are exhausted, or if database questions are empty, it calls the **Google Gemini API** (`gemini-1.5-flash`) to generate questions dynamically.
  3. If the Gemini API key is missing or unavailable, the system automatically falls back to a pre-defined library of questions and performs heuristic evaluations locally, ensuring zero downtime.
## 🌟 Overview

**HireTech** is an enterprise-ready AI Interview Preparation and Placement Assistance System built with **Python Flask**, **SQLite**, **Bootstrap 5**, and the **Google Gemini Generative AI API**. 

The system automates the complete interview life cycle:
- For **Candidates**: Simulates realistic technical and behavioral interviews with real-time AI scoring, proctoring camera monitoring, ATS resume analysis, skill-gap diagnostics, and multi-domain test practice.
- For **Recruiters**: Provides tools for talent discovery, candidate search and filtering, resume inspection, automated AI evaluation transcripts, and streamlined shortlisting/rejection workflows.
- For **Administrators**: Delivers comprehensive platform oversight, category curation, user governance, database backup/recovery, and AI model orchestration.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    User([User Request / Browser]) --> WebApp[Flask Application Core]
    
    subgraph Security & Middleware
        Auth[Flask-Login & Werkzeug Auth]
        CSRF[Flask-WTF CSRF Protection]
        SMTP[Direct SMTP Email Service]
    end
    WebApp --> Security & Middleware
    
    subgraph Business Logic & Routes
        Cand[Candidate Route]
        Rec[Recruiter Route]
        Adm[Admin Route]
        Intv[Interview Engine Route]
    end
    WebApp --> Business Logic & Routes
    
    subgraph Intelligence Services
        Gemini[Google Gemini API / LLM]
        Fallback[Local Fallback Heuristic Engine]
        ResumeParser[PDF/DOCX Resume & ATS Parser]
        PDFGen[ReportLab PDF Scorecard Generator]
    end
    Intv --> Gemini
    Gemini -.->|On Quota / Offline| Fallback
    Cand --> ResumeParser
    Intv --> PDFGen
    
    subgraph Data Layer
        DB[(SQLite3 ORM Database)]
        Backups[(Automated Backups)]
    end
    Business Logic & Routes --> DB
    Adm --> Backups
```

---

## 🚀 Key Features & Portals

### 1. 👨‍🎓 Candidate Portal
* **Live AI Mock Interview Simulation**:
  * Real-time technical and HR interview sessions powered by Gemini AI.
  * WebCam & face posture monitoring for proctored interview practice.
  * Instant speech/text evaluation assessing accuracy, technical depth, grammar, completeness, and communication skills.
* **Resume & ATS Suite**:
  * Resume upload and parsing (`.pdf`, `.docx`).
  * Automated ATS score generation with keyword density and formatting feedback.
  * **Job Description (JD) Match Analysis**: Match resume profiles against specific job postings to detect missing keywords and skill gaps.
* **Targeted Practice Modules**:
  * **MCQ Practice**: Multi-category technical questions with immediate answers and rationales.
  * **Aptitude Practice**: Quantitative, logical, and verbal aptitude training.
  * **Coding Practice**: Core algorithmic problem-solving tests.
* **Performance Dashboard & PDF Reports**:
  * Interactive score progression charts via Chart.js.
  * Automated branded PDF report generation with question-by-question evaluations via ReportLab.
* **Company Opportunities**:
  * Browse recruitment drives, submit applications, and track application statuses.

### 2. 👔 Recruiter Portal
* **Candidate Discovery & Search**:
  * Filter candidates by specific technical skills, qualifications, CGPA, and interview performance metrics.
* **Interview Logs & Transcripts**:
  * Access granular AI evaluation logs, audio transcripts, and posture metrics for every candidate attempt.
* **Application Lifecycle Management**:
  * Shortlist or reject candidates with custom notes.
  * Schedule formal interview rounds; automatically triggers candidate notifications and email alerts.
* **Interview Template Creator**:
  * Create custom interview slots, defining question categories, difficulty levels, and pass thresholds.

### 3. 🛡️ Administrator Portal
* **User Management**:
  * Activate, deactivate, or block candidates and recruiters.
  * Secure password reset triggers.
* **Category & Question Bank Control**:
  * Full CRUD control over technical and HR interview categories.
  * Central Question Bank with automated seeding and CSV import/export capabilities.
* **AI Model & Settings**:
  * Configure Google Gemini API parameters, active models (`gemini-2.5-flash`), temperature, and fallback policies.
* **System Health & Maintenance**:
  * One-click SQLite database backup and point-in-time restore utilities.
  * Analytics on user engagement, test completion rates, and platform usage.

---

## 🤖 AI Engine & Intelligence Pipeline

HireTech is designed for continuous reliability with a multi-tiered intelligence pipeline:

1. **Google Gemini Generative AI**:
   - Generates dynamic, context-aware interview questions based on the candidate's chosen domain and past answers.
   - Evaluates answers using structured rubrics: Technical Accuracy (35%), Completeness (25%), Clarity & Communication (20%), and Grammar (20%).
2. **Local Heuristic Fallback Engine**:
   - If the Gemini API key is not configured, or if network connectivity is interrupted, the platform automatically engages its internal SQLite Question Bank and offline heuristic evaluation engine.
   - Guarantees **zero downtime** during live testing and academic demonstrations.
3. **Resume Parsing & ATS Scoring**:
   - Extracts structured sections (Skills, Education, Experience) from PDF and DOCX files.
   - Compares skill vectors against standard industry requirements to provide an objective score out of 100.

---

## 🛠️ Technology Stack
* **Backend**: Python, Flask, Flask-Login (Session tracking), Flask-WTF (CSRF and form validation), Flask-SQLAlchemy (Database ORM), Werkzeug (Password hashing)
* **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5, Font Awesome (Icons), Chart.js (Interactive dashboards)
* **Database**: SQLite
* **Libraries**: ReportLab (Branded PDF generation), Pandas (CSV imports/exports)

| Layer | Technologies |
|---|---|
| **Backend Framework** | Python 3.10+, Flask 3.0+ |
| **Authentication & Security** | Flask-Login, Flask-WTF (CSRF), Werkzeug Security (PBKDF2 SHA-256) |
| **Database & ORM** | SQLite3, Flask-SQLAlchemy |
| **Artificial Intelligence** | Google Gemini API (`google-genai`), Custom NLP Fallbacks |
| **Document Processing** | ReportLab (PDF Generation), pdfplumber, python-docx |
| **Data Analytics** | Pandas, Chart.js |
| **Frontend UI/UX** | HTML5, CSS3, JavaScript, Bootstrap 5.3, Font Awesome 6 |
| **Email Subsystem** | Custom Multi-Provider Direct SMTP (Gmail TLS, Outlook, Mailtrap) |

---

## 📁 Project Directory Structure

```
HireTech/
Interview-Preparation-Assistant-using-AI/
├── app.py                           # Core application factory & DB seeder
├── config.py                        # Centralized application configuration
├── requirements.txt                 # Project dependencies
├── .env.example                     # Environment template (safe to commit)
├── .gitignore                       # Clean Git exclusion rules
├── DATABASE_STRUCTURE.md           # Relational schema reference documentation
├── finalpptprintout.pdf             # Project presentation artifact
│
├── app.py                  # Core application entry point & data seeding
├── config.py               # Security keys, directories, and file sizes configuration
├── requirements.txt        # Package dependencies list
├── database/                        # Database files & migrations
│   ├── database.db                  # Primary SQLite database (git-ignored)
│   └── migrate_to_6_tables.py       # Automated database migration utility
│
├── database/               # Database directory
│     └── database.db       # SQLite Database File
├── models/                          # Database ORM models
│   ├── __init__.py
│   └── database.py                  # Core SQLAlchemy schemas & relationships
│
├── models/
│     ├── __init__.py
│     └── database.py       # SQLAlchemy schemas
├── routes/                          # Modular Flask Blueprints
│   ├── __init__.py
│   ├── admin.py                     # Administrator routes & management
│   ├── api.py                       # REST API endpoints
│   ├── auth.py                      # Authentication & password recovery
│   ├── candidate.py                 # Candidate dashboard & practice modules
│   ├── interview.py                 # Active AI interview engine
│   └── recruiter.py                 # Recruiter candidate tracking & scheduling
│
├── routes/
│     ├── __init__.py
│     ├── auth.py           # Account Login, Register, & Reset routes
│     ├── candidate.py      # Candidate dashboard and profile updates
│     ├── recruiter.py      # Recruiter assessment panel
│     ├── admin.py          # Admin analytics, CRUD, and Backup control
│     └── interview.py      # AI active chat and evaluation routes
├── services/                        # Business logic & integrations
│   ├── __init__.py
│   ├── ai_service.py                # Gemini AI prompts & scoring routines
│   ├── email_service.py             # Robust direct SMTP delivery engine
│   └── interview_service.py         # Session management & question flow
│
├── templates/              # HTML Jinja2 Templates folder
│     ├── base.html
│     ├── auth/
│     ├── candidate/
│     ├── recruiter/
│     ├── admin/
│     └── interview/
├── static/                          # Static assets
│   ├── css/style.css                # Custom modern styling
│   ├── js/main.js                   # Interactive UI scripts
│   └── images/                      # System logos and media
│
├── static/
│     ├── css/
│     │    └── style.css    # Custom dark-blue theme styling
│     └── js/
│          └── main.js      # App transitions, modals, and loader overlays
├── templates/                       # Jinja2 HTML templates
│   ├── base.html                    # Base layout with navbar and footer
│   ├── landing.html                 # Public landing page
│   ├── admin/                       # Admin portal templates
│   ├── auth/                        # Login, registration & reset templates
│   ├── candidate/                   # Candidate dashboard, test, & result pages
│   ├── email/                       # HTML/text transactional email templates
│   ├── interview/                   # Live AI interview interface
│   └── recruiter/                   # Recruiter dashboard & candidate reviews
│
├── uploads/                # User uploaded directory
│     ├── profile_photos/
│     ├── resumes/
│     └── reports/
├── uploads/                         # User-uploaded files (git-ignored)
│   ├── profile_photos/
│   ├── reports/
│   └── resumes/
│
└── utils/
      ├── __init__.py
      ├── ai.py             # Gemini API connector & local engine fallback
      ├── pdf.py            # ReportLab PDF compilation
      └── validators.py     # Size limits and extension checks
├── utils/                           # Helper utilities
│   ├── ai.py                        # Model abstraction helpers
│   ├── pdf.py                       # ReportLab PDF report generation
│   ├── resume_parser.py             # Resume text & keyword extraction
│   └── validators.py                # Input validation routines
│
└── Documentation/                   # Comprehensive project documentation
    ├── Class Diagram.png
    ├── ER_Diagram.dia
    ├── software_engineering_documentation.md
    └── screenshot/                  # Step-by-step application screenshots
```

---

## ⚙️ Setup & Installation Instructions
## ⚙️ Getting Started & Installation

### 1. Prerequisite
* Python 3.10+ installed on your system.
### 1. Clone the Repository
```bash
git clone https://github.com/ameesuthar0-sharpcorner/Interview-Preparation-Assistent-using-Artificial-Intelligence.git
cd Interview-Preparation-Assistent-using-Artificial-Intelligence
```

### 2. Configure Virtual Environment
Open your terminal (PowerShell or Bash) inside the project folder:
### 2. Set Up a Virtual Environment
```bash
# Create virtual environment
py -m venv venv

# Activate on Windows (PowerShell)
# On Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# Activate on macOS/Linux
# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
### 3. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configuration (Google Gemini API Key)
Create a `.env` file in the root directory and add your Google Gemini API key:
### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
# On Windows
copy .env.example .env

# On macOS/Linux
cp .env.example .env
```
Open `.env` and fill in your keys:
```env
SECRET_KEY=hiretech-secret-key-1309852039485
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
# Flask Security
SECRET_KEY=your-secure-secret-key-32-characters

# Google Gemini API Key (https://aistudio.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash

# Direct SMTP Email Service (Optional for Password Resets)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_16_char_gmail_app_password
MAIL_DEFAULT_SENDER="HireTech <your_email@gmail.com>"
```
*Note: If no `.env` file or `GEMINI_API_KEY` is provided, the application will run smoothly in local fallback mode using Question Bank questions and custom heuristic score metrics.*
> *Note: If no Gemini API key is provided, the application runs automatically using the local Question Bank fallback mode.*

### 5. Launch the Application
```bash
python app.py
```
Open your browser and navigate to:  
👉 **`http://127.0.0.1:5000`**

---

## 🔑 Seeding & Default Credentials
Upon launching, the application automatically creates the database structure and seeds initial categories (Python, SQL, HR, Java) and default Question Bank entries. 
## 🔑 Demo Credentials

It also registers a default **Administrator** account:
* **Email**: `admin@hiretech.com`
* **Password**: `admin1234`
Upon initial launch, the system automatically initializes the database and creates default evaluation accounts:

### How to test other roles:
1. Run the application.
2. Go to the Sign Up page and register as a **Candidate** or a **Recruiter**.
3. Create respective profile folders to test all dashboard views.
| Portal Role | Email Address | Password | Description |
|---|---|---|---|
| **Administrator** | `admin@hiretech.com` | `admin1234` | Full access to platform analytics, user accounts & AI settings |
| **Candidate** | `candidate@test.com` | `password123` | Pre-configured candidate profile with test skills |
| **Recruiter** | `recruiter@test.com` | `password123` | Access to recruiter dashboard and candidate listings |

---

## 🏃 Running the Application
Start the Flask development server:
## 🧪 Testing & Quality Assurance

The project includes automated diagnostic and regression test suites:

```bash
python app.py
# Test Gemini AI API connection & fallback
python test_gemini_connection.py

# Test direct SMTP email delivery & token generation
python test_smtp_connection.py
python test_password_reset.py

# Verify database cascade rules & schema integrity
python scratch/verify_all.py
```
Open your browser and navigate to: `http://127.0.0.1:5000`

---

## 📸 Screenshots & Visuals

A comprehensive library of screenshots is available in the [`Documentation/screenshot/`](Documentation/screenshot/) directory:

| Candidate Dashboard | AI Live Interview |
|:---:|:---:|
| ![Candidate Dashboard](Documentation/screenshot/candidate/03_candidate_dashboard.png) | ![Live Interview](Documentation/screenshot/candidate/18_camera_posture_interview.png) |

| Recruiter Candidate Review | Admin Management Console |
|:---:|:---:|
| ![Recruiter Review](Documentation/screenshot/recruiter/14_interview_evaluation_detail.png) | ![Admin Console](Documentation/screenshot/admin/02_admin_dashboard.png) |

---

## 📄 License & Academic Attribution

This project was developed as a Minor Project for the Master of Computer Applications (MCA) Program.

* **Author**: Amee Suthar
* **Repository**: [Interview-Preparation-Assistent-using-Artificial-Intelligence](https://github.com/ameesuthar0-sharpcorner/Interview-Preparation-Assistent-using-Artificial-Intelligence)
* **License**: MIT License
