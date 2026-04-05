from __future__ import annotations

import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import ScoreBreakdown, SectionData


def _safe_ratio(numerator: int, denominator: int) -> float:
    return (numerator / denominator) if denominator else 0.0


def compute_section_score(sections: SectionData) -> float:
    available = [
        bool(sections.skills.strip()),
        bool(sections.education.strip()),
        bool(sections.experience.strip()),
        bool(sections.projects.strip() or sections.certifications.strip()),
        bool(sections.summary.strip()),
    ]
    return round(100 * _safe_ratio(sum(available), len(available)), 2)


def compute_keyword_match_score(resume_text: str, jd_keywords: set[str]) -> float:
    if not jd_keywords:
        return 0.0
    normalized = resume_text.lower()
    matched = sum(1 for keyword in jd_keywords if re.search(rf"(?<!\w){re.escape(keyword)}(?!\w)", normalized))
    return round(100 * _safe_ratio(matched, len(jd_keywords)), 2)


def compute_semantic_similarity_score(resume_text: str, job_description: str) -> float:
    resume = resume_text.strip()
    jd = job_description.strip()
    if not resume or not jd:
        return 0.0
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform([resume, jd])
    score = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return round(float(score) * 100, 2)


def compute_formatting_score(resume_text: str) -> float:
    penalties = 0
    if len(resume_text) < 400:
        penalties += 20
    if re.search(r"\b(i|me|my)\b", resume_text.lower()):
        penalties += 10
    if len(re.findall(r"https?://|www\.", resume_text.lower())) > 3:
        penalties += 10
    if len(re.findall(r"[!]{2,}", resume_text)) > 0:
        penalties += 10
    return max(0.0, 100.0 - penalties)


def compute_experience_score(section_text: str) -> float:
    if not section_text.strip():
        return 20.0
    impact_signals = len(re.findall(r"\b(increased|improved|reduced|led|built|designed|delivered|optimized)\b", section_text.lower()))
    quantified_signals = len(re.findall(r"\b\d+%|\b\d+\+|\$\d+", section_text))
    raw = 40 + min(30, impact_signals * 5) + min(30, quantified_signals * 6)
    return float(min(100, raw))


def compute_ats_score(
    section_score: float,
    keyword_match_score: float,
    formatting_score: float,
    experience_score: float,
) -> ScoreBreakdown:
    ats = (
        section_score * 0.25
        + keyword_match_score * 0.35
        + formatting_score * 0.2
        + experience_score * 0.2
    )
    return ScoreBreakdown(
        ats_score=round(ats, 2),
        section_score=round(section_score, 2),
        keyword_match_score=round(keyword_match_score, 2),
        formatting_score=round(formatting_score, 2),
        experience_score=round(experience_score, 2),
    )
