from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_document_text(uploaded_file):
    extension = Path(uploaded_file.name).suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(uploaded_file)
        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension == ".docx":
        document = Document(uploaded_file)
        text = "\n".join(
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        )

    elif extension == ".txt":
        raw_text = uploaded_file.read()

        try:
            text = raw_text.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw_text.decode("latin-1")

    else:
        raise ValueError(
            "Unsupported file type. Upload PDF, DOCX, or TXT."
        )

    if not text.strip():
        raise ValueError(
            "No readable text was found in this document."
        )

    return text.strip()
