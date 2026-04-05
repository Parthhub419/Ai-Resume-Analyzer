from src.resume_analyzer.models import SectionData
from src.resume_analyzer.scoring import (
    compute_ats_score,
    compute_experience_score,
    compute_formatting_score,
    compute_keyword_match_score,
    compute_semantic_similarity_score,
    compute_section_score,
)


def test_section_score():
    sections = SectionData(
        skills="Python, SQL",
        education="B.Tech",
        experience="Built APIs",
        projects="Resume parser",
        certifications="AWS CCP",
        summary="Software engineer",
    )
    assert compute_section_score(sections) == 100.0


def test_keyword_match_score():
    resume = "Python SQL AWS Docker"
    keywords = {"python", "docker", "kubernetes"}
    assert compute_keyword_match_score(resume, keywords) == 66.67


def test_formatting_and_experience_and_ats():
    resume = "Led migration project and increased response time by 40% using Python and Docker."
    formatting = compute_formatting_score(resume)
    experience = compute_experience_score(resume)
    score = compute_ats_score(80, 70, formatting, experience)
    assert formatting >= 80
    assert experience >= 50
    assert score.ats_score > 0


def test_semantic_similarity_score():
    score = compute_semantic_similarity_score(
        "Python developer with SQL and Docker experience",
        "Looking for Python engineer with SQL skills",
    )
    assert score > 0
