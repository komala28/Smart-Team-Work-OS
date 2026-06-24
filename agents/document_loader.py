import os
from pathlib import Path

import PyPDF2
import docx
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def allowed_file(filename):
    return (
        "." in filename
        and Path(filename).suffix.lower() in ALLOWED_EXTENSIONS
    )


def extract_text_from_file(path):
    file_path = Path(path)
    suffix = file_path.suffix.lower()

    if suffix == ".pdf":
        text = []
        with open(file_path, "rb") as pdf_file:
            reader = PyPDF2.PdfReader(pdf_file)
            for page in reader.pages:
                text.append(page.extract_text() or "")
        return "\n\n".join(text).strip()

    if suffix == ".docx":
        document = docx.Document(file_path)
        paragraphs = [paragraph.text for paragraph in document.paragraphs]
        return "\n\n".join(paragraphs).strip()

    if suffix == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as text_file:
            return text_file.read().strip()

    raise RuntimeError("Unsupported file type. Upload PDF, DOCX, or TXT files.")


def save_uploaded_file(uploaded_file, upload_dir):
    filename = secure_filename(uploaded_file.filename)
    if not filename or not allowed_file(filename):
        raise RuntimeError("Unsupported file type. Upload PDF, DOCX, or TXT files.")

    upload_path = Path(upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)

    destination = upload_path / filename
    uploaded_file.save(destination)

    return str(destination)


def load_uploaded_documents(upload_dir):
    documents = []
    upload_path = Path(upload_dir)
    if not upload_path.exists():
        return documents

    for file_path in sorted(upload_path.iterdir()):
        if file_path.suffix.lower() in ALLOWED_EXTENSIONS:
            try:
                text = extract_text_from_file(file_path)
                documents.append((file_path.name, text))
            except Exception:
                continue

    return documents
