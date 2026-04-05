from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from resume_analyzer.extractor import extract_resume_text, extract_text_from_docx, extract_text_from_pdf
from resume_analyzer.parser import detect_sections, extract_keywords, extract_keywords_from_jd, extract_skills

__all__ = [
    "extract_resume_text",
    "extract_text_from_docx",
    "extract_text_from_pdf",
    "detect_sections",
    "extract_keywords",
    "extract_keywords_from_jd",
    "extract_skills",
]
