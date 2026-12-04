
from io import BytesIO
from pathlib import Path

from fastapi import UploadFile
from pypdf import PdfReader


async def extract_text_from_file(file: UploadFile) -> str:
    filename = file.filename or ""
    extension = Path(filename).suffix.lower()

    if extension not in [".txt", ".pdf"]:
        raise ValueError("Only .txt and .pdf files are supported")

    content = await file.read()

    if not content:
        raise ValueError("Uploaded file is empty")

    if extension == ".txt":
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            raise ValueError("TXT file must use UTF-8 encoding")

    else:
        try:
            pdf = PdfReader(BytesIO(content))
            text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )
        except Exception:
            raise ValueError("Unable to read the PDF file")

    text = text.strip()

    if len(text) < 100:
        raise ValueError("Extracted text must contain at least 100 characters")

    return text
