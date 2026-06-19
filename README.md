# AI Resume Analyzer

A multilingual, NLP-powered resume analyzer built with Streamlit. Upload a
resume (PDF or DOCX) in any language and get instant analysis: detected
language, contact info, skills, sections, a quality score, and optional
job-description matching.

## Features
- Works with resumes in 50+ languages (multilingual embeddings + NER)
- Extracts contact info, name, skills, and sections
- Resume quality score with breakdown
- Semantic job-description match score + missing-skill detection
- Polished, professional dark UI

## Setup (Windows PowerShell)

```powershell
cd resume-analyzer
pip install -r requirements.txt
python -m spacy download xx_ent_wiki_sm
python -m spacy download en_core_web_sm
```

## Run

```powershell
streamlit run app.py
```

The first run downloads the multilingual embedding model (~120 MB), then
caches it for fast subsequent runs.

## Files
- `app.py` - Streamlit GUI
- `parser.py` - PDF/DOCX text extraction
- `analyzer.py` - NLP analysis (language, skills, scoring, JD match)
- `skills_db.py` - skill database + multilingual section headers
- `requirements.txt` - dependencies

## Note on scanned PDFs
Image-based / scanned PDFs return no text. To support them, add OCR
(Tesseract with the relevant language packs) in `parser.py`.
