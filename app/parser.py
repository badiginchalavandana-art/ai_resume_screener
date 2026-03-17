"""
parser.py — Resume Parser Module
Handles PDF and DOCX extraction + entity parsing (skills, education, experience)
"""

import re
import os

# PDF parsing
try:
    from pdfminer.high_level import extract_text as pdf_extract
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

# DOCX parsing
try:
    from docx import Document
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False


# ── Skill taxonomy ─────────────────────────────────────────────────────────────
SKILLS_DB = [
    # Programming
    "python", "java", "javascript", "typescript", "c++", "c#", "r", "scala",
    "go", "rust", "sql", "bash", "kotlin", "swift",
    # ML / Data Science
    "machine learning", "deep learning", "nlp", "natural language processing",
    "computer vision", "reinforcement learning", "data science", "statistics",
    "feature engineering", "model deployment", "mlops",
    # Libraries / Frameworks
    "scikit-learn", "sklearn", "tensorflow", "keras", "pytorch", "xgboost",
    "lightgbm", "pandas", "numpy", "matplotlib", "seaborn", "plotly",
    "spacy", "nltk", "transformers", "huggingface", "openai", "langchain",
    "flask", "fastapi", "django", "streamlit", "gradio",
    # Cloud & Tools
    "aws", "gcp", "azure", "docker", "kubernetes", "git", "github",
    "airflow", "spark", "hadoop", "kafka", "redis", "postgresql", "mongodb",
    # Concepts
    "data analysis", "data visualization", "etl", "api", "rest api",
    "agile", "scrum", "ci/cd", "unit testing", "object oriented",
]

EDUCATION_KEYWORDS = [
    "bachelor", "master", "phd", "b.tech", "m.tech", "b.e", "m.e",
    "b.sc", "m.sc", "mba", "degree", "university", "college", "institute",
    "computer science", "information technology", "engineering", "gpa", "cgpa",
]

EXPERIENCE_PATTERNS = [
    r"\b(\d+)\+?\s*years?\s*(?:of\s+)?experience\b",
    r"\b(\d+)\+?\s*months?\s*(?:of\s+)?experience\b",
    r"(intern|internship|junior|senior|lead|engineer|developer|analyst|scientist)",
]


def extract_text_from_file(file_path: str) -> str:
    """Extract raw text from PDF or DOCX file."""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        if not PDF_SUPPORT:
            raise ImportError("pdfminer.six is not installed. Run: pip install pdfminer.six")
        text = pdf_extract(file_path)
        return text or ""

    elif ext == ".docx":
        if not DOCX_SUPPORT:
            raise ImportError("python-docx is not installed. Run: pip install python-docx")
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    else:
        raise ValueError(f"Unsupported file type: {ext}. Supported: .pdf, .docx, .txt")


def extract_email(text: str) -> str:
    """Extract first email address found in text."""
    match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    return match.group(0) if match else "Not found"


def extract_phone(text: str) -> str:
    """Extract first phone number found in text."""
    match = re.search(r"(\+?\d[\d\s\-().]{7,15}\d)", text)
    return match.group(0).strip() if match else "Not found"


def extract_skills(text: str) -> list:
    """Extract skills from resume text using keyword matching."""
    text_lower = text.lower()
    found = []
    for skill in SKILLS_DB:
        # Use word boundary for single-word skills
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))


def extract_education(text: str) -> list:
    """Extract education-related lines from resume text."""
    lines = text.split("\n")
    edu_lines = []
    for line in lines:
        line_lower = line.lower()
        if any(kw in line_lower for kw in EDUCATION_KEYWORDS):
            cleaned = line.strip()
            if len(cleaned) > 5:
                edu_lines.append(cleaned)
    return edu_lines[:5]  # Return top 5 matches


def extract_experience(text: str) -> list:
    """Extract experience mentions from resume text."""
    found = []
    for pattern in EXPERIENCE_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        found.extend(matches)
    return list(set(str(m) for m in found if m))


def parse_resume(file_path: str) -> dict:
    """
    Full resume parse pipeline.
    Returns a structured dict with all extracted fields.
    """
    text = extract_text_from_file(file_path)
    name = os.path.splitext(os.path.basename(file_path))[0]

    return {
        "name": name,
        "file": file_path,
        "raw_text": text,
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "word_count": len(text.split()),
    }
