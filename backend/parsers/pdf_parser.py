import io
import re
from pathlib import Path
from typing import Union
from pypdf import PdfReader


def clean_extracted_text(text: str) -> str:
    """Normalize whitespace and remove non-printable characters while preserving structure."""
    if not text:
        return ""
    # Normalize multiple newlines and carriage returns
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    # Replace non-breaking spaces and irregular whitespace
    text = re.sub(r"[\u200b\u200e\u200f\xa0]", " ", text)
    # Remove control characters except newlines and tabs
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", text)
    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_text_from_pdf(file_source: Union[str, Path, bytes, io.BytesIO]) -> str:
    """Extract text from a PDF file path or byte stream."""
    try:
        if isinstance(file_source, bytes):
            reader = PdfReader(io.BytesIO(file_source))
        elif isinstance(file_source, io.BytesIO):
            reader = PdfReader(file_source)
        else:
            reader = PdfReader(str(file_source))

        extracted_pages = []
        for idx, page in enumerate(reader.pages):
            page_text = page.extract_text() or ""
            if page_text.strip():
                extracted_pages.append(page_text.strip())

        full_text = "\n\n".join(extracted_pages)
        return clean_extracted_text(full_text)
    except Exception as e:
        raise ValueError(f"Failed to parse PDF document: {str(e)}")


def extract_text_from_txt(file_source: Union[str, Path, bytes, io.BytesIO]) -> str:
    """Extract text from a plain text file path or bytes with multiple encoding fallbacks."""
    try:
        if isinstance(file_source, (bytes, io.BytesIO)):
            raw_bytes = file_source if isinstance(file_source, bytes) else file_source.read()
            for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
                try:
                    return clean_extracted_text(raw_bytes.decode(encoding))
                except UnicodeDecodeError:
                    continue
            return clean_extracted_text(raw_bytes.decode("utf-8", errors="ignore"))
        else:
            path = Path(file_source)
            for encoding in ("utf-8", "utf-8-sig", "latin-1", "cp1252"):
                try:
                    return clean_extracted_text(path.read_text(encoding=encoding))
                except UnicodeDecodeError:
                    continue
            return clean_extracted_text(path.read_text(encoding="utf-8", errors="ignore"))
    except Exception as e:
        raise ValueError(f"Failed to parse text document: {str(e)}")


def extract_text(file_source: Union[str, Path, bytes, io.BytesIO], filename: str = "") -> str:
    """Auto-detect file type by filename or magic header and extract text."""
    lower_name = filename.lower()
    if lower_name.endswith(".pdf"):
        return extract_text_from_pdf(file_source)
    elif lower_name.endswith((".txt", ".md", ".json", ".csv")):
        return extract_text_from_txt(file_source)
    
    # If filename is unknown or no extension, check PDF magic header (%PDF)
    if isinstance(file_source, bytes) and file_source.startswith(b"%PDF"):
        return extract_text_from_pdf(file_source)
    elif isinstance(file_source, (str, Path)) and str(file_source).lower().endswith(".pdf"):
        return extract_text_from_pdf(file_source)
    
    # Default to text
    return extract_text_from_txt(file_source)
