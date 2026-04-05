from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

ACTION_VERBS = [
    "Led", "Built", "Developed", "Optimized", "Delivered", "Designed", "Implemented",
    "Improved", "Automated", "Launched", "Streamlined", "Orchestrated"
]

KEYWORDS_BANK = {
    "python", "sql", "aws", "azure", "gcp", "docker", "kubernetes", "react", "node.js",
    "machine learning", "data analysis", "pandas", "numpy", "tableau", "power bi", "fastapi",
    "django", "flask", "microservices", "rest api", "agile", "scrum", "ci/cd", "git"
}


@dataclass
class ImprovementResult:
    original_text: str
    improved_text: str
    weak_sentences: list[str] = field(default_factory=list)
    rewritten_sentences: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)
    action_verb_suggestions: list[str] = field(default_factory=list)
    ats_optimization_suggestions: list[str] = field(default_factory=list)
    keyword_enhancement: list[str] = field(default_factory=list)
    resume_score: float = 0.0
    ai_provider_used: str = ""


def normalize_text(text: str) -> str:
    text = text.replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_sentences(text: str) -> list[str]:
    chunks = re.split(r"(?<=[.!?])\s+|\n", text)
    return [c.strip() for c in chunks if c.strip()]


def detect_weak_sentences(text: str) -> list[str]:
    weak: list[str] = []
    sentences = split_sentences(text)
    weak_patterns = ("responsible for", "worked on", "helped with", "did", "involved in")

    for s in sentences:
        sl = s.lower()
        has_metric = bool(re.search(r"\d+%|\d+\+|\$\d+", s))
        has_action = any(v.lower() in sl for v in ["led", "built", "developed", "improved", "optimized", "designed", "launched"])

        if len(s.split()) < 6:
            weak.append(s)
            continue
        if any(p in sl for p in weak_patterns) and not has_metric:
            weak.append(s)
            continue
        if not has_action and not has_metric and len(s.split()) < 13:
            weak.append(s)

    return weak[:12]


def rule_based_rewrite(sentence: str) -> str:
    s = sentence.strip().rstrip(".")
    s = re.sub(r"(?i)\bresponsible for\b", "Led", s)
    s = re.sub(r"(?i)\bworked on\b", "Developed", s)
    s = re.sub(r"(?i)\bhelped with\b", "Contributed to", s)
    if not re.match(r"^(Led|Built|Developed|Implemented|Optimized|Designed|Delivered)", s):
        s = f"Led initiatives to {s.lower()}"
    if not re.search(r"\d+%|\d+\+|\$\d+", s):
        s += ", improving measurable business outcomes"
    return s + "."


def compute_resume_score(text: str, weak_sentences: list[str]) -> float:
    score = 50.0
    length = len(text.split())
    if length > 250:
        score += 10
    if length > 450:
        score += 5

    action_hits = len(re.findall(r"\b(led|built|developed|optimized|implemented|designed|delivered|improved)\b", text.lower()))
    metric_hits = len(re.findall(r"\d+%|\d+\+|\$\d+", text))
    score += min(15, action_hits * 1.5)
    score += min(15, metric_hits * 2.5)
    score -= min(25, len(weak_sentences) * 2)
    return round(max(0.0, min(100.0, score)), 1)


def build_ats_suggestions(text: str, weak_sentences: list[str]) -> list[str]:
    suggestions: list[str] = []
    lower = text.lower()
    if "skills" not in lower:
        suggestions.append("Add a dedicated Skills section with relevant tools and technologies.")
    if "experience" not in lower:
        suggestions.append("Add a clear Experience section with role-wise bullet points.")
    if len(weak_sentences) > 4:
        suggestions.append("Replace generic statements with impact-driven bullets and quantifiable results.")
    if len(text.split()) < 220:
        suggestions.append("Expand resume content with projects, outcomes, and role-specific achievements.")
    suggestions.append("Use ATS-friendly formatting: simple headings, no complex tables for core content.")
    return suggestions[:6]


def keyword_enhancement(text: str) -> list[str]:
    lower = text.lower()
    missing = [k for k in sorted(KEYWORDS_BANK) if k not in lower]
    return missing[:10]


def _call_openai(payload_prompt: str) -> dict:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        resp = client.responses.create(
            model=model,
            input=payload_prompt,
            temperature=0.2,
            max_output_tokens=1200,
        )
        return json.loads(resp.output_text.strip())
    except Exception:
        return {}


def _call_gemini(payload_prompt: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return {}
    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
        resp = model.generate_content(payload_prompt)
        return json.loads((resp.text or "").strip())
    except Exception:
        return {}


def ai_rewrite_resume(text: str, weak_sentences: list[str]) -> tuple[list[str], list[str], list[str], str]:
    provider = os.getenv("AI_PROVIDER", "").strip().lower()
    if not provider:
        if os.getenv("OPENAI_API_KEY"):
            provider = "openai"
        elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            provider = "gemini"
        else:
            return [], [], [], ""

    prompt = f"""
You are an expert resume writer.
Return ONLY valid JSON:
{{
  "rewrites": [{{"original":"...","improved":"..."}}],
  "suggestions": ["..."],
  "action_verbs": ["..."]
}}

Rewrite weak sentences into concise, professional, impact-oriented resume bullets.

Weak sentences:
{chr(10).join('- ' + s for s in weak_sentences[:10])}

Resume text:
{text[:6000]}
"""

    data = _call_openai(prompt) if provider == "openai" else _call_gemini(prompt)
    if not data:
        return [], [], [], ""

    rewrites_raw = data.get("rewrites", [])
    rewritten = []
    originals = []
    if isinstance(rewrites_raw, list):
        for item in rewrites_raw[:12]:
            if isinstance(item, dict):
                o = str(item.get("original", "")).strip()
                i = str(item.get("improved", "")).strip()
                if o and i:
                    originals.append(o)
                    rewritten.append(i)

    suggestions = [str(x).strip() for x in data.get("suggestions", []) if str(x).strip()][:10] if isinstance(data.get("suggestions", []), list) else []
    verbs = [str(x).strip() for x in data.get("action_verbs", []) if str(x).strip()][:12] if isinstance(data.get("action_verbs", []), list) else []
    return originals, rewritten, suggestions, provider


def build_improved_text(original_text: str, weak: list[str], rewrites: list[str]) -> str:
    improved = original_text
    for old, new in zip(weak, rewrites):
        improved = improved.replace(old, new)
    return improved


def improve_resume(text: str) -> ImprovementResult:
    clean = normalize_text(text)
    weak = detect_weak_sentences(clean)

    ai_weak, ai_rewrites, ai_suggestions, provider = ai_rewrite_resume(clean, weak)

    if ai_rewrites:
        weak_for_output = ai_weak if ai_weak else weak[: len(ai_rewrites)]
        rewrites = ai_rewrites
        suggestions = ai_suggestions
        ai_single_words = [v for v in ai_suggestions if len(v.split()) == 1][:4]
        action_verbs = list(dict.fromkeys([*ACTION_VERBS[:6], *ai_single_words]))
    else:
        weak_for_output = weak
        rewrites = [rule_based_rewrite(s) for s in weak]
        suggestions = [
            "Start bullets with strong action verbs and include measurable impact.",
            "Tailor skills and projects to your target role keywords.",
            "Replace generic statements with specific outcomes and ownership.",
        ]
        action_verbs = ACTION_VERBS

    improved_text = build_improved_text(clean, weak_for_output, rewrites)
    ats_suggestions = build_ats_suggestions(clean, weak_for_output)
    missing_keywords = keyword_enhancement(clean)
    score = compute_resume_score(clean, weak_for_output)

    return ImprovementResult(
        original_text=clean,
        improved_text=improved_text,
        weak_sentences=weak_for_output,
        rewritten_sentences=rewrites,
        suggestions=suggestions,
        action_verb_suggestions=action_verbs,
        ats_optimization_suggestions=ats_suggestions,
        keyword_enhancement=missing_keywords,
        resume_score=score,
        ai_provider_used=provider,
    )
