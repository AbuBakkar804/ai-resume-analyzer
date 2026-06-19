"""Professional Streamlit GUI for the multilingual AI Resume Analyzer."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from parser import extract_text
from analyzer import (
    detect_language, extract_contact, extract_name, extract_skills,
    detect_sections, estimate_experience_years, jd_match, score_resume,
    generate_suggestions,
)

# --------------------------- Page configuration -----------------------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="\U0001F4C4",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------ Custom CSS ----------------------------------
st.markdown("""
<style>
    /* Hide default streamlit chrome */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* App background */
    .stApp {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }

    /* Hero header */
    .hero {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
        padding: 2.5rem 2rem;
        border-radius: 18px;
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 30px rgba(79,70,229,0.35);
    }
    .hero h1 {
        color: #ffffff;
        font-size: 2.4rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero p {
        color: #e0e7ff;
        font-size: 1.05rem;
        margin: 0.4rem 0 0 0;
    }

    /* Metric / info cards */
    .card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(8px);
    }
    .card h3 {
        color: #c7d2fe;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 0 0 0.75rem 0;
    }
    .stat-value {
        color: #ffffff;
        font-size: 1.6rem;
        font-weight: 700;
    }
    .stat-label {
        color: #94a3b8;
        font-size: 0.8rem;
    }

    /* Skill pills */
    .pill {
        display: inline-block;
        background: rgba(79,70,229,0.2);
        border: 1px solid rgba(124,58,237,0.4);
        color: #c7d2fe;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        margin: 3px;
    }
    .pill-green {
        background: rgba(16,185,129,0.18);
        border: 1px solid rgba(16,185,129,0.45);
        color: #6ee7b7;
    }
    .pill-red {
        background: rgba(239,68,68,0.15);
        border: 1px solid rgba(239,68,68,0.4);
        color: #fca5a5;
    }

    /* Section titles */
    .section-title {
        color: #f1f5f9;
        font-size: 1.25rem;
        font-weight: 700;
        margin: 1.5rem 0 0.75rem 0;
        border-left: 4px solid #7c3aed;
        padding-left: 0.75rem;
    }

    /* Suggestion items */
    .tip {
        background: rgba(245,158,11,0.08);
        border-left: 3px solid #f59e0b;
        color: #fde68a;
        padding: 0.7rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.5rem;
        font-size: 0.9rem;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1rem;
        font-weight: 600;
        transition: transform 0.15s ease;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(124,58,237,0.4);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0f172a;
        border-right: 1px solid rgba(255,255,255,0.06);
    }
</style>
""", unsafe_allow_html=True)

LANG_NAMES = {
    "en": "English", "es": "Spanish", "fr": "French", "de": "German",
    "it": "Italian", "pt": "Portuguese", "nl": "Dutch", "ar": "Arabic",
    "zh-cn": "Chinese", "ja": "Japanese", "ko": "Korean", "ru": "Russian",
    "hi": "Hindi", "ur": "Urdu", "tr": "Turkish", "fa": "Persian",
}


def gauge(value, title, color="#7c3aed"):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number={"suffix": "%", "font": {"color": "#ffffff", "size": 36}},
        title={"text": title, "font": {"color": "#c7d2fe", "size": 16}},
        gauge={
            "axis": {"range": [0, 100], "tickcolor": "#64748b"},
            "bar": {"color": color},
            "bgcolor": "rgba(0,0,0,0)",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 50], "color": "rgba(239,68,68,0.15)"},
                {"range": [50, 75], "color": "rgba(245,158,11,0.15)"},
                {"range": [75, 100], "color": "rgba(16,185,129,0.15)"},
            ],
        },
    ))
    fig.update_layout(
        height=260,
        margin=dict(l=20, r=20, t=50, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        font={"color": "#e2e8f0"},
    )
    return fig


def pills(items, cls="pill"):
    if not items:
        return "<span style='color:#64748b'>None</span>"
    return "".join(f"<span class='{cls}'>{i}</span>" for i in items)


# ------------------------------ Hero header ---------------------------------
st.markdown("""
<div class="hero">
    <h1>\U0001F4C4 AI Resume Analyzer</h1>
    <p>Multilingual NLP analysis \u2022 Smart job-description matching \u2022 Instant feedback</p>
</div>
""", unsafe_allow_html=True)

# ------------------------------- Sidebar ------------------------------------
with st.sidebar:
    st.markdown("### \U0001F4E4 Upload Resume")
    uploaded = st.file_uploader("PDF or DOCX", type=["pdf", "docx"],
                                label_visibility="collapsed")
    st.markdown("### \U0001F3AF Match Against a Job")
    jd_text = st.text_area("Paste job description (optional)",
                           height=220, label_visibility="collapsed",
                           placeholder="Paste the job description here to get a match score...")
    analyze = st.button("\u26A1 Analyze Resume", use_container_width=True)
    st.markdown("---")
    st.caption("Supports resumes in 50+ languages. "
               "First run downloads the AI model (~120 MB).")


# ------------------------------- Main logic ---------------------------------
if analyze:
    if not uploaded:
        st.warning("\u26A0\uFE0F Please upload a resume in the sidebar first.")
        st.stop()

    with st.spinner("\U0001F50D Reading and analyzing your resume..."):
        text = extract_text(uploaded, uploaded.name)
        if not text.strip():
            st.error("Couldn't extract text. The file may be a scanned image "
                     "(needs OCR) or empty.")
            st.stop()

        lang = detect_language(text)
        contact = extract_contact(text)
        name = extract_name(text)
        skills = extract_skills(text)
        sections = detect_sections(text)
        exp_years = estimate_experience_years(text)
        score = score_resume(text, sections, skills, contact)
        jd_result = jd_match(text, jd_text) if jd_text.strip() else None
        suggestions = generate_suggestions(sections, skills, contact, jd_result)

    # --------------------------- Top stat cards ----------------------------
    c1, c2, c3, c4 = st.columns(4)
    stats = [
        (c1, "Language", LANG_NAMES.get(lang, lang.upper())),
        (c2, "Candidate", name or "Not found"),
        (c3, "Skills Found", str(len(skills["all"]))),
        (c4, "Experience", f"{exp_years} yrs" if exp_years else "N/A"),
    ]
    for col, label, value in stats:
        col.markdown(f"""
        <div class="card">
            <div class="stat-label">{label}</div>
            <div class="stat-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)

    # ------------------------------ Gauges ---------------------------------
    g1, g2 = st.columns(2)
    with g1:
        st.plotly_chart(gauge(score["total"], "Resume Quality Score"),
                        use_container_width=True)
    with g2:
        if jd_result:
            st.plotly_chart(
                gauge(jd_result["semantic_score"], "Job Match Score", "#10b981"),
                use_container_width=True)
        else:
            st.markdown("""
            <div class="card" style="text-align:center; padding:3rem 1rem;">
                <div class="stat-label">Paste a job description in the sidebar
                to see how well this resume matches.</div>
            </div>
            """, unsafe_allow_html=True)

    # ------------------------- Score breakdown chart -----------------------
    with st.expander("\U0001F4CA View score breakdown"):
        bd = score["breakdown"]
        df = pd.DataFrame({"Category": [k.title() for k in bd],
                           "Points": list(bd.values())})
        st.bar_chart(df.set_index("Category"), color="#7c3aed")
        st.caption(f"Word count: {score['word_count']}")

    # ----------------------------- Two columns -----------------------------
    left, right = st.columns(2)

    with left:
        st.markdown('<div class="section-title">\U0001F4DE Contact Info</div>',
                    unsafe_allow_html=True)
        dash = "\u2014"
        email_v = contact["email"] or dash
        phone_v = contact["phone"] or dash
        linkedin_v = contact["linkedin"] or dash
        github_v = contact["github"] or dash
        st.markdown(f"""
        <div class="card">
            <p style="color:#e2e8f0;margin:0.3rem 0">\U0001F4E7 {email_v}</p>
            <p style="color:#e2e8f0;margin:0.3rem 0">\U0001F4F1 {phone_v}</p>
            <p style="color:#e2e8f0;margin:0.3rem 0">\U0001F517 {linkedin_v}</p>
            <p style="color:#e2e8f0;margin:0.3rem 0">\U0001F4BB {github_v}</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="section-title">\U0001F4CB Sections Detected</div>',
                    unsafe_allow_html=True)
        rows = ""
        for sec, present in sections.items():
            icon = "\u2705" if present else "\u274C"
            rows += f"<p style='color:#e2e8f0;margin:0.3rem 0'>{icon} {sec.title()}</p>"
        st.markdown(f'<div class="card">{rows}</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="section-title">\U0001F6E0\uFE0F Skills by Category</div>',
                    unsafe_allow_html=True)
        if skills["by_category"]:
            html = "<div class='card'>"
            for cat, items in skills["by_category"].items():
                html += f"<div style='margin-bottom:0.8rem'>"
                html += f"<div class='stat-label'>{cat.replace('_',' ').title()}</div>"
                html += pills(items) + "</div>"
            html += "</div>"
            st.markdown(html, unsafe_allow_html=True)
        else:
            st.markdown("<div class='card'><span style='color:#64748b'>"
                        "No recognized skills found.</span></div>",
                        unsafe_allow_html=True)

    # --------------------------- JD match details --------------------------
    if jd_result:
        st.markdown('<div class="section-title">\U0001F3AF Job Match Details</div>',
                    unsafe_allow_html=True)
        m1, m2 = st.columns(2)
        with m1:
            st.markdown(f"""
            <div class="card">
                <h3>\u2705 Matched Skills</h3>
                {pills(jd_result['matched_skills'], 'pill pill-green')}
            </div>
            """, unsafe_allow_html=True)
        with m2:
            st.markdown(f"""
            <div class="card">
                <h3>\u274C Missing Skills</h3>
                {pills(jd_result['missing_skills'], 'pill pill-red')}
            </div>
            """, unsafe_allow_html=True)

    # ----------------------------- Suggestions -----------------------------
    st.markdown('<div class="section-title">\U0001F4A1 Suggestions to Improve</div>',
                unsafe_allow_html=True)
    for tip in suggestions:
        st.markdown(f'<div class="tip">\U0001F449 {tip}</div>', unsafe_allow_html=True)

else:
    st.markdown("""
    <div class="card" style="text-align:center; padding:3rem 2rem;">
        <div style="font-size:3rem">\U0001F44B</div>
        <div class="stat-value" style="margin-top:1rem">Welcome!</div>
        <p style="color:#94a3b8; max-width:520px; margin:0.75rem auto 0">
            Upload your resume (PDF or DOCX) in the sidebar and click
            <b>Analyze Resume</b>. Optionally paste a job description to see
            how well your resume matches. Works with resumes in any language.
        </p>
    </div>
    """, unsafe_allow_html=True)
