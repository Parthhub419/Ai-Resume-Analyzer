from __future__ import annotations

import time
from datetime import datetime

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze_resume
from resume_parser import extract_resume_text
from utils import save_uploaded_file

load_dotenv()

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=":bar_chart:",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------- State ----------
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = []
if "active_resume_name" not in st.session_state:
    st.session_state.active_resume_name = ""
if "progress_step" not in st.session_state:
    st.session_state.progress_step = 1
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Dark"


# ---------- Styling ----------
def inject_styles(theme_mode: str) -> None:
    dark = theme_mode == "Dark"
    bg1 = "#0b1020" if dark else "#eef2ff"
    bg2 = "#130f2a" if dark else "#f8fafc"
    text = "#e2e8f0" if dark else "#0f172a"
    muted = "#94a3b8" if dark else "#475569"
    card_bg = "rgba(15, 23, 42, 0.45)" if dark else "rgba(255,255,255,0.72)"
    border = "rgba(148, 163, 184, 0.22)" if dark else "rgba(148, 163, 184, 0.35)"
    sidebar_bg = "linear-gradient(180deg, rgba(15,23,42,0.95), rgba(30,41,59,0.95))" if dark else "linear-gradient(180deg, rgba(226,232,240,0.95), rgba(241,245,249,0.95))"
    sidebar_text = "#f8fafc" if dark else "#0f172a"

    css = """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap');
        @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css');

        :root {
          --bg-1: @@BG1@@;
          --bg-2: @@BG2@@;
          --neon-1: #8b5cf6;
          --neon-2: #22d3ee;
          --text: @@TEXT@@;
          --muted: @@MUTED@@;
          --card-bg: @@CARD@@;
          --border: @@BORDER@@;
          --shadow: 0 10px 30px rgba(15, 23, 42, 0.35);
        }

        .stApp {
          font-family: 'Space Grotesk', sans-serif;
          background:
            radial-gradient(1000px 500px at 10% 10%, rgba(139, 92, 246, 0.25), transparent 60%),
            radial-gradient(800px 450px at 90% 20%, rgba(34, 211, 238, 0.22), transparent 60%),
            linear-gradient(145deg, var(--bg-1) 0%, var(--bg-2) 100%);
          color: var(--text);
        }

        .hero {
          border-radius: 20px;
          padding: 1.1rem 1.4rem;
          background: linear-gradient(120deg, rgba(139, 92, 246, 0.45), rgba(34, 211, 238, 0.28));
          border: 1px solid var(--border);
          box-shadow: var(--shadow);
          backdrop-filter: blur(12px);
          -webkit-backdrop-filter: blur(12px);
          margin-bottom: 1rem;
          animation: fadeIn 0.45s ease;
        }

        .hero h1 {
          margin: 0;
          font-size: 2rem;
          line-height: 1.2;
          color: var(--text);
          letter-spacing: 0.3px;
          animation: pulseGlow 2.4s ease-in-out infinite;
        }

        .hero p {
          margin: 0.45rem 0 0;
          color: var(--text);
          font-size: 1rem;
          opacity: .85;
        }

        .glass-card {
          background: var(--card-bg);
          border: 1px solid var(--border);
          border-radius: 16px;
          padding: 0.95rem 1rem;
          box-shadow: var(--shadow);
          backdrop-filter: blur(12px);
          -webkit-backdrop-filter: blur(12px);
          transition: transform .2s ease, box-shadow .2s ease, border-color .2s ease;
          animation: fadeInUp .5s ease;
        }

        .glass-card:hover {
          transform: translateY(-3px);
          border-color: rgba(34, 211, 238, 0.55);
          box-shadow: 0 16px 35px rgba(15, 23, 42, 0.5);
        }

        .metric-title {
          color: var(--muted);
          font-size: 0.82rem;
          font-weight: 600;
          margin-bottom: 0.28rem;
          text-transform: uppercase;
          letter-spacing: 0.45px;
        }

        .metric-value {
          color: var(--text);
          font-size: 1.7rem;
          font-weight: 700;
          line-height: 1.1;
        }

        .chip {
          display: inline-block;
          margin: 0.14rem;
          padding: 0.23rem 0.58rem;
          border-radius: 999px;
          border: 1px solid rgba(34, 211, 238, 0.4);
          background: rgba(34, 211, 238, 0.12);
          color: #cffafe;
          font-size: 0.8rem;
        }

        .chip-missing {
          border-color: rgba(251, 146, 60, 0.55);
          background: rgba(251, 146, 60, 0.12);
          color: #fed7aa;
        }

        .step-wrap {
          display: grid;
          grid-template-columns: repeat(3, minmax(0, 1fr));
          gap: 0.6rem;
          margin: 0.55rem 0 0.9rem;
        }

        .step {
          border-radius: 12px;
          padding: 0.5rem 0.65rem;
          text-align: center;
          font-size: 0.85rem;
          border: 1px solid var(--border);
          background: rgba(30, 41, 59, 0.35);
          color: #cbd5e1;
        }

        .step.active {
          background: linear-gradient(130deg, rgba(139,92,246,0.4), rgba(34,211,238,0.34));
          border-color: rgba(34, 211, 238, 0.5);
          color: #f8fafc;
        }

        .section-title {
          font-size: 1.15rem;
          color: var(--text);
          font-weight: 600;
          margin-bottom: 0.35rem;
        }

        .section-divider {
          height: 1px;
          margin: 1rem 0;
          background: linear-gradient(90deg, transparent, rgba(148,163,184,.5), transparent);
        }

        .animated-progress {
          width: 100%;
          height: 10px;
          border-radius: 999px;
          background: rgba(148,163,184,.25);
          overflow: hidden;
          margin-top: 6px;
          margin-bottom: 10px;
        }

        .animated-progress-fill {
          height: 100%;
          border-radius: 999px;
          background: linear-gradient(90deg, #8b5cf6, #22d3ee);
          transition: width .8s ease;
          animation: shimmer 2s linear infinite;
          background-size: 200% 100%;
        }

        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(6px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @keyframes fadeInUp {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }

        @keyframes shimmer {
          0% { background-position: 200% 0; }
          100% { background-position: -200% 0; }
        }

        @keyframes pulseGlow {
          0%, 100% { text-shadow: 0 0 0 rgba(34,211,238,0); }
          50% { text-shadow: 0 0 15px rgba(34,211,238,.35); }
        }

        [data-testid="stSidebar"] {
          background: @@SIDEBARBG@@;
          border-right: 1px solid rgba(148,163,184,0.22);
          color: @@SIDEBARTEXT@@;
        }
        </style>
        """
    css = (
        css.replace("@@BG1@@", bg1)
        .replace("@@BG2@@", bg2)
        .replace("@@TEXT@@", text)
        .replace("@@MUTED@@", muted)
        .replace("@@CARD@@", card_bg)
        .replace("@@BORDER@@", border)
        .replace("@@SIDEBARBG@@", sidebar_bg)
        .replace("@@SIDEBARTEXT@@", sidebar_text)
    )
    st.markdown(css, unsafe_allow_html=True)


# ---------- Helpers ----------
def step_indicator(step: int) -> None:
    classes = ["active" if step >= idx else "" for idx in (1, 2, 3)]
    st.markdown(
        f"""
        <div class="step-wrap">
          <div class="step {classes[0]}">1. Upload</div>
          <div class="step {classes[1]}">2. Analyze</div>
          <div class="step {classes[2]}">3. Results</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_divider() -> None:
    st.markdown("<div class='section-divider'></div>", unsafe_allow_html=True)


def section_title(icon: str, title: str) -> None:
    st.markdown(f"<div class='section-title'><i class='{icon}'></i> {title}</div>", unsafe_allow_html=True)


def animated_progress(value: float) -> None:
    safe = max(0.0, min(100.0, value))
    st.markdown(
        f"""
        <div class="animated-progress">
          <div class="animated-progress-fill" style="width:{safe:.1f}%"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def glass_metric_card(title: str, value: str) -> None:
    st.markdown(
        f"""
        <div class="glass-card">
          <div class="metric-title">{title}</div>
          <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def strength_label(score: float) -> str:
    if score >= 85:
        return "Excellent"
    if score >= 70:
        return "Strong"
    if score >= 55:
        return "Moderate"
    return "Needs Work"


def current_selection() -> dict | None:
    if not st.session_state.analysis_results:
        return None
    if st.session_state.active_resume_name:
        for item in st.session_state.analysis_results:
            if item["resume_name"] == st.session_state.active_resume_name:
                return item
    return st.session_state.analysis_results[-1]


def skill_category_counts(skills: list[str]) -> pd.DataFrame:
    technical = {"python", "java", "javascript", "typescript", "sql", "react", "node.js", "django", "flask", "fastapi"}
    cloud_devops = {"aws", "azure", "gcp", "docker", "kubernetes", "ci/cd", "linux", "git"}
    data_ai = {"machine learning", "deep learning", "nlp", "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "tableau", "power bi"}

    s = set(skills)
    counts = {
        "Technical": len(s & technical),
        "Cloud/DevOps": len(s & cloud_devops),
        "Data/AI": len(s & data_ai),
        "Other": max(0, len(s) - len((s & technical) | (s & cloud_devops) | (s & data_ai))),
    }
    return pd.DataFrame({"Category": list(counts.keys()), "Count": list(counts.values())})


def build_report_text(selected: dict) -> str:
    result = selected["result"]
    lines = [
        f"Resume Report: {selected['resume_name']}",
        f"Generated: {selected['analyzed_at']}",
        "",
        f"ATS Score: {result.score.ats_score:.1f}/100",
        f"Keyword Match: {result.score.keyword_match_score:.1f}%",
        f"Skill Match: {selected['skill_match_percent']:.1f}%",
        f"Strength Level: {strength_label(result.score.ats_score)}",
        "",
        "Skills Found:",
        ", ".join(result.extracted_skills) if result.extracted_skills else "None",
        "",
        "Missing Skills:",
        ", ".join(result.missing_skills) if result.missing_skills else "None",
        "",
        "Matched Keywords:",
        ", ".join(selected["matched_keywords"]) if selected["matched_keywords"] else "None",
        "",
        "Suggestions:",
    ]
    lines.extend([f"- {item}" for item in result.suggestions])
    return "\n".join(lines)


def chart_text_color() -> str:
    return "#e2e8f0" if st.session_state.theme_mode == "Dark" else "#0f172a"


# ---------- Analysis pipeline ----------
def run_analysis(resume_files: list, job_description: str) -> None:
    progress = st.progress(0)
    status = st.empty()

    batch_results: list[dict] = []
    for idx, resume_file in enumerate(resume_files, start=1):
        status.info(f"Analyzing {resume_file.name} ({idx}/{len(resume_files)})")
        save_uploaded_file(resume_file)
        resume_text = extract_resume_text(resume_file.name, resume_file.getvalue())
        result = analyze_resume(resume_text, job_description)

        resume_keywords = set(result.extracted_keywords)
        jd_keywords = set(result.jd_keywords)
        matched_keywords = sorted(resume_keywords & jd_keywords)

        skill_total = max(len(result.matched_skills) + len(result.missing_skills), 1)
        skill_match_percent = round((len(result.matched_skills) / skill_total) * 100, 1)

        batch_results.append(
            {
                "resume_name": resume_file.name,
                "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "result": result,
                "resume_text": resume_text,
                "matched_keywords": matched_keywords,
                "skill_match_percent": skill_match_percent,
            }
        )

        progress.progress(int(idx / len(resume_files) * 100))
        time.sleep(0.08)

    status.success(f"Analysis complete for {len(batch_results)} resume(s).")
    st.session_state.analysis_results.extend(batch_results)
    st.session_state.active_resume_name = batch_results[-1]["resume_name"]


# ---------- Sidebar ----------
def sidebar_nav() -> str:
    st.sidebar.markdown("## Resume SaaS Navigator")
    theme_choice = st.sidebar.radio("Theme", ["Dark", "Light"], index=0 if st.session_state.theme_mode == "Dark" else 1)
    st.session_state.theme_mode = theme_choice
    section = st.sidebar.radio(
        "Go To",
        options=["Upload Resume", "Dashboard", "Skill Analysis", "Suggestions"],
        index=0,
    )

    if st.session_state.analysis_results:
        options = [item["resume_name"] for item in st.session_state.analysis_results]
        default_index = max(0, options.index(st.session_state.active_resume_name)) if st.session_state.active_resume_name in options else len(options) - 1
        selected = st.sidebar.selectbox("Active Resume", options=options, index=default_index)
        st.session_state.active_resume_name = selected

    if st.sidebar.button("Clear Session Results", use_container_width=True):
        st.session_state.analysis_results = []
        st.session_state.active_resume_name = ""
        st.session_state.progress_step = 1
        st.sidebar.success("Session cleared")

    return section


# ---------- UI Sections ----------
def render_header() -> None:
    st.markdown(
        """
        <div class="hero">
          <h1><i class="fa-solid fa-sparkles"></i> AI Resume Analyzer</h1>
          <p>Modern SaaS-style resume intelligence with ATS scoring, skill gap insights, and AI-powered recommendations.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_upload_section() -> None:
    section_title("fa-solid fa-cloud-arrow-up", "Upload Resume")

    files_col, jd_col = st.columns([1, 1], gap="large")
    with files_col:
        resume_files = st.file_uploader(
            "Drag and drop resume files",
            type=["pdf", "docx"],
            accept_multiple_files=True,
            help="Upload one or more resumes in PDF or DOCX format.",
        )
        if resume_files:
            st.success(f"Uploaded {len(resume_files)} file(s) successfully.")

    with jd_col:
        job_description = st.text_area(
            "Job Description",
            placeholder="Paste job description here for ATS and skill matching...",
            height=220,
        )

    section_divider()
    section_title("fa-regular fa-file-lines", "File Preview")
    if resume_files:
        preview_names = "\n".join(f"- {f.name}" for f in resume_files)
        st.markdown(f"```text\n{preview_names}\n```")
    else:
        st.info("No files uploaded yet.")

    if st.button("Analyze Resume(s)", type="primary", use_container_width=True):
        if not resume_files:
            st.error("Please upload at least one resume file.")
            return
        if not job_description.strip():
            st.error("Please add a job description.")
            return

        st.session_state.progress_step = 2
        with st.spinner("Running advanced analysis..."):
            run_analysis(resume_files, job_description)
        st.session_state.progress_step = 3


def render_dashboard_section(selected: dict) -> None:
    result = selected["result"]
    s = result.score
    ctext = chart_text_color()

    section_title("fa-solid fa-chart-line", "Dashboard")

    g_col, m_col = st.columns([1, 1.2], gap="large")
    with g_col:
        gauge = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=s.ats_score,
                number={"suffix": "/100", "font": {"size": 34, "color": ctext}},
                gauge={
                    "axis": {"range": [0, 100], "tickcolor": "#94a3b8"},
                    "bar": {"color": "#22d3ee"},
                    "bgcolor": "rgba(15,23,42,0.3)",
                    "steps": [
                        {"range": [0, 50], "color": "rgba(251,146,60,0.35)"},
                        {"range": [50, 75], "color": "rgba(139,92,246,0.35)"},
                        {"range": [75, 100], "color": "rgba(34,211,238,0.35)"},
                    ],
                },
                title={"text": "Resume Score", "font": {"size": 20, "color": ctext}},
            )
        )
        gauge.update_layout(height=320, margin=dict(l=10, r=10, t=30, b=10), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(gauge, use_container_width=True)
        animated_progress(s.ats_score)

    with m_col:
        mc1, mc2 = st.columns(2)
        with mc1:
            glass_metric_card("ATS Score", f"{s.ats_score:.1f}")
            glass_metric_card("Skills Found", str(len(result.extracted_skills)))
        with mc2:
            glass_metric_card("Missing Skills", str(len(result.missing_skills)))
            glass_metric_card("Strength Level", strength_label(s.ats_score))

    viz1, viz2 = st.columns([1, 1], gap="large")
    with viz1:
        skill_match = selected["skill_match_percent"]
        donut = go.Figure(
            data=[
                go.Pie(
                    labels=["Matched", "Missing"],
                    values=[skill_match, max(0.0, 100 - skill_match)],
                    hole=0.67,
                    marker={"colors": ["#22d3ee", "#fb923c"]},
                    textinfo="label+percent",
                )
            ]
        )
        donut.update_layout(
            title="Skill Match Percentage",
            height=320,
            margin=dict(l=10, r=10, t=40, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font={"color": ctext},
        )
        st.plotly_chart(donut, use_container_width=True)

    with viz2:
        radar = go.Figure()
        radar.add_trace(
            go.Scatterpolar(
                r=[s.section_score, s.keyword_match_score, s.formatting_score, s.experience_score],
                theta=["Sections", "Keywords", "Formatting", "Experience"],
                fill="toself",
                line={"color": "#8b5cf6"},
                fillcolor="rgba(139,92,246,0.35)",
                name="Resume Strength",
            )
        )
        radar.update_layout(
            title="Resume Strength Radar",
            polar={"radialaxis": {"visible": True, "range": [0, 100], "gridcolor": "rgba(148,163,184,0.25)"}},
            height=320,
            margin=dict(l=10, r=10, t=40, b=10),
            paper_bgcolor="rgba(0,0,0,0)",
            font={"color": ctext},
        )
        st.plotly_chart(radar, use_container_width=True)


def render_skill_analysis_section(selected: dict) -> None:
    result = selected["result"]
    ctext = chart_text_color()
    section_title("fa-solid fa-layer-group", "Skill Analysis")

    cat_df = skill_category_counts(result.extracted_skills)
    bar = go.Figure(
        data=[
            go.Bar(
                x=cat_df["Category"],
                y=cat_df["Count"],
                marker={"color": ["#22d3ee", "#8b5cf6", "#a78bfa", "#64748b"]},
                text=cat_df["Count"],
                textposition="outside",
            )
        ]
    )
    bar.update_layout(
        title="Skill Categories",
        height=320,
        margin=dict(l=10, r=10, t=40, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": ctext},
        yaxis={"gridcolor": "rgba(148,163,184,0.2)"},
    )
    st.plotly_chart(bar, use_container_width=True)

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("**Skills Found**")
        if result.extracted_skills:
            st.markdown("".join(f"<span class='chip'>{s}</span>" for s in result.extracted_skills), unsafe_allow_html=True)
        else:
            st.info("No skills extracted.")

    with right:
        st.markdown("**Missing Skills**")
        if result.missing_skills:
            st.markdown("".join(f"<span class='chip chip-missing'>{s}</span>" for s in result.missing_skills), unsafe_allow_html=True)
        else:
            st.success("No key skills missing.")

    with st.expander("Matched Keywords"):
        if selected["matched_keywords"]:
            st.markdown("".join(f"<span class='chip'>{k}</span>" for k in selected["matched_keywords"]), unsafe_allow_html=True)
        else:
            st.info("No matched keywords detected.")


def render_suggestions_section(selected: dict) -> None:
    result = selected["result"]
    section_title("fa-solid fa-lightbulb", "Suggestions")

    sug_col, rew_col = st.columns([1, 1], gap="large")
    with sug_col:
        st.markdown("**Improvement Suggestions**")
        for idx, suggestion in enumerate(result.suggestions, start=1):
            st.markdown(f"{idx}. {suggestion}")

        st.markdown("**ATS Optimization**")
        st.markdown(f"- Keep score above 75 for stronger shortlist potential.")
        st.markdown(f"- Increase keyword match by adding role-relevant terms naturally.")
        st.markdown(f"- Use quantified experience bullets in top 2 experience entries.")

    with rew_col:
        st.markdown("**Weak Section Rewrites**")
        if result.weak_sentences and result.rewritten_sentences:
            rewrite_df = pd.DataFrame(
                {
                    "Weak Sentence": result.weak_sentences[: len(result.rewritten_sentences)],
                    "Improved Rewrite": result.rewritten_sentences,
                }
            )
            st.dataframe(rewrite_df, use_container_width=True, hide_index=True)
        else:
            st.info("No weak-sentence rewrites available.")

    with st.expander("Raw Resume Preview"):
        st.text_area("Extracted Text", selected["resume_text"], height=240)

    section_divider()
    report_text = build_report_text(selected)
    st.download_button(
        "Download Report",
        data=report_text.encode("utf-8"),
        file_name=f"resume_report_{selected['resume_name']}.txt",
        mime="text/plain",
        use_container_width=True,
    )


# ---------- Main ----------
section = sidebar_nav()
inject_styles(st.session_state.theme_mode)
render_header()
step_indicator(st.session_state.progress_step)

selected = current_selection()

if section == "Upload Resume":
    render_upload_section()
elif not selected:
    st.info("Analyze at least one resume from the Upload Resume section to view insights.")
elif section == "Dashboard":
    render_dashboard_section(selected)
elif section == "Skill Analysis":
    render_skill_analysis_section(selected)
elif section == "Suggestions":
    render_suggestions_section(selected)

st.caption("Progress flow: Upload -> Analyze -> Results. The layout is responsive and optimized for desktop and mobile.")
