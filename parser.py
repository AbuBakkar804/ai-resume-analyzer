"""Extract clean text from PDF or DOCX resumes (any language)."""

import re
import pdfplumber
from docx import Document


def extract_text_from_pdf(file) -> str:
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def extract_text_from_docx(file) -> str:
    doc = Document(file)
    paragraphs = [p.text for p in doc.paragraphs]
    # Many resumes use tables for layout - pull text from those cells too
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)
    return "\n".join(paragraphs)


def extract_text(file, filename: str) -> str:
    """Route to the correct extractor based on file extension."""
    name = filename.lower()
    if name.endswith(".pdf"):
        raw = extract_text_from_pdf(file)
    elif name.endswith(".docx"):
        raw = extract_text_from_docx(file)
    else:
        raise ValueError("Unsupported file type. Upload a PDF or DOCX.")
    return clean_text(raw)


def clean_text(text: str) -> str:
    """Light cleaning that preserves non-Latin characters."""
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()
