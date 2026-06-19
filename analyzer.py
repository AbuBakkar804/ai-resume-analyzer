"""
Core analysis: language detection, info extraction, multilingual section
detection, skill matching, and job-description similarity scoring.
"""

import re
from functools import lru_cache

import spacy
from langdetect import detect, DetectorFactory
from sentence_transformers import SentenceTransformer, util

from skills_db import ALL_SKILLS, SECTION_HEADERS, SKILLS_DB

DetectorFactory.seed = 0  # deterministic language detection


# ---------- Lazy, cached model loading (Streamlit won't reload them) --------
@lru_cache(maxsize=1)
def get_nlp():
    """Multilingual spaCy model for NER in any language."""
    try:
        return spacy.load("xx_ent_wiki_sm")
    except OSError:
        return spacy.load("en_core_web_sm")


@lru_cache(maxsize=1)
def get_embedder():
    """Multilingual sentence embeddings - works across 50+ languages."""
    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


# ------------------------------- Language -----------------------------------
def detect_language(text: str) -> str:
    try:
        return detect(text)
    except Exception:
        return "unknown"


# --------------------------- Contact extraction -----------------------------
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?\d[\d\s().-]{7,}\d)")
LINKEDIN_RE = re.compile(r"(linkedin\.com/in/[A-Za-z0-9_-]+)", re.I)
GITHUB_RE = re.compile(r"(github\.com/[A-Za-z0-9_-]+)", re.I)


def extract_contact(text: str) -> dict:
    email = EMAIL_RE.search(text)
    phone = PHONE_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    return {
        "email": email.group(0) if email else None,
        "phone": phone.group(0).strip() if phone else None,
        "linkedin": linkedin.group(1) if linkedin else None,
        "github": github.group(1) if github else None,
    }


def _clean_name(raw: str) -> str:
    """Keep only the first line and at most the first 3 words of a name."""
    # A name should never span multiple lines - cut at the first newline
    first_line = raw.splitlines()[0].strip()
    # Drop anything after a separator that signals contact/location info
    for sep in ("|", ",", "\u2022", "  "):
        if sep in first_line:
            first_line = first_line.split(sep)[0].strip()
    # Cap at 3 words (first, middle, last) to avoid trailing city/title
    words = first_line.split()
    return " ".join(words[:3]).strip()


def extract_name(text: str):
    """
    Find the candidate's name. Resumes almost always put the name on the
    first non-empty line, so we prefer that and use NER only as a backup.
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    # 1) Try the first line if it looks like a name (1-4 words, letters only,
    #    no digits, no @, not a known section header).
    if lines:
        first = lines[0]
        words = first.split()
        looks_like_name = (
            1 <= len(words) <= 4
            and "@" not in first
            and not any(ch.isdigit() for ch in first)
            and len(first) < 40
        )
        if looks_like_name:
            return _clean_name(first)

    # 2) Fall back to multilingual NER on the top of the document.
    nlp = get_nlp()
    doc = nlp(text[:400])
    for ent in doc.ents:
        if ent.label_ in ("PER", "PERSON"):
            return _clean_name(ent.text)

    # 3) Last resort: first short, non-email line.
    for line in lines:
        if len(line.split()) <= 5 and "@" not in line:
            return _clean_name(line)
    return None


# ------------------------------ Skill matching ------------------------------
def extract_skills(text: str) -> dict:
    text_lower = text.lower()
    found = set()
    for skill in ALL_SKILLS:
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(skill) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, text_lower):
            found.add(skill)

    categorized = {}
    for category, skills in SKILLS_DB.items():
        matched = [s for s in skills if s in found]
        if matched:
            categorized[category] = matched
    return {"all": sorted(found), "by_category": categorized}


# --------------------------- Section detection ------------------------------
def detect_sections(text: str) -> dict:
    text_lower = text.lower()
    return {
        section: any(h in text_lower for h in headers)
        for section, headers in SECTION_HEADERS.items()
    }


# -------------------------- Years of experience -----------------------------
def estimate_experience_years(text: str) -> int:
    years = sorted({int(y) for y in re.findall(r"(?:19|20)\d{2}", text)})
    if len(years) >= 2:
        return min(max(years) - min(years), 40)
    return 0


# ----------------------- Job-description similarity -------------------------
def jd_match(resume_text: str, jd_text: str) -> dict:
    embedder = get_embedder()
    emb = embedder.encode([resume_text, jd_text], convert_to_tensor=True)
    similarity = float(util.cos_sim(emb[0], emb[1]).item())
    similarity_pct = round(max(0.0, min(similarity, 1.0)) * 100, 1)

    resume_skills = set(extract_skills(resume_text)["all"])
    jd_skills = set(extract_skills(jd_text)["all"])

    return {
        "semantic_score": similarity_pct,
        "matched_skills": sorted(resume_skills & jd_skills),
        "missing_skills": sorted(jd_skills - resume_skills),
        "jd_skill_count": len(jd_skills),
    }


# ----------------------------- Overall scoring ------------------------------
def score_resume(text, sections, skills, contact) -> dict:
    breakdown = {}

    contact_filled = sum(1 for v in contact.values() if v)
    breakdown["contact"] = round((contact_filled / len(contact)) * 20, 1)

    sections_present = sum(1 for v in sections.values() if v)
    breakdown["sections"] = round((sections_present / len(sections)) * 30, 1)

    breakdown["skills"] = round(min(len(skills["all"]) / 15, 1.0) * 30, 1)

    word_count = len(text.split())
    if word_count < 150:
        length_score = 0.4
    elif word_count > 1200:
        length_score = 0.7
    else:
        length_score = 1.0
    breakdown["length"] = round(length_score * 20, 1)

    return {
        "total": round(sum(breakdown.values()), 1),
        "breakdown": breakdown,
        "word_count": word_count,
    }


# ------------------------------- Suggestions --------------------------------
def generate_suggestions(sections, skills, contact, jd_result=None) -> list:
    tips = []
    if not contact["email"]:
        tips.append("Add a professional email address.")
    if not contact["phone"]:
        tips.append("Add a contact phone number.")
    if not contact["linkedin"]:
        tips.append("Add your LinkedIn profile URL.")
    for section, present in sections.items():
        if not present:
            tips.append(f"Add a clear '{section.title()}' section.")
    if len(skills["all"]) < 8:
        tips.append("List more relevant technical skills.")
    if jd_result and jd_result["missing_skills"]:
        top = ", ".join(jd_result["missing_skills"][:8])
        tips.append(f"Add these job-relevant keywords if you have them: {top}.")
    if not tips:
        tips.append("Your resume looks well-structured. Great job!")
    return tips