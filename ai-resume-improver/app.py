from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from ai_improver import ImprovementResult, improve_resume
from resume_parser import extract_resume_text

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="AI Resume Improvement Generator", page_icon=":memo:", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
      background: linear-gradient(180deg, #ecfeff 0%, #f8fafc 45%, #ffffff 100%);
    }
    .hero {
      padding: 1.15rem 1.35rem;
      border-radius: 14px;
      background: linear-gradient(135deg, #0f766e 0%, #0284c7 70%);
      color: white;
      box-shadow: 0 8px 24px rgba(2,132,199,0.2);
      margin-bottom: 1rem;
    }
    .hero h1 { margin: 0; font-size: 1.9rem; }
    .hero p { margin: .45rem 0 0; opacity: .95; }
    .card {
      background: #fff;
      border: 1px solid #dbeafe;
      border-radius: 12px;
      padding: .85rem 1rem;
      margin-bottom: .75rem;
      box-shadow: 0 4px 12px rgba(15,23,42,.04);
    }
    .title { font-size: .85rem; color: #475569; font-weight: 600; margin-bottom: .2rem; }
    .value { font-size: 1.6rem; font-weight: 700; color: #0f172a; }
    .chip {
      display: inline-block;
      border: 1px solid #bae6fd;
      background: #f0f9ff;
      color: #075985;
      border-radius: 999px;
      padding: .2rem .55rem;
      margin: .12rem;
      font-size: .8rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>AI Resume Improvement Generator</h1>
      <p>Upload your resume and get weak sections rewritten with professional, impact-focused wording.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

uploaded_file = st.file_uploader("Upload Resume (PDF or DOCX)", type=["pdf", "docx"])
analyze_clicked = st.button("Generate Improved Resume", type="primary", use_container_width=True)

if analyze_clicked:
    if uploaded_file is None:
        st.error("Please upload a resume file.")
    else:
        file_path = UPLOAD_DIR / uploaded_file.name
        file_path.write_bytes(uploaded_file.getvalue())

        with st.spinner("Analyzing and improving resume..."):
            resume_text = extract_resume_text(uploaded_file.name, uploaded_file.getvalue())
            result: ImprovementResult = improve_resume(resume_text)

        st.success("Improved resume generated.")
        st.caption(f"AI Provider: {result.ai_provider_used or 'rule-based fallback'}")

        c1, c2, c3 = st.columns(3)
        c1.markdown(
            f"<div class='card'><div class='title'>Resume Score</div><div class='value'>{result.resume_score:.1f}/100</div></div>",
            unsafe_allow_html=True,
        )
        c2.markdown(
            f"<div class='card'><div class='title'>Weak Sentences</div><div class='value'>{len(result.weak_sentences)}</div></div>",
            unsafe_allow_html=True,
        )
        c3.markdown(
            f"<div class='card'><div class='title'>Rewritten Sentences</div><div class='value'>{len(result.rewritten_sentences)}</div></div>",
            unsafe_allow_html=True,
        )

        st.progress(min(max(int(round(result.resume_score)), 0), 100))

        text_left, text_right = st.columns(2, gap="large")
        with text_left:
            st.subheader("Original Resume Text")
            st.text_area("Original", result.original_text, height=360)
        with text_right:
            st.subheader("AI Improved Resume Text")
            st.text_area("Improved", result.improved_text, height=360)

        tabs = st.tabs([
            "Weak Sections Rewrite",
            "Suggestions",
            "ATS Optimization",
            "Keyword Enhancement",
            "Action Verbs",
        ])

        with tabs[0]:
            if result.weak_sentences and result.rewritten_sentences:
                rows = [
                    {"Weak Sentence": old, "Improved Version": new}
                    for old, new in zip(result.weak_sentences, result.rewritten_sentences)
                ]
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            else:
                st.info("No weak sentences detected.")

        with tabs[1]:
            for idx, item in enumerate(result.suggestions, start=1):
                st.markdown(f"{idx}. {item}")

        with tabs[2]:
            for item in result.ats_optimization_suggestions:
                st.markdown(f"- {item}")

        with tabs[3]:
            if result.keyword_enhancement:
                st.markdown(
                    "".join(f"<span class='chip'>{k}</span>" for k in result.keyword_enhancement),
                    unsafe_allow_html=True,
                )
            else:
                st.success("Great keyword coverage detected.")

        with tabs[4]:
            st.markdown(
                "".join(f"<span class='chip'>{v}</span>" for v in result.action_verb_suggestions),
                unsafe_allow_html=True,
            )

        improved_filename = f"improved_{uploaded_file.name.rsplit('.', 1)[0]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        st.download_button(
            "Download Improved Resume",
            data=result.improved_text.encode("utf-8"),
            file_name=improved_filename,
            mime="text/plain",
            use_container_width=True,
        )

st.caption("Set AI provider using environment variables: AI_PROVIDER=openai or AI_PROVIDER=gemini.")
