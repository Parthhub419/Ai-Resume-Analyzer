from __future__ import annotations

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from resume_analyzer.analysis import analyze_resume
from resume_analyzer.models import AnalysisResult, ScoreBreakdown, SectionData

__all__ = [
    "analyze_resume",
    "AnalysisResult",
    "ScoreBreakdown",
    "SectionData",
]
