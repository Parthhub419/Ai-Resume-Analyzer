from __future__ import annotations

from io import BytesIO
from pathlib import Path


UPLOAD_DIR = Path("uploads")


def ensure_upload_dir() -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    return UPLOAD_DIR


def save_uploaded_pdf(uploaded_file) -> Path:
    upload_dir = ensure_upload_dir()
    destination = upload_dir / uploaded_file.name
    destination.write_bytes(uploaded_file.getvalue())
    return destination


def build_text_report(report_title: str, lines: list[str]) -> str:
    return "\n".join([report_title, "=" * len(report_title), "", *lines])


def build_pdf_report(report_title: str, report_text: str) -> bytes | None:
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.pdfgen import canvas
    except Exception:
        return None

    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=LETTER)
    width, height = LETTER

    y = height - 40
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y, report_title[:100])
    y -= 24

    c.setFont("Helvetica", 10)
    for raw_line in report_text.splitlines():
        line = raw_line if raw_line.strip() else " "
        chunks = [line[i : i + 108] for i in range(0, len(line), 108)]
        for chunk in chunks:
            if y < 40:
                c.showPage()
                c.setFont("Helvetica", 10)
                y = height - 40
            c.drawString(40, y, chunk)
            y -= 14

    c.save()
    buf.seek(0)
    return buf.read()
