from __future__ import annotations

import json
import os
from typing import Any


def _safe_load_json(text: str) -> dict[str, Any]:
    try:
        return json.loads(text)
    except Exception:
        return {}


def _openai_feedback(prompt: str) -> dict[str, Any]:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        response = client.responses.create(
            model=model,
            input=prompt,
            temperature=0.2,
            max_output_tokens=1200,
        )
        return _safe_load_json(response.output_text.strip())
    except Exception:
        return {}


def _gemini_feedback(prompt: str) -> dict[str, Any]:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return {}
    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-1.5-flash"))
        response = model.generate_content(prompt)
        return _safe_load_json((response.text or "").strip())
    except Exception:
        return {}


def generate_ai_profile_feedback(
    profile_text: str,
    extracted_skills: list[str],
    missing_skills: list[str],
) -> tuple[dict[str, Any], str]:
    provider = os.getenv("AI_PROVIDER", "").strip().lower()
    if not provider:
        if os.getenv("OPENAI_API_KEY"):
            provider = "openai"
        elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            provider = "gemini"
        else:
            return {}, ""

    prompt = f"""
You are a senior LinkedIn profile coach.
Return ONLY valid JSON in this exact schema:
{{
  "career_insights": ["..."],
  "suggested_improvements": ["..."],
  "skill_gap_analysis": ["..."],
  "career_paths": ["..."],
  "recommended_certifications": ["..."],
  "industry_skill_demand_analysis": ["..."]
}}

Rules:
- Each list should have 3-8 concise items.
- Ground suggestions in the profile data and provided skills.

Detected skills: {', '.join(extracted_skills) if extracted_skills else 'None'}
Missing skills: {', '.join(missing_skills) if missing_skills else 'None'}

LinkedIn profile text:
{profile_text[:5000]}
"""

    if provider == "openai":
        return _openai_feedback(prompt), "openai"
    if provider == "gemini":
        return _gemini_feedback(prompt), "gemini"
    return {}, ""
