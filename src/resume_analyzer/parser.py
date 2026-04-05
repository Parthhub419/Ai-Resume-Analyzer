from __future__ import annotations

import re

import spacy

from .models import SectionData

COMMON_SKILLS = {
    "python",
    "java",
    "javascript",
    "typescript",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "react",
    "node.js",
    "node",
    "django",
    "flask",
    "fastapi",
    "streamlit",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "git",
    "github",
    "ci/cd",
    "tensorflow",
    "pytorch",
    "scikit-learn",
    "machine learning",
    "deep learning",
    "nlp",
    "data analysis",
    "data visualization",
    "pandas",
    "numpy",
    "excel",
    "power bi",
    "tableau",
    "rest api",
    "microservices",
    "linux",
    "agile",
    "scrum",
    "communication",
    "problem solving",
    "leadership",
}

SECTION_ALIASES = {
    "skills": ["skills", "technical skills", "core skills", "competencies"],
    "education": ["education", "academic background", "academics"],
    "experience": ["experience", "work experience", "professional experience", "employment history"],
    "projects": ["projects", "personal projects", "key projects"],
    "certifications": ["certifications", "certificates", "licenses"],
    "summary": ["summary", "profile", "professional summary", "objective"],
}

_NLP = None


def normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def get_nlp():
    global _NLP
    if _NLP is not None:
        return _NLP
    try:
        _NLP = spacy.load("en_core_web_sm")
    except Exception:
        _NLP = spacy.blank("en")
    return _NLP


def _find_heading_positions(text: str) -> list[tuple[int, str]]:
    positions: list[tuple[int, str]] = []
    for section, aliases in SECTION_ALIASES.items():
        for alias in aliases:
            pattern = rf"(?im)^(?:\s*){re.escape(alias)}(?:\s*:?|\s*\|.*?)$"
            for match in re.finditer(pattern, text):
                positions.append((match.start(), section))
    positions.sort(key=lambda item: item[0])
    return positions


def detect_sections(text: str) -> SectionData:
    normalized = normalize_text(text)
    positions = _find_heading_positions(normalized)
    if not positions:
        return SectionData(summary=normalized[:1000], experience=normalized)

    content: dict[str, str] = {key: "" for key in SECTION_ALIASES}
    for idx, (start, section) in enumerate(positions):
        section_start = normalized.find("\n", start)
        if section_start == -1:
            continue
        section_start += 1
        end = positions[idx + 1][0] if idx + 1 < len(positions) else len(normalized)
        snippet = normalized[section_start:end].strip()
        if snippet:
            content[section] = f"{content[section]}\n{snippet}".strip()

    return SectionData(
        skills=content["skills"],
        education=content["education"],
        experience=content["experience"],
        projects=content["projects"],
        certifications=content["certifications"],
        summary=content["summary"],
    )


def extract_skills(text: str, additional_skills: set[str] | None = None) -> list[str]:
    normalized = normalize_text(text).lower()
    doc = get_nlp()(normalized)
    skill_bank = set(COMMON_SKILLS)
    if additional_skills:
        skill_bank.update(skill.lower().strip() for skill in additional_skills if skill.strip())

    found: set[str] = set()
    for skill in skill_bank:
        pattern = rf"(?<!\w){re.escape(skill)}(?!\w)"
        if re.search(pattern, normalized):
            found.add(skill)

    # Capture likely technical noun phrases from NLP for broader matching.
    noun_phrases: set[str] = set()
    if doc.has_annotation("DEP"):
        for chunk in doc.noun_chunks:
            phrase = chunk.text.strip().lower()
            if 2 <= len(phrase.split()) <= 3 and len(phrase) > 3:
                noun_phrases.add(phrase)
    else:
        for token in doc:
            if token.is_alpha and not token.is_stop and len(token.text) > 3:
                noun_phrases.add(token.text.lower())

    for phrase in noun_phrases:
        if phrase in skill_bank or any(phrase in skill for skill in skill_bank):
            found.add(phrase)

    return sorted(found)


def extract_keywords(text: str) -> set[str]:
    normalized_text = normalize_text(text).lower()
    doc = get_nlp()(normalized_text)
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+.#/-]{1,}", normalized_text)
    stop_words = {
        "with",
        "that",
        "from",
        "have",
        "will",
        "this",
        "your",
        "years",
        "work",
        "role",
        "team",
        "ability",
        "experience",
        "strong",
        "good",
        "and",
        "the",
        "for",
        "you",
        "resume",
        "candidate",
        "requirements",
        "required",
        "preferred",
        "including",
        "need",
        "needs",
        "skill",
        "skills",
        "must",
        "plus",
    }
    important = {token for token in tokens if len(token) > 2 and token not in stop_words}

    # Add POS-filtered terms from spaCy for stronger keyword extraction.
    for token in doc:
        if token.is_stop or token.is_punct or token.is_space:
            continue
        if token.pos_ in {"NOUN", "PROPN", "ADJ"} and len(token.text) > 2:
            important.add(token.lemma_.lower().strip())

    return important


def extract_keywords_from_jd(job_description: str) -> set[str]:
    return extract_keywords(job_description)
