import io
from pathlib import Path

import pdfplumber
from docx import Document as DocxDocument


def extract_uploaded_file(uploaded_file):
    suffix = Path(uploaded_file.name).suffix.lower()
    data = uploaded_file.getvalue()

    if suffix == ".pdf":
        parts = []
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            for i, page in enumerate(pdf.pages, 1):
                text = page.extract_text() or ""
                if text.strip():
                    parts.append(f"--- PAGE {i} ---\n{text.strip()}")
        text = "\n\n".join(parts)
    elif suffix == ".docx":
        doc = DocxDocument(io.BytesIO(data))
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    elif suffix in {".txt", ".md"}:
        text = data.decode("utf-8", errors="replace")
    else:
        raise ValueError(f"Unsupported source type: {suffix}")

    if not text.strip():
        raise ValueError(f"No readable text found in {uploaded_file.name}")

    return f"===== SOURCE: {uploaded_file.name} =====\n{text.strip()}"


def combine_sources(files):
    files = files or []
    if not files:
        return ""
    return "\n\n".join(extract_uploaded_file(f) for f in files)
