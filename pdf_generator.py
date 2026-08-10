import html
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak


def esc(s):
    return html.escape(s or "").replace("\n", "<br/>")


def generate_pdf(results, topic, discipline, output_dir):
    path = output_dir / f"research_paper_{datetime.now():%Y%m%d_%H%M%S}.pdf"
    doc = SimpleDocTemplate(
        str(path),
        pagesize=A4,
        rightMargin=60,
        leftMargin=60,
        topMargin=60,
        bottomMargin=60,
    )
    styles = getSampleStyleSheet()
    title = ParagraphStyle(
        "T",
        parent=styles["Title"],
        fontSize=22,
        leading=27,
        alignment=TA_CENTER,
        spaceAfter=24,
    )
    head = ParagraphStyle(
        "H",
        parent=styles["Heading1"],
        fontSize=15,
        leading=19,
        spaceBefore=14,
        spaceAfter=10,
    )
    body = ParagraphStyle(
        "B",
        parent=styles["BodyText"],
        fontSize=10.5,
        leading=15,
        alignment=TA_JUSTIFY,
        spaceAfter=8,
    )

    story = [
        Paragraph("Academic Research Paper", title),
        Paragraph(esc(topic), title),
        Paragraph(f"<b>Discipline:</b> {esc(discipline)}", body),
        Paragraph(f"<b>Date:</b> {datetime.now():%B %d, %Y}", body),
        PageBreak(),
    ]

    sections = [
        ("Abstract", "abstract"),
        ("Introduction", "introduction"),
        ("Literature Review", "literature_review"),
        ("Methodology", "methodology"),
        ("Results / Expected Results", "results"),
        ("Discussion", "discussion"),
        ("Conclusion", "conclusion"),
        ("References", "references"),
    ]
    for heading, key in sections:
        story.append(Paragraph(heading, head))
        for para in (results.get(key, "") or "").split("\n\n"):
            if para.strip():
                story.append(Paragraph(esc(para.strip()), body))
        story.append(Spacer(1, 8))

    doc.build(story)
    return path
