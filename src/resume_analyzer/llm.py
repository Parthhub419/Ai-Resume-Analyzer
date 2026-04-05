from __future__ import annotations

import json
import os


def _call_openai_json(prompt: str) -> dict:
    try:
        from openai import OpenAI

        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        response = client.responses.create(
            model=model,
            input=prompt,
            temperature=0.2,
            max_output_tokens=1000,
        )
        return json.loads(response.output_text.strip())
    except Exception:
        return {}


def _call_gemini_json(prompt: str) -> dict:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return {}
    try:
        import google.generativeai as genai

        genai.configure(api_key=api_key)
        model_name = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(prompt)
        text = (response.text or "").strip()
        return json.loads(text)
    except Exception:
        return {}


def generate_ai_enhancements(
    resume_text: str,
    job_description: str,
    missing_skills: list[str],
    ats_score: float,
) -> tuple[dict, str]:
    provider = os.getenv("AI_PROVIDER", "").strip().lower()
    if not provider:
        if os.getenv("OPENAI_API_KEY"):
            provider = "openai"
        elif os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"):
            provider = "gemini"
        else:
            return {}, ""

    prompt = f"""
You are an expert resume coach.
Return ONLY valid JSON with this exact schema:
{{
  "suggestions": ["..."],
  "rewrites": [{{"original": "...", "improved": "..."}}],
  "job_recommendations": ["..."],
  "skill_gap_analysis": ["..."]
}}

Rules:
- suggestions: max 8 concise items
- rewrites: max 5 weak sentence rewrites
- job_recommendations: max 6 realistic roles based on skills
- skill_gap_analysis: max 8 concise gap insights

ATS Score: {ats_score}
Missing skills: {", ".join(missing_skills) if missing_skills else "None"}

Job description:
{job_description[:2000]}

Resume:
{resume_text[:2500]}
"""

    if provider == "openai":
        data = _call_openai_json(prompt)
        return data, "openai"
    if provider == "gemini":
        data = _call_gemini_json(prompt)
        return data, "gemini"
    return {}, ""


def generate_ai_suggestions(
    resume_text: str,
    job_description: str,
    missing_skills: list[str],
    ats_score: float,
) -> list[str]:
    data, _ = generate_ai_enhancements(resume_text, job_description, missing_skills, ats_score)
    suggestions = data.get("suggestions", [])
    if isinstance(suggestions, list):
        return [str(item).strip() for item in suggestions if str(item).strip()]
    return []
