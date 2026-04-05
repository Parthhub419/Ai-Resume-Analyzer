from __future__ import annotations

from datetime import datetime

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from ai_feedback import generate_ai_profile_feedback
from profile_analyzer import LinkedInAnalysis, analyze_linkedin_profile
from utils import build_pdf_report, build_text_report, save_uploaded_pdf

load_dotenv()

st.set_page_config(page_title="AI LinkedIn Profile Analyzer", page_icon=":briefcase:", layout="wide")

st.markdown(
    """
    <style>
    .stApp {
      background: radial-gradient(circle at 10% 15%, #eff6ff 0%, #f8fafc 45%, #ffffff 100%);
    }
    .hero {
      border-radius: 16px;
      padding: 1.15rem 1.35rem;
      background: linear-gradient(135deg, #1d4ed8 0%, #0369a1 70%);
      color: white;
      box-shadow: 0 8px 24px rgba(3, 105, 161, 0.25);
      margin-bottom: 1rem;
    }
    .hero h1 { margin: 0; font-size: 1.85rem; }
    .hero p { margin: 0.45rem 0 0; opacity: 0.95; }
    .card {
      background: #ffffff;
      border: 1px solid #dbeafe;
      border-radius: 12px;
      padding: 0.9rem 1rem;
      margin-bottom: 0.75rem;
      box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }
    .card-title {
      font-size: 0.85rem;
      color: #475569;
      margin-bottom: 0.25rem;
      font-weight: 600;
    }
    .card-value {
      font-size: 1.6rem;
      color: #0f172a;
      font-weight: 700;
    }
    .chip {
      display: inline-block;
      border: 1px solid #bfdbfe;
      background: #eff6ff;
      color: #1e3a8a;
      border-radius: 999px;
      padding: 0.2rem 0.55rem;
      margin: 0.12rem;
      font-size: 0.8rem;
    }
    .chip-missing {
      border-color: #fed7aa;
      background: #fff7ed;
      color: #9a3412;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>AI LinkedIn Profile Analyzer</h1>
      <p>Analyze profile quality, skill gaps, career direction, and hiring-readiness with NLP + AI feedback.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

input_left, input_right = st.columns([1.2, 1], gap="large")
with input_left:
    profile_text = st.text_area(
        "Paste LinkedIn Profile Text",
        placeholder="Paste your LinkedIn About, Experience, Skills, Achievements, and Certifications sections...",
        height=250,
    )
with input_right:
    uploaded_pdf = st.file_uploader("Upload LinkedIn Profile PDF", type=["pdf"])
    st.caption("Tip: You can provide text, PDF, or both for better analysis.")

analyze_clicked = st.button("Analyze LinkedIn Profile", type="primary", use_container_width=True)

if analyze_clicked:
    if not profile_text.strip() and uploaded_pdf is None:
        st.error("Please paste profile text or upload a profile PDF.")
    else:
        pdf_bytes = None
        if uploaded_pdf is not None:
            save_uploaded_pdf(uploaded_pdf)
            pdf_bytes = uploaded_pdf.getvalue()

        with st.spinner("Analyzing profile..."):
            result: LinkedInAnalysis = analyze_linkedin_profile(profile_text, pdf_bytes)

            ai_data, ai_provider = generate_ai_profile_feedback(
                profile_text=(profile_text or "")[:8000],
                extracted_skills=result.extracted_skills,
                missing_skills=result.missing_skills,
            )

        if ai_data:
            result.suggested_improvements = ai_data.get("suggested_improvements", result.suggested_improvements)
            result.skill_gap_analysis = ai_data.get("skill_gap_analysis", result.skill_gap_analysis)
            ai_career_paths = ai_data.get("career_paths", [])
            ai_certs = ai_data.get("recommended_certifications", [])
            if ai_career_paths:
                result.career_path_suggestions = ai_career_paths
            if ai_certs:
                result.recommended_certifications = ai_certs
            ai_insights = ai_data.get("career_insights", [])
        else:
            ai_provider = "rule-based"
            ai_insights = []

        st.success("Profile analysis complete.")
        st.caption(f"Feedback engine: {ai_provider}")

        skills_count = len(result.extracted_skills)
        missing_count = len(result.missing_skills)
        achievements_count = len(result.extracted_achievements)
        profile_strength = min(100.0, round((skills_count * 4 + achievements_count * 6), 1))

        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(
            f"<div class='card'><div class='card-title'>Profile Strength</div><div class='card-value'>{profile_strength:.0f}/100</div></div>",
            unsafe_allow_html=True,
        )
        c2.markdown(
            f"<div class='card'><div class='card-title'>Skills Detected</div><div class='card-value'>{skills_count}</div></div>",
            unsafe_allow_html=True,
        )
        c3.markdown(
            f"<div class='card'><div class='card-title'>Missing Skills</div><div class='card-value'>{missing_count}</div></div>",
            unsafe_allow_html=True,
        )
        c4.markdown(
            f"<div class='card'><div class='card-title'>Achievements Found</div><div class='card-value'>{achievements_count}</div></div>",
            unsafe_allow_html=True,
        )

        st.progress(int(profile_strength))

        demand_df = pd.DataFrame(
            [{"Industry": k, "Demand Alignment %": v} for k, v in result.industry_skill_demand.items()]
        ).sort_values("Demand Alignment %", ascending=False)

        chart_left, chart_right = st.columns([1.1, 1], gap="large")
        with chart_left:
            st.subheader("Industry Skill Demand Analysis")
            demand_fig = px.bar(
                demand_df,
                x="Industry",
                y="Demand Alignment %",
                color="Demand Alignment %",
                color_continuous_scale="Blues",
                text="Demand Alignment %",
                range_y=[0, 100],
            )
            demand_fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10), coloraxis_showscale=False)
            demand_fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
            st.plotly_chart(demand_fig, use_container_width=True)

        with chart_right:
            st.subheader("Skill Gap Snapshot")
            gap_df = pd.DataFrame(
                {
                    "Category": ["Detected Skills", "Missing Skills"],
                    "Count": [skills_count, missing_count],
                }
            )
            gap_fig = px.pie(gap_df, names="Category", values="Count", hole=0.6, color="Category", color_discrete_map={"Detected Skills": "#1d4ed8", "Missing Skills": "#f97316"})
            gap_fig.update_layout(height=340, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(gap_fig, use_container_width=True)

        sections = st.tabs([
            "Skill Extraction Results",
            "Career Insights",
            "Suggested Improvements",
            "Skill Gap Analysis",
            "Career Paths & Certifications",
        ])

        with sections[0]:
            if result.extracted_skills:
                st.markdown("".join(f"<span class='chip'>{s}</span>" for s in result.extracted_skills), unsafe_allow_html=True)
            else:
                st.info("No skills extracted. Add richer technical/profile details.")

            st.markdown("**Missing Skills Based on Industry Trends**")
            if result.missing_skills:
                st.markdown("".join(f"<span class='chip chip-missing'>{s}</span>" for s in result.missing_skills), unsafe_allow_html=True)
            else:
                st.success("No high-priority skill gaps detected for current inferred industry.")

        with sections[1]:
            st.markdown("**Strengths**")
            for item in result.strengths:
                st.markdown(f"- {item}")

            st.markdown("**Weaknesses**")
            for item in result.weaknesses:
                st.markdown(f"- {item}")

            if ai_insights:
                st.markdown("**AI Career Insights**")
                for item in ai_insights:
                    st.markdown(f"- {item}")

            st.markdown("**Experience Highlights**")
            for item in result.extracted_experience_points[:8]:
                st.markdown(f"- {item}")

            st.markdown("**Achievements Highlights**")
            for item in result.extracted_achievements[:8]:
                st.markdown(f"- {item}")

        with sections[2]:
            for idx, item in enumerate(result.suggested_improvements, start=1):
                st.markdown(f"{idx}. {item}")

        with sections[3]:
            if result.skill_gap_analysis:
                for item in result.skill_gap_analysis:
                    st.markdown(f"- {item}")
            else:
                st.markdown("- Build stronger coverage in high-demand tools for your target industry.")
                st.markdown("- Add quantified achievements aligned to role expectations.")

        with sections[4]:
            st.markdown("**Career Path Suggestions**")
            for idx, item in enumerate(result.career_path_suggestions, start=1):
                st.markdown(f"{idx}. {item}")

            st.markdown("**Recommended Certifications**")
            for idx, item in enumerate(result.recommended_certifications, start=1):
                st.markdown(f"{idx}. {item}")

        report_lines = [
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"Feedback engine: {ai_provider}",
            f"Profile strength: {profile_strength:.0f}/100",
            "",
            "Detected Skills:",
            ", ".join(result.extracted_skills) if result.extracted_skills else "None",
            "",
            "Missing Skills:",
            ", ".join(result.missing_skills) if result.missing_skills else "None",
            "",
            "Strengths:",
            *[f"- {x}" for x in result.strengths],
            "",
            "Weaknesses:",
            *[f"- {x}" for x in result.weaknesses],
            "",
            "Suggested Improvements:",
            *[f"- {x}" for x in result.suggested_improvements],
            "",
            "Career Path Suggestions:",
            *[f"- {x}" for x in result.career_path_suggestions],
            "",
            "Recommended Certifications:",
            *[f"- {x}" for x in result.recommended_certifications],
            "",
            "Industry Skill Demand Alignment:",
            *[f"- {k}: {v}%" for k, v in result.industry_skill_demand.items()],
        ]

        text_report = build_text_report("LinkedIn Profile Analysis Report", report_lines)
        pdf_report = build_pdf_report("LinkedIn Profile Analysis Report", text_report)

        d1, d2 = st.columns(2)
        d1.download_button(
            "Download Analysis Report (TXT)",
            data=text_report.encode("utf-8"),
            file_name="linkedin_profile_analysis_report.txt",
            mime="text/plain",
            use_container_width=True,
        )
        if pdf_report is not None:
            d2.download_button(
                "Download Analysis Report (PDF)",
                data=pdf_report,
                file_name="linkedin_profile_analysis_report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )
        else:
            d2.info("Install reportlab to enable PDF download.")

st.caption("Set AI provider using .env, e.g. AI_PROVIDER=openai or AI_PROVIDER=gemini with corresponding API key.")
