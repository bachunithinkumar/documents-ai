"""PDF extraction and page-aware text chunking."""
import re
from pathlib import Path
import fitz
from config import CHUNK_SIZE, CHUNK_OVERLAP


def split_text(text, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    """Clean text and split it into overlapping chunks."""
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    chunks = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        if end < len(text):
            boundary = text.rfind(". ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary + 1
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = max(start + 1, end - overlap)
    return chunks


def extract_pdf(raw_bytes):
    """Return page text for a PDF supplied as bytes."""
    with fitz.open(stream=raw_bytes, filetype="pdf") as pdf:
        return [page.get_text(sort=True) for page in pdf]


def make_page_chunks(pages):
    """Create chunks while preserving each chunk's original page number."""
    chunks = []
    for page_number, page_text in enumerate(pages, start=1):
        chunks.extend({"page": page_number, "text": part} for part in split_text(page_text))
    return chunks


def safe_filename(filename):
    """Keep only the basename supplied by the browser."""
    return Path(filename).name
