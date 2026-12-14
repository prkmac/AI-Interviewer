# AI Interviewer

**AI Interviewer** is an AI-powered interview preparation platform built with **Python** and **Streamlit**. It helps students and job seekers practice realistic, resume-tailored interviews in about 5 minutes and receive an actionable scorecard with question-by-question feedback, missing skills, and one practical portfolio project recommendation.

---

## Key Features

- **SaaS Landing Page (`landing.py`):**
  - 10-section responsive interface with sticky navigation, mobile menu, hero product preview, problem/solution breakdown, 4-step workflow walkthrough, feature grid, illustrative scorecard preview, value propositions, CTA banner, and footer.
- **Authentication & One-Click Demo (`auth.py`, `auth_ui.py`):**
  - Local SQLite (`auth.db`) user registration and login with `PBKDF2-HMAC-SHA256` password hashing (200,000 iterations + per-user random salt), constant-time verification (`hmac.compare_digest`), and persistent session tokens.
  - **Try Demo** one-click access on both the landing page and login/sign-up pages so HR reviewers or evaluators can test the full workflow without creating an account.
- **Synchronized Dark / Light Mode (`dark_theme.css`):**
  - Theme toggle across the landing page, login/sign-up pages, and interview dashboard that preserves user session state and active interview progress.
- **Interactive Interview Studio with MAC (`dashboard_ui.py`, `app.py`):**
  - Conversational onboarding led by **MAC** (with portrait avatar `assets/mac_avatar.jpg`, animated `"MAC is typing..."` indicator, 6-stage progress strip, and a clean top navigation bar with **Start Over**, **Home**, and **Sign Out**).
- **Resume-Tailored Questions (`utils.py`, `ai_helpers.py`):**
  - Parses uploaded PDF resumes in memory via `pypdf` (up to 5 MB upload, first 6,000 characters extracted) and generates **3 tailored interview questions** via Groq (`openai/gpt-oss-120b` with strict JSON schema): 1 role-specific question and 2 questions grounded in the candidate's resume.
- **Dual Interview Modes (`avatar.py`, `app.py`):**
  - **Video Interview Mode:** Creates a custom Beyond Presence AI video interviewer (`https://api.bey.dev`), embeds the live session (`https://bey.chat/{agent_id}`), monitors monthly free avatar minutes, and retrieves the spoken transcript.
  - **Text Interview Mode:** Presents the same 3 tailored questions with text boxes when preferred or when free avatar minutes are below 2.
- **Personalized Scorecard (`ai_helpers.py`, `app.py`):**
  - Overall interview score (`0–100`, computed as `round(total / 30 * 100)` from the 3 per-question `0–10` scores)
  - Resume fit percentage (`0–100%`)
  - Per-question summary of what was said and missing points
  - `3–5` missing skills expected for the target role
  - One practical `2–4` week portfolio project recommendation

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend & App Runtime** | Python 3.10+ (tested on 3.13.3), Streamlit (`>=1.40.0`) |
| **LLM (Questions & Scoring)** | Groq API (`groq>=0.30.0`, model `openai/gpt-oss-120b`) |
| **Video Avatar & Transcripts** | Beyond Presence REST API (`requests>=2.31.0`) |
| **PDF Resume Extraction** | `pypdf>=5.0.0` |
| **Authentication & Sessions** | Python `sqlite3`, `hashlib`, `hmac`, `secrets` |
| **Configuration** | `python-dotenv>=1.0.0`, `.streamlit/config.toml` |

---

## Project Structure

```text
ai-interviewer/
├── app.py                   # Entry-point router (landing/login/signup/demo/logout/interview) & interview screens
├── ai_helpers.py            # Groq JSON-schema calls for question generation & interview scoring
├── roles.py                 # Central role definitions, shorthand aliases, and core subjects
├── avatar.py                # Beyond Presence API integration (usage check, agent creation, transcript fetch)
├── utils.py                 # Env/secrets loader (.env + st.secrets), PDF resume reader, text sanitization, friendly errors
├── auth.py                  # SQLite user accounts, PBKDF2 password hashing, session tokens, demo user
├── auth_ui.py               # Login and Sign Up UI components
├── auth_styles.css          # Light-mode styling for authentication pages
├── landing.py               # 10-section SaaS landing page builder
├── landing_styles.css       # Light-mode styling & responsive breakpoints for landing page
├── dashboard_ui.py          # Top navigation bar, MAC profile header, step strip, typing effect chat renderer
├── dashboard_styles.css     # Light-mode styling for the interview dashboard
├── dark_theme.css           # Unified dark-mode CSS overrides across landing, auth, and dashboard
├── ui_icons.py              # DOMPurify-safe base64 SVG brand emblem and UI icons
├── assets/
│   └── mac_avatar.jpg       # Portrait avatar for MAC (AI Interviewer)
├── .streamlit/
│   └── config.toml          # Light base theme, Inter/Plus Jakarta Sans fonts, 5 MB max upload size
├── requirements.txt         # Python package dependencies
├── .env.example             # Template for required API keys
├── .gitignore               # Excludes .env, secrets.toml, auth.db, __pycache__/, .venv/
└── PRD.md                   # Original Product Requirements Document
```

---

## User Journey

1. **Landing Page (`/`):** Explore features, workflow, and sample scorecard, then click **Log In**, **Start Your Interview →**, **Go to Dashboard →**, or **Try Demo**.
2. **Sign In / Create Account (`?view=login`, `?view=signup`) or 1-Click Demo (`?view=demo`):** Authenticate with email + password or launch instantly in Demo mode.
3. **Profile & Role (`step = "name"`, `"role"`):** MAC greets the candidate and collects their name (max 40 chars) and target role (max 60 chars).
4. **Resume Upload (`step = "resume"`):** Upload a text-based PDF (up to 5 MB). The app extracts text and generates 3 tailored questions.
5. **Mode Selection (`step = "choose"`):** Choose **Start video interview** (disabled if `< 2` free avatar minutes remain) or **Use text mode**.
6. **Interview (`step = "video"` or `"text"`):** Complete the live video session or type answers to the 3 questions.
7. **Scoring & Scorecard (`step = "scoring"` → `"scorecard"`):** Review overall score, resume fit, per-question breakdown, missing skills, and recommended project.

---

## Getting Started

### 1. Prerequisites
- Python **3.10 or newer**
- A free **Groq API key** from [console.groq.com](https://console.groq.com)
- A free **Beyond Presence API key** from [bey.studio](https://bey.studio) *(required for Video Interview mode; Text mode still uses Groq)*

### 2. Install Dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Copy `.env.example` to `.env` in the project root and add your real keys:
```env
GROQ_API_KEY=your_groq_api_key_here
BEY_API_KEY=your_beyond_presence_api_key_here
```

### 4. Run the Application
```bash
streamlit run app.py
```
- Landing Page: `http://localhost:8501/`
- Login / Sign Up: `http://localhost:8501/?view=login` / `http://localhost:8501/?view=signup`
- One-Click Demo: `http://localhost:8501/?view=demo`

---

## Security & Privacy Notes

- **Secrets Protection:** `.env`, `.streamlit/secrets.toml`, and `auth.db` are listed in `.gitignore` so API keys and local user credentials are never committed.
- **No Resume Storage:** Uploaded PDFs are read in memory and are not written to disk or stored in a database.
- **Password & Session Security:** Passwords are salted and hashed with `PBKDF2-HMAC-SHA256` (200,000 iterations), and active sessions expire automatically after 7 days.
- **Prompt-Injection Guardrails:** System prompts in `ai_helpers.py` and `avatar.py` explicitly treat resume text and candidate responses as untrusted data.

---

## Troubleshooting

- **`A required API key is missing...`:** Ensure `.env` exists in the project root with `GROQ_API_KEY=...` and `BEY_API_KEY=...` (no extra quotes or spaces), save the file, and restart Streamlit (`Ctrl+C`, then `streamlit run app.py`).
- **Scanned PDF Error:** The PDF must contain selectable text (at least 100 characters), not an image-only scan.
- **Video Interview Disabled / Unavailable:** If monthly Beyond Presence avatar minutes fall below 2 (or `BEY_API_KEY` is unavailable), switch to **Use text mode** to complete the same 3 tailored questions and receive your full scorecard.
