from __future__ import annotations

import re

from .llm import generate_ai_enhancements, generate_ai_suggestions
from .models import AnalysisResult
from .parser import detect_sections, extract_keywords, extract_keywords_from_jd, extract_skills, normalize_text
from .scoring import (
    compute_ats_score,
    compute_experience_score,
    compute_formatting_score,
    compute_keyword_match_score,
    compute_section_score,
)


ROLE_MAP = {
    "python": ["Python Developer", "Backend Developer"],
    "sql": ["Data Analyst", "Business Intelligence Analyst"],
    "machine learning": ["Machine Learning Engineer", "Data Scientist"],
    "nlp": ["NLP Engineer", "AI Engineer"],
    "react": ["Frontend Developer", "Full Stack Developer"],
    "node.js": ["Backend Developer", "Full Stack Developer"],
    "aws": ["Cloud Engineer", "DevOps Engineer"],
    "docker": ["DevOps Engineer", "Platform Engineer"],
    "tableau": ["BI Analyst", "Data Visualization Specialist"],
    "power bi": ["Power BI Developer", "BI Analyst"],
}


def build_default_suggestions(
    missing_skills: list[str],
    section_score: float,
    keyword_score: float,
    experience_score: float,
) -> list[str]:
    suggestions: list[str] = []
    if missing_skills:
        suggestions.append(
            f"Add missing JD keywords in a truthful way: {', '.join(missing_skills[:10])}."
        )
    if section_score < 80:
        suggestions.append("Use clear headings: Summary, Skills, Experience, Education, Projects.")
    if keyword_score < 60:
        suggestions.append("Align resume wording with the job description terminology and tools.")
    if experience_score < 70:
        suggestions.append("Rewrite experience bullets with action verbs and measurable impact.")
    suggestions.append("Keep formatting ATS-safe: simple layout, standard fonts, no tables/images for key content.")
    return suggestions[:6]


def detect_weak_sentences(resume_text: str) -> list[str]:
    weak: list[str] = []
    sentences = [item.strip() for item in re.split(r"(?<=[.!?])\s+|\n", resume_text) if item.strip()]
    action_words = {"built", "led", "improved", "optimized", "designed", "developed", "delivered"}
    for sentence in sentences:
        lower = sentence.lower()
        has_action = any(word in lower for word in action_words)
        has_metric = bool(re.search(r"\d+%|\d+\+|\$\d+", sentence))
        if len(sentence.split()) < 5 or (not has_action and not has_metric):
            weak.append(sentence)
    return weak[:8]


def rewrite_weak_sentences(weak_sentences: list[str]) -> list[str]:
    rewritten: list[str] = []
    for sentence in weak_sentences:
        base = sentence.rstrip(".")
        rewritten.append(f"Led initiatives to {base.lower()}, resulting in measurable business impact.")
    return rewritten[:8]


def recommend_jobs_from_skills(skills: list[str]) -> list[str]:
    recommendations: set[str] = set()
    skill_set = set(skills)
    for skill, roles in ROLE_MAP.items():
        if skill in skill_set:
            recommendations.update(roles)
    if not recommendations:
        recommendations.update(["Software Engineer", "Data Analyst", "Junior Developer"])
    return sorted(recommendations)[:8]


def build_skill_gap_analysis(matched: list[str], missing: list[str], required_skills: list[str]) -> list[str]:
    coverage = round((len(matched) / max(len(required_skills), 1)) * 100, 1)
    analysis = [
        f"Current skill coverage for this role is {coverage}%.",
        f"{len(missing)} important skill(s) are missing from your resume alignment.",
    ]
    if missing:
        analysis.append(f"Top gaps to close first: {', '.join(missing[:5])}.")
    if matched:
        analysis.append(f"Strong matching skills to emphasize: {', '.join(matched[:5])}.")
    analysis.append("Prioritize adding project bullets demonstrating missing tools in real outcomes.")
    return analysis


def analyze_resume(resume_text: str, job_description: str) -> AnalysisResult:
    clean_resume = normalize_text(resume_text)
    clean_jd = normalize_text(job_description)

    sections = detect_sections(clean_resume)
    resume_keywords = extract_keywords(clean_resume)
    jd_keywords = extract_keywords_from_jd(clean_jd)
    extracted_skills = extract_skills(clean_resume, additional_skills=jd_keywords)
    required_skills = sorted(extract_skills(clean_jd, additional_skills=jd_keywords))

    resume_skill_set = set(extracted_skills)
    required_skill_set = set(required_skills)
    matched = sorted(required_skill_set & resume_skill_set)
    missing = sorted(required_skill_set - resume_skill_set)

    section_score = compute_section_score(sections)
    keyword_score = compute_keyword_match_score(clean_resume, jd_keywords)
    formatting_score = compute_formatting_score(clean_resume)
    experience_score = compute_experience_score(sections.experience or clean_resume)
    score = compute_ats_score(section_score, keyword_score, formatting_score, experience_score)

    suggestions = build_default_suggestions(
        missing_skills=missing,
        section_score=section_score,
        keyword_score=keyword_score,
        experience_score=experience_score,
    )

    ai_suggestions = generate_ai_suggestions(
        resume_text=clean_resume,
        job_description=clean_jd,
        missing_skills=missing,
        ats_score=score.ats_score,
    )
    if ai_suggestions:
        suggestions = ai_suggestions

    weak_sentences = detect_weak_sentences(clean_resume)
    rewritten_sentences = rewrite_weak_sentences(weak_sentences)
    job_recommendations = recommend_jobs_from_skills(extracted_skills)
    skill_gap_analysis = build_skill_gap_analysis(matched, missing, required_skills)
    ai_provider_used = ""

    ai_payload, ai_provider = generate_ai_enhancements(
        resume_text=clean_resume,
        job_description=clean_jd,
        missing_skills=missing,
        ats_score=score.ats_score,
    )
    if ai_payload:
        ai_provider_used = ai_provider
        ai_suggestions_data = ai_payload.get("suggestions", [])
        if isinstance(ai_suggestions_data, list) and ai_suggestions_data:
            suggestions = [str(item).strip() for item in ai_suggestions_data if str(item).strip()]

        rewrites = ai_payload.get("rewrites", [])
        if isinstance(rewrites, list) and rewrites:
            ai_weak: list[str] = []
            ai_rewritten: list[str] = []
            for item in rewrites[:8]:
                if isinstance(item, dict):
                    original = str(item.get("original", "")).strip()
                    improved = str(item.get("improved", "")).strip()
                    if original and improved:
                        ai_weak.append(original)
                        ai_rewritten.append(improved)
            if ai_weak and ai_rewritten:
                weak_sentences = ai_weak
                rewritten_sentences = ai_rewritten

        ai_jobs = ai_payload.get("job_recommendations", [])
        if isinstance(ai_jobs, list) and ai_jobs:
            job_recommendations = [str(item).strip() for item in ai_jobs if str(item).strip()][:8]

        ai_gap = ai_payload.get("skill_gap_analysis", [])
        if isinstance(ai_gap, list) and ai_gap:
            skill_gap_analysis = [str(item).strip() for item in ai_gap if str(item).strip()][:10]

    jd_match_notes = (
        f"Matched {len(matched)} out of {max(len(required_skill_set), 1)} required skill terms "
        f"from the provided job description."
    )

    return AnalysisResult(
        sections=sections,
        extracted_skills=extracted_skills,
        required_skills=required_skills,
        matched_skills=matched,
        missing_skills=missing,
        extracted_keywords=sorted(resume_keywords),
        jd_keywords=sorted(jd_keywords),
        score=score,
        suggestions=suggestions,
        weak_sentences=weak_sentences,
        rewritten_sentences=rewritten_sentences,
        job_recommendations=job_recommendations,
        skill_gap_analysis=skill_gap_analysis,
        ai_provider_used=ai_provider_used,
        jd_match_notes=jd_match_notes,
    )
