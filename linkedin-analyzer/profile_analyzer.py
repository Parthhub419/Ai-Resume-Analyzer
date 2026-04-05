from __future__ import annotations

import re
from dataclasses import dataclass, field
from io import BytesIO

import spacy
from pypdf import PdfReader

COMMON_SKILLS = {
    "python", "java", "javascript", "typescript", "sql", "postgresql", "mysql", "mongodb",
    "react", "node.js", "django", "flask", "fastapi", "aws", "azure", "gcp", "docker",
    "kubernetes", "terraform", "linux", "git", "ci/cd", "tableau", "power bi", "excel",
    "machine learning", "deep learning", "nlp", "data analysis", "data visualization", "pandas",
    "numpy", "scikit-learn", "tensorflow", "pytorch", "product management", "agile", "scrum",
    "communication", "leadership", "problem solving", "stakeholder management", "rest api",
    "microservices", "salesforce", "marketing analytics", "seo", "content strategy"
}

INDUSTRY_DEMAND = {
    "Software Engineering": ["python", "java", "javascript", "react", "node.js", "docker", "kubernetes", "aws"],
    "Data & AI": ["python", "sql", "pandas", "numpy", "machine learning", "nlp", "tensorflow", "pytorch"],
    "Cloud & DevOps": ["aws", "azure", "gcp", "docker", "kubernetes", "terraform", "linux", "ci/cd"],
    "Product & Analytics": ["sql", "tableau", "power bi", "excel", "product management", "stakeholder management"],
    "Digital Marketing": ["seo", "marketing analytics", "content strategy", "excel", "communication"],
}

CERT_MAP = {
    "aws": ["AWS Certified Solutions Architect", "AWS Certified Developer"],
    "azure": ["Microsoft Azure Fundamentals (AZ-900)", "Azure Administrator Associate"],
    "gcp": ["Google Associate Cloud Engineer"],
    "kubernetes": ["Certified Kubernetes Application Developer (CKAD)", "Certified Kubernetes Administrator (CKA)"],
    "machine learning": ["Google Professional Machine Learning Engineer", "TensorFlow Developer Certificate"],
    "data analysis": ["Google Data Analytics Professional Certificate", "Microsoft Power BI Data Analyst"],
    "product management": ["AIPMM Certified Product Manager", "Product School Certification"],
    "seo": ["HubSpot SEO Certification", "Google Analytics Certification"],
}

CAREER_PATHS = {
    "backend": ["Backend Engineer", "Senior Backend Engineer", "Engineering Manager"],
    "frontend": ["Frontend Engineer", "Senior Frontend Engineer", "UI Engineering Lead"],
    "fullstack": ["Full Stack Developer", "Senior Full Stack Engineer", "Solutions Architect"],
    "data": ["Data Analyst", "Data Scientist", "ML Engineer"],
    "cloud": ["Cloud Engineer", "DevOps Engineer", "Platform Architect"],
    "product": ["Product Analyst", "Product Manager", "Senior Product Manager"],
    "marketing": ["Marketing Analyst", "Growth Marketing Manager", "Head of Growth"],
}


@dataclass
class LinkedInAnalysis:
    extracted_skills: list[str] = field(default_factory=list)
    extracted_experience_points: list[str] = field(default_factory=list)
    extracted_achievements: list[str] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    suggested_improvements: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    skill_gap_analysis: list[str] = field(default_factory=list)
    career_path_suggestions: list[str] = field(default_factory=list)
    recommended_certifications: list[str] = field(default_factory=list)
    industry_skill_demand: dict[str, float] = field(default_factory=dict)


_nlp = None


def get_nlp():
    global _nlp
    if _nlp is not None:
        return _nlp
    try:
        _nlp = spacy.load("en_core_web_sm")
    except Exception:
        _nlp = spacy.blank("en")
    return _nlp


def extract_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


def normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_profile_inputs(profile_text: str, profile_pdf_bytes: bytes | None) -> str:
    parts: list[str] = []
    if profile_text.strip():
        parts.append(profile_text.strip())
    if profile_pdf_bytes is not None:
        parts.append(extract_text_from_pdf(profile_pdf_bytes))
    return normalize_text("\n\n".join(parts))


def extract_skills(text: str) -> list[str]:
    normalized = normalize_text(text).lower()
    doc = get_nlp()(normalized)

    found: set[str] = set()
    for skill in COMMON_SKILLS:
        if re.search(rf"(?<!\w){re.escape(skill)}(?!\w)", normalized):
            found.add(skill)

    if doc.has_annotation("DEP"):
        for chunk in doc.noun_chunks:
            phrase = chunk.text.lower().strip()
            if 2 <= len(phrase.split()) <= 3 and any(word in phrase for word in ["analysis", "engineering", "management", "cloud"]):
                found.add(phrase)

    return sorted(found)


def extract_experience_points(text: str) -> list[str]:
    lines = [line.strip("-• ") for line in text.splitlines() if line.strip()]
    signals = ("experience", "worked", "led", "built", "managed", "developed", "engineer", "analyst")
    points = [line for line in lines if any(sig in line.lower() for sig in signals)]
    return points[:12]


def extract_achievements(text: str) -> list[str]:
    lines = [line.strip("-• ") for line in text.splitlines() if line.strip()]
    achievement_signals = ("increased", "improved", "reduced", "%", "award", "recognized", "launched", "grew")
    achievements = [line for line in lines if any(sig in line.lower() for sig in achievement_signals)]
    return achievements[:12]


def detect_strengths_weaknesses(text: str, skills: list[str], achievements: list[str]) -> tuple[list[str], list[str]]:
    strengths: list[str] = []
    weaknesses: list[str] = []

    if len(skills) >= 8:
        strengths.append("Strong skill breadth across multiple domains.")
    elif len(skills) >= 4:
        strengths.append("Good technical foundation with relevant skills.")
    else:
        weaknesses.append("Limited visible skill coverage. Add a dedicated skills section.")

    if achievements:
        strengths.append("Profile includes quantifiable/impactful achievements.")
    else:
        weaknesses.append("Achievements are not clearly quantified. Add metrics (%, revenue, time saved).")

    if "summary" in text.lower() or "about" in text.lower():
        strengths.append("Profile has summary/about context.")
    else:
        weaknesses.append("Add a compelling About section with domain focus and outcomes.")

    if len(text.split()) < 180:
        weaknesses.append("Profile content is short. Expand experience and project impact details.")

    return strengths, weaknesses


def suggest_improvements(strengths: list[str], weaknesses: list[str], missing_skills: list[str]) -> list[str]:
    suggestions: list[str] = []
    if weaknesses:
        suggestions.extend(weaknesses[:4])
    if missing_skills:
        suggestions.append(f"Add these high-demand missing skills where relevant: {', '.join(missing_skills[:6])}.")
    suggestions.append("Use action-oriented bullets and emphasize business outcomes.")
    suggestions.append("Add featured projects/case studies aligned with target roles.")
    return suggestions[:8]


def infer_primary_industry(skills: list[str]) -> str:
    best_name = "Software Engineering"
    best_score = -1
    skill_set = set(skills)
    for industry, demand_skills in INDUSTRY_DEMAND.items():
        score = len(skill_set.intersection(demand_skills))
        if score > best_score:
            best_score = score
            best_name = industry
    return best_name


def compute_missing_skills(skills: list[str], industry: str) -> list[str]:
    demand = set(INDUSTRY_DEMAND.get(industry, []))
    current = set(skills)
    return sorted(demand - current)


def build_career_paths(skills: list[str]) -> list[str]:
    skill_set = set(skills)
    if {"react", "javascript"}.intersection(skill_set) and {"node.js", "python", "java"}.intersection(skill_set):
        return CAREER_PATHS["fullstack"]
    if {"python", "sql", "machine learning", "data analysis"}.intersection(skill_set):
        return CAREER_PATHS["data"]
    if {"aws", "azure", "gcp", "kubernetes", "docker"}.intersection(skill_set):
        return CAREER_PATHS["cloud"]
    if {"product management", "stakeholder management"}.intersection(skill_set):
        return CAREER_PATHS["product"]
    if {"seo", "marketing analytics", "content strategy"}.intersection(skill_set):
        return CAREER_PATHS["marketing"]
    if {"react", "javascript", "typescript"}.intersection(skill_set):
        return CAREER_PATHS["frontend"]
    return CAREER_PATHS["backend"]


def recommended_certifications(skills: list[str], missing_skills: list[str]) -> list[str]:
    certs: set[str] = set()
    for skill in set(skills + missing_skills):
        if skill in CERT_MAP:
            certs.update(CERT_MAP[skill])
    if not certs:
        certs.update(
            [
                "Google Data Analytics Professional Certificate",
                "AWS Certified Cloud Practitioner",
                "Scrum Fundamentals Certified",
            ]
        )
    return sorted(certs)[:8]


def industry_demand_alignment(skills: list[str]) -> dict[str, float]:
    alignment: dict[str, float] = {}
    skill_set = set(skills)
    for industry, demand_skills in INDUSTRY_DEMAND.items():
        coverage = 100 * (len(skill_set.intersection(demand_skills)) / max(len(demand_skills), 1))
        alignment[industry] = round(coverage, 1)
    return alignment


def build_skill_gap_analysis(
    skills: list[str],
    missing_skills: list[str],
    industry_alignment: dict[str, float],
) -> list[str]:
    top_industry = max(industry_alignment, key=industry_alignment.get) if industry_alignment else "General"
    coverage = industry_alignment.get(top_industry, 0.0) if industry_alignment else 0.0
    insights = [
        f"Best-fit industry currently appears to be {top_industry} with {coverage}% alignment.",
        f"You are missing {len(missing_skills)} key skill(s) for stronger competitiveness.",
    ]
    if missing_skills:
        insights.append(f"Priority skills to add: {', '.join(missing_skills[:5])}.")
    if skills:
        insights.append(f"Current strengths to position better: {', '.join(skills[:5])}.")
    insights.append("Close gaps via project-based proof: portfolio, case studies, and quantified outcomes.")
    return insights


def analyze_linkedin_profile(profile_text: str, profile_pdf_bytes: bytes | None = None) -> LinkedInAnalysis:
    merged_text = extract_profile_inputs(profile_text, profile_pdf_bytes)
    skills = extract_skills(merged_text)
    experience_points = extract_experience_points(merged_text)
    achievements = extract_achievements(merged_text)

    strengths, weaknesses = detect_strengths_weaknesses(merged_text, skills, achievements)
    industry = infer_primary_industry(skills)
    missing_skills = compute_missing_skills(skills, industry)
    suggestions = suggest_improvements(strengths, weaknesses, missing_skills)
    industry_alignment = industry_demand_alignment(skills)

    return LinkedInAnalysis(
        extracted_skills=skills,
        extracted_experience_points=experience_points,
        extracted_achievements=achievements,
        strengths=strengths,
        weaknesses=weaknesses,
        suggested_improvements=suggestions,
        missing_skills=missing_skills,
        skill_gap_analysis=build_skill_gap_analysis(skills, missing_skills, industry_alignment),
        career_path_suggestions=build_career_paths(skills),
        recommended_certifications=recommended_certifications(skills, missing_skills),
        industry_skill_demand=industry_alignment,
    )
