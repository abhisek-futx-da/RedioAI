import io

import fitz
from PIL import Image

from app.config import get_settings


def render_pdf_to_page_images(pdf_bytes: bytes) -> dict[int, bytes]:
    """Rasterize each PDF page to PNG bytes (for vision models / scanned PDFs)."""
    settings = get_settings()
    dpi = settings.pdf_render_dpi
    max_side = settings.max_image_side
    scale = dpi / 72.0
    mat = fitz.Matrix(scale, scale)

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    out: dict[int, bytes] = {}
    try:
        for i in range(doc.page_count):
            page = doc.load_page(i)
            pix = page.get_pixmap(matrix=mat, alpha=False)
            png = pix.tobytes("png")
            img = Image.open(io.BytesIO(png)).convert("RGB")
            img.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="PNG", optimize=True)
            out[i] = buf.getvalue()
    finally:
        doc.close()
    return out


def extract_pdf_page_texts(pdf_bytes: bytes, max_chars_per_page: int = 800) -> dict[int, str]:
    """
    Extract the text layer from each page of a PDF.
    Returns a dict mapping page index → truncated text snippet.
    For scanned / image-only PDFs the text will be empty or near-empty.
    """
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    out: dict[int, str] = {}
    try:
        for i in range(doc.page_count):
            page = doc.load_page(i)
            text = page.get_text("text").strip()
            # Normalise whitespace and truncate
            text = " ".join(text.split())
            out[i] = text[:max_chars_per_page] if text else ""
    finally:
        doc.close()
    return out

