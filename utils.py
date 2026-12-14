import os
from pathlib import Path
import re
from dotenv import load_dotenv
from pypdf import PdfReader
import streamlit as st

ENV_PATH = Path(__file__).with_name(".env")
MAX_RESUME_PAGES = 6

RESUME_SECTION_PATTERN = re.compile(
    r"\b("
    r"education|experience|work history|employment|skills|technical skills|"
    r"projects|internship|internships|certifications|certificates|"
    r"achievements|summary|objective|profile|qualifications|"
    r"bachelor|master|b\.?tech|m\.?tech|b\.?sc|m\.?sc|bca|mca|"
    r"university|college|cgpa|gpa|languages|tools|frameworks"
    r")\b",
    re.IGNORECASE,
)
CONTACT_PATTERNS = (
    re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+"),
    re.compile(r"\+?\d[\d\s\-()]{7,}\d"),
    re.compile(r"(linkedin\.com|github\.com)", re.IGNORECASE),
)

# Load environment variables from the project's .env once when the app starts.
load_dotenv(dotenv_path=ENV_PATH)

# Exact friendly error and notice messages from section 11 of the PRD.
ERRORS = {
    "E1": "Please type your name so I know what to call you.",
    "E2": "Please type the role you are applying for.",
    "E3": "That file is not a PDF. Please upload your resume as a .pdf file.",
    "E4": "I couldn't find any text in this PDF. It may be a scanned picture. Please upload a PDF where you can select and copy the text.",
    "E5": "I couldn't open this PDF. It may be damaged or password-protected. Please try another file.",
    "E6": "A required API key is missing. Open your .env file, add {KEY_NAME}, and restart the app.",
    "E7": "The AI could not write your questions right now. Please wait a moment and click Try again.",
    "E8": "The AI could not score your interview right now. Your answers are kept for this session. Please wait a moment and click Try again.",
    "E9": "The free avatar minutes for this month are used up. You can still practise in Text mode.",
    "E10": "The video interviewer could not start right now. You can try again, or use Text mode.",
    "E11": "The Beyond Presence key was not accepted. Check BEY_API_KEY in your .env file.",
    "E12": "I couldn't get the interview transcript. Please wait a few seconds and click Try again, or use Text mode.",
    "E13": "I didn't hear any answers in the interview. You can try the video interview again or use Text mode.",
    "E14": "Please answer at least one question before submitting.",
    "E15": "This PDF has too many pages to be a resume. Please upload a resume of up to 6 pages.",
    "E16": "This file does not look like a resume. Please upload a valid resume containing your skills, education, projects, or experience.",
    "UNEXPECTED": "Something went wrong. Please click Start over and try again.",
}


# Find a secret API key from .env first, or from Streamlit secrets when deployed.
def get_key(name):
    value = (os.getenv(name) or "").strip()
    if not value:
        load_dotenv(dotenv_path=ENV_PATH, override=True)
        value = (os.getenv(name) or "").strip()
    if not value:
        try:
            value = str(st.secrets[name]).strip()
        except Exception:
            value = ""

    if not value:
        raise Exception(ERRORS["E6"].format(KEY_NAME=name))
    return value


# Check whether extracted PDF text looks like a candidate resume rather than an unrelated document.
def validate_resume_text(text):
    section_hits = {m.group(1).lower() for m in RESUME_SECTION_PATTERN.finditer(text)}
    contact_hits = sum(1 for pat in CONTACT_PATTERNS if pat.search(text))
    if len(section_hits) >= 2:
        return
    if len(section_hits) >= 1 and contact_hits >= 1:
        return
    raise Exception(ERRORS["E16"])


# Read all text from an uploaded PDF resume in memory and return up to 6,000 characters.
def read_resume(uploaded_file):
    filename = getattr(uploaded_file, "name", "") or ""
    if not filename.lower().endswith(".pdf"):
        raise Exception(ERRORS["E3"])

    try:
        # Reset file pointer so re-reading the same upload always starts from byte 0.
        if hasattr(uploaded_file, "seek"):
            uploaded_file.seek(0)
        reader = PdfReader(uploaded_file)
        if reader.is_encrypted:
            raise Exception(ERRORS["E5"])
        page_count = len(reader.pages)
        pages = [page.extract_text() or "" for page in reader.pages[:MAX_RESUME_PAGES]]
    except Exception:
        raise Exception(ERRORS["E5"])

    if page_count > MAX_RESUME_PAGES:
        raise Exception(ERRORS["E15"])

    text = "\n\n".join(pages).strip()
    if len(text) < 100:
        raise Exception(ERRORS["E4"])

    validate_resume_text(text)

    # Keep only the first 6,000 characters so AI calls stay fast.
    return text[:6000]


# Remove line breaks and extra spaces, then cut the text to a safe maximum length.
def clean_one_line(text, max_length):
    cleaned = " ".join(str(text or "").split())
    return cleaned[:max_length].strip()


# Check whether an exception message is the friendly missing-key error (E6).
def is_missing_key_error(err):
    return str(err).startswith("A required API key is missing.")
