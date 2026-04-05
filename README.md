<<<<<<< HEAD
# AI Resume Analyzer

A professional full-stack Streamlit application that analyzes resumes against a job description using NLP and scoring logic.  
It extracts resume content from PDF/DOCX, identifies skills and keywords, computes ATS-style scores, highlights weak areas, and generates actionable feedback.

## Project Description

AI Resume Analyzer helps candidates quickly evaluate how well their resume matches a target job role.
The app supports single and multiple resume analysis with an interactive dashboard, skill match graphs, and downloadable feedback reports.

## Features

- Resume text extraction from **PDF** and **DOCX**
- NLP-based keyword and skill detection
- Resume vs Job Description comparison
- ATS-style resume scoring (0-100)
- Matched skills and missing skills analysis
- Matched keyword insights
- Weak section highlighting (skills/experience/education/impact)
- Resume improvement section with weak sentence rewrites
- Job recommendations based on detected skills
- Skill gap analysis insights
- Multiple resume batch analysis
- Skill match charts and summary dashboard
- Downloadable feedback report per resume (TXT + PDF)
- Temporary in-memory result storage (`session_state`)

## Technologies Used

- **Python**
- **Streamlit** (Frontend dashboard)
- **spaCy** (NLP)
- **scikit-learn** (text similarity / scoring utilities)
- **pandas** (data handling)
- **pypdf** (PDF parsing)
- **python-docx** (DOCX parsing)
- **plotly** (charts and graphs)
- **OpenAI API / Gemini API** (optional AI feedback)
- **reportlab** (PDF report generation)
- **python-dotenv** (environment variable management)

## Installation Steps

1. Clone the repository:

```bash
git clone <your-repo-url>
cd AI-Resume-Analyzer
```

2. Create a virtual environment:

```bash
python -m venv venv
```

3. Activate the environment:

Windows (PowerShell):

```powershell
.\venv\Scripts\activate
```

macOS/Linux:

```bash
source venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. (Optional but recommended) Download spaCy language model:

```bash
python -m spacy download en_core_web_sm
```

6. (Optional) Create `.env` file for AI-generated suggestions:

```env
AI_PROVIDER=openai
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

Use Gemini instead:

```env
AI_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash
```

## How To Run The Project

Start the Streamlit app:

```bash
streamlit run app.py
```

Then open the local URL shown in terminal (usually `http://localhost:8501`).

## Screenshots

Add screenshots of your app here after deployment/testing:

- `docs/screenshots/dashboard-overview.png`
- `docs/screenshots/batch-analysis.png`
- `docs/screenshots/skill-match-graph.png`
- `docs/screenshots/feedback-report-download.png`

Example markdown format:

```markdown
![Dashboard Overview](docs/screenshots/dashboard-overview.png)
![Batch Analysis](docs/screenshots/batch-analysis.png)
![Skill Match Graph](docs/screenshots/skill-match-graph.png)
```

## Project Structure

```text
AI-Resume-Analyzer/
+-- app.py
+-- analyzer.py
+-- resume_parser.py
+-- utils.py
+-- requirements.txt
+-- uploads/
+-- README.md
```
=======
# Ai-Resume-Analyzer
AI-powered Resume Analyzer that evaluates resumes using NLP to identify skills, strengths, and areas for improvement. Provides smart feedback, skill extraction, and ATS-style scoring to help users optimize their resumes for better job opportunities.
>>>>>>> 373b3149ee5c068568f4aff0158440ca5b427f15
