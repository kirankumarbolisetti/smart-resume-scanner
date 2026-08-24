# Smart Resume Screener 🚀

An AI-powered recruitment intelligence platform that parses resumes (PDF & Text), extracts structured candidate data (skills, experience timeline, education), and matches candidates against Job Descriptions using semantic LLM evaluation with a **1–10 fit scoring model**, recruiter justification, strengths & gaps breakdown, and tailored probing interview questions.

---

## 🌟 Key Features

1. **Multi-Format Resume Ingestion & Parsing**:
   - Ingests multiple PDF, TXT, and Markdown resumes simultaneously.
   - Extracts structured candidate entities: Full Name, Email, Phone, Social Profiles (LinkedIn/GitHub), Summary, Technical Skills (Languages, Frameworks, Cloud, Databases), Work Experience History, and Education.

2. **Semantic LLM Job Matching & Scoring**:
   - Evaluates candidates against customizable Job Descriptions on a **1.0 to 10.0 Fit Score** scale and Match Percentage.
   - Granular breakdown:
     - **Skill Alignment Score** (Matched skills vs Missing skills)
     - **Experience Relevance Score** (Seniority & project scale)
     - **Education & Domain Score**
   - **Key Candidate Strengths** (quantified achievements & core alignment)
   - **Identified Gaps & Cautionary Notes** (missing tools or experience deficit)
   - **AI Recruiter Justification** (clear, objective multi-factor evaluation summary)
   - **Tailored Probing Interview Questions** (custom questions to test weak spots during interviews)

3. **Modern Recruiter Dashboard**:
   - Dark obsidian & glassmorphic interface built with React and Vite.
   - Drag-and-drop file upload with live parsing indicators.
   - Interactive Candidate Leaderboard with sorting, live search, and filter pills (*Strong Fit*, *Shortlisted*, *Under Review*, *Rejected*).
   - One-click Shortlist / Review / Reject candidate status toggles.
   - Candidate Deep-Dive Modal with side-by-side skill comparison and score meters.
   - Downloadable **CSV & JSON Screening Reports**.

4. **Multi-Provider LLM Engine**:
   - Native support for **Google Gemini 2.5 Flash** and **OpenAI GPT-4o**.
   - Built-in **Smart Semantic Scoring Engine** so the entire platform works out-of-the-box offline or without mandatory API keys.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph UI ["Modern React Dashboard (Vite)"]
        Navbar["Navbar & LLM Status Indicator"]
        Stats["Analytics Bar (Shortlist Rate, Avg Score)"]
        JD["Job Description Selector & Presets"]
        Dropzone["Drag & Drop Resume Uploader"]
        Board["Candidate Fit Leaderboard"]
        Modal["Candidate Deep-Dive & Justification Modal"]
    end

    subgraph API ["Backend API (FastAPI)"]
        Router["REST API Endpoints"]
        PDFParser["PDF & Text Stream Extractor (pypdf)"]
        Extractor["Structured Entity Extractor (Heuristics + LLM)"]
        LLM["LLM Evaluation Service"]
        PromptEngine["Structured Prompt Templates"]
    end

    subgraph Storage ["Persistent Database"]
        DB[("SQLite Database (resumes.db)")]
    end

    Dropzone -->|Upload PDF/TXT| Router
    JD -->|Select/Create Job| Router
    Router --> PDFParser
    PDFParser --> Extractor
    Extractor --> LLM
    LLM --> PromptEngine
    PromptEngine -->|Gemini / OpenAI / Smart Engine| LLM
    LLM --> DB
    Router --> DB
    DB --> Router
    Router --> Board
    Router --> Modal
```

---

## 🧠 LLM Prompts & Strategy

### 1. Resume Structured Extraction Prompt
```text
You are an expert HR Data Extraction Specialist and Technical Recruiter.
Your task is to parse the candidate's resume and extract structured information in strictly valid JSON format.

JSON Schema:
{
  "name": "Full Name",
  "email": "email@example.com",
  "phone": "+1 234 567 8900",
  "linkedin": "https://linkedin.com/in/...",
  "github": "https://github.com/...",
  "summary": "Concise 2-3 sentence career summary",
  "skills": ["Python", "FastAPI", "React", ...],
  "skills_by_category": {
    "languages": ["Python", "TypeScript"],
    "frameworks": ["FastAPI", "React"],
    "cloud_devops": ["AWS", "Docker"],
    "databases_tools": ["PostgreSQL", "Git"]
  },
  "experience": [
    {
      "title": "Senior Software Engineer",
      "company": "Tech Corp",
      "dates": "Jan 2021 - Present",
      "description": ["Architected microservices...", "Led a team of 5..."]
    }
  ],
  "education": [
    {
      "degree": "B.S. in Computer Science",
      "institution": "Stanford University",
      "year": "2020"
    }
  ]
}
```

### 2. Semantic Candidate Fit & Scoring Prompt
```text
You are an elite Technical Hiring Manager and Talent Assessor.
Analyze both documents with deep semantic understanding, evaluating:
1. Technical Skill Alignment (Hard skills, tools, frameworks required vs demonstrated).
2. Experience Relevance & Depth (Years of experience, seniority level, scale of projects).
3. Education & Domain Background.

Score the candidate on a scale from 1.0 to 10.0:
- 8.5 - 10.0: Strong Fit
- 6.5 - 8.4: Moderate/Good Fit
- 4.0 - 6.4: Potential / Fair Fit
- 1.0 - 3.9: Weak Fit

Output Format (Strict JSON):
{
  "fit_score": 8.8,
  "match_percentage": 88.0,
  "verdict": "Strong Fit",
  "breakdown": {
    "skill_alignment_score": 9.0,
    "experience_relevance_score": 8.5,
    "education_domain_score": 9.0,
    "matched_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
    "missing_skills": ["Kubernetes"],
    "additional_skills": ["GraphQL", "Redis"]
  },
  "justification": "Detailed recruiter reasoning...",
  "strengths": ["...", "..."],
  "gaps": ["...", "..."],
  "interview_questions": [
    "Question testing missing skills...",
    "Question probing system architecture depth..."
  ]
}
```

---

## 📁 Repository Structure

```
smart-resume-screener/
├── backend/
│   ├── main.py                  # FastAPI entrypoint & CORS configuration
│   ├── config.py                # Environment & directory configuration
│   ├── database.py              # SQLite models (Resumes, Jobs, Evaluations)
│   ├── requirements.txt         # Python dependencies
│   ├── parsers/
│   │   ├── pdf_parser.py        # PDF & multi-encoding text extractor
│   │   └── data_extractor.py    # Structured candidate entity extraction
│   ├── llm/
│   │   ├── prompts.py           # LLM prompt templates
│   │   └── llm_service.py       # Multi-provider LLM & Smart Semantic Engine
│   ├── routes/
│   │   ├── resumes.py           # Resume upload, retrieval, deletion
│   │   ├── jobs.py              # Job description CRUD
│   │   ├── evaluation.py        # Screening evaluation, scoring, candidate status
│   │   ├── export.py            # CSV & JSON report export
│   │   └── seed.py              # Realistic sample candidates & jobs seeder
│   └── tests/
│       └── test_api.py          # Pytest test suite
├── frontend/
│   ├── index.html               # Web application shell & typography
│   ├── package.json             # React dependencies & scripts
│   ├── vite.config.js           # Vite build config
│   └── src/
│       ├── App.jsx              # Main Dashboard component
│       ├── index.css            # Dark obsidian glassmorphic design system
│       ├── components/
│       │   ├── Navbar.jsx       # Header with LLM provider badge & seed trigger
│       │   ├── AnalyticsBar.jsx # Metrics (Shortlisted, Avg Score, Strong Fits)
│       │   ├── JobSelector.jsx  # Job preset selector & custom job creator
│       │   ├── ResumeUploader.jsx # Drag & drop resume ingestion
│       │   ├── CandidateLeaderboard.jsx # Ranked table with filters & actions
│       │   ├── CandidateModal.jsx # Candidate drilldown & interview questions
│       │   └── SettingsModal.jsx  # LLM API Key configuration modal
│       └── services/
│           └── api.js           # Fetch API service layer
├── samples/
│   ├── resumes/                 # Sample candidate resumes (Full-Stack, AI, DevOps, etc.)
│   ├── jobs/                    # Sample job requirements
│   └── generate_samples.py      # Sample generator script
├── verify_e2e.py                # End-to-end automated verification script
└── README.md                    # Documentation
```

---

## ⚡ Quickstart & Setup Guide

### 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+** & **npm**

### 2. Backend Setup
```bash
# Navigate to project directory
cd smart-resume-screener

# Install Python backend dependencies
pip install -r backend/requirements.txt

# Start FastAPI backend server
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
The backend will start at `http://127.0.0.1:8000`. Swagger API docs are available at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup
```bash
# In a new terminal, navigate to frontend directory
cd smart-resume-screener/frontend

# Install frontend dependencies
npm install

# Start Vite dev server
npm run dev
```
The frontend dashboard will be live at `http://localhost:5173`.

---

## 🧪 Running Automated Tests

Run the test suite with pytest:
```bash
python -m pytest backend/tests/test_api.py -v
```

Run the end-to-end integration script:
```bash
python verify_e2e.py
```

---

## 🎬 2–3 Minute Demo Video Script & Walkthrough

| Timestamp | Screen / Flow | Recruiter Action & Narration |
|---|---|---|
| **0:00 - 0:30** | **Overview & Seeding** | Open Dashboard. Point out the dark obsidian aesthetic, analytics summary, and click **"Seed Demo Data"** to instantly populate 6 realistic candidate resumes across Full-Stack, AI/ML, DevOps, Frontend, and Junior profiles. |
| **0:30 - 1:00** | **Resume Ingestion & Job Selection** | Demonstrate the drag-and-drop resume uploader. Show how the parser extracts structured contact info, technical skills, and experience. Switch between Job Requirement presets (*Senior Full-Stack*, *Lead AI/ML*, *Cloud DevOps*). |
| **1:00 - 1:45** | **AI Screening & Scoring** | Click **"Screen All Candidates Against Job"**. Watch the AI compute real-time 1–10 fit scores, categorize matched vs missing skills, and rank candidates on the Leaderboard. |
| **1:45 - 2:30** | **Candidate Deep-Dive & Questions** | Click **"Deep Dive"** on the top candidate. Walk through the score breakdown bars, objective recruiter justification, key strengths, and identified gaps. Click the **"Tailored Interview Questions"** tab to view custom questions generated to probe the candidate's skill gaps. |
| **2:30 - 3:00** | **Decisioning & Export** | Click **"Shortlist"** to celebrate and confirm candidate qualification. Filter the leaderboard by status and click **"Export CSV"** to generate a recruitment screening report. |

---

## 📄 License
MIT License. Built with ❤️ for intelligent talent acquisition.
