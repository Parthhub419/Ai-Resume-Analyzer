from dataclasses import dataclass, field


@dataclass
class SectionData:
    skills: str = ""
    education: str = ""
    experience: str = ""
    projects: str = ""
    certifications: str = ""
    summary: str = ""


@dataclass
class ScoreBreakdown:
    ats_score: float
    section_score: float
    keyword_match_score: float
    formatting_score: float
    experience_score: float


@dataclass
class AnalysisResult:
    sections: SectionData
    extracted_skills: list[str] = field(default_factory=list)
    required_skills: list[str] = field(default_factory=list)
    matched_skills: list[str] = field(default_factory=list)
    missing_skills: list[str] = field(default_factory=list)
    extracted_keywords: list[str] = field(default_factory=list)
    jd_keywords: list[str] = field(default_factory=list)
    score: ScoreBreakdown | None = None
    suggestions: list[str] = field(default_factory=list)
    weak_sentences: list[str] = field(default_factory=list)
    rewritten_sentences: list[str] = field(default_factory=list)
    job_recommendations: list[str] = field(default_factory=list)
    skill_gap_analysis: list[str] = field(default_factory=list)
    ai_provider_used: str = ""
    jd_match_notes: str = ""
