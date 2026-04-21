from typing import Union

from app.llm_utils import text_json_prompt, vision_json_prompt
from app.pdf_ops import extract_pdf_page_texts, render_pdf_to_page_images
from app.state import DOC_TYPES, ClaimState


SEGREGATOR_SYSTEM = """You are an expert medical insurance document classifier.
You will receive a description of one or more PDF pages (either as text content or images).
Return ONLY a JSON object mapping each page index (as string keys) to exactly one document type.
Valid types: claim_forms, cheque_or_bank_details, identity_document, itemized_bill, discharge_summary,
prescription, investigation_report, cash_receipt, other.
Use "other" when unsure."""


def _normalize_page_key(k: Union[str, int]) -> int:
    if isinstance(k, int):
        return k
    return int(str(k).strip())


def _normalize_label(v: str) -> str:
    v = (v or "").strip().lower()
    if v in DOC_TYPES:
        return v
    return "other"


def _classify_text_chunk(page_texts: dict[int, str]) -> dict[int, str]:
    """Classify pages using extracted text (works with any LLM — no vision needed)."""
    lines = []
    for page_idx, text in sorted(page_texts.items()):
        snippet = text[:500] if text else "(no text — possibly a scanned/image page)"
        lines.append(f"--- Page {page_idx} ---\n{snippet}")
    user_text = (
        "Classify each page below into one document type. "
        "Return ONLY a JSON object like {\"0\": \"claim_forms\", \"1\": \"identity_document\", ...}\n\n"
        + "\n\n".join(lines)
    )
    raw = text_json_prompt(
        system_prompt=SEGREGATOR_SYSTEM,
        user_text=user_text,
    )
    out: dict[int, str] = {}
    for k, v in raw.items():
        try:
            pk = _normalize_page_key(k)
        except (TypeError, ValueError):
            continue
        if pk in page_texts:
            out[pk] = _normalize_label(str(v))
    for i in page_texts:
        out.setdefault(i, "other")
    return out


def _classify_vision_chunk(page_indices: list[int], images: list[bytes]) -> dict[int, str]:
    """Classify pages using vision (for scanned/image-only PDFs)."""
    lines = [f"Page index {i} is image #{idx + 1} in this batch." for idx, i in enumerate(page_indices)]
    user_text = "\n".join(lines) + "\nClassify every page in this batch. Return ONLY JSON."
    raw = vision_json_prompt(
        system_prompt=SEGREGATOR_SYSTEM,
        user_text=user_text,
        images=images,
    )
    out: dict[int, str] = {}
    for k, v in raw.items():
        try:
            pk = _normalize_page_key(k)
        except (TypeError, ValueError):
            continue
        if pk in page_indices:
            out[pk] = _normalize_label(str(v))
    for i in page_indices:
        out.setdefault(i, "other")
    return out


def segregator_node(state: ClaimState) -> dict:
    """
    Segregate PDF pages using text extraction first (works with any LLM).
    Falls back to vision classification for pages with no extractable text
    (i.e. scanned / image-only PDFs).
    """
    pdf_bytes = state.get("pdf_bytes")
    if not pdf_bytes:
        return {
            "classifications": {},
            "errors": (state.get("errors") or []) + ["segregator: missing pdf_bytes"],
        }

    # ── Step 1: Extract text from each page ──────────────────────────────────
    try:
        page_texts = extract_pdf_page_texts(pdf_bytes)
    except Exception as e:
        return {
            "classifications": {},
            "errors": (state.get("errors") or []) + [f"segregator: text extract failed: {e}"],
        }

    # ── Step 2: Rasterize pages for vision fallback ───────────────────────────
    page_images: dict[int, bytes] = dict(state.get("page_images") or {})
    if not page_images:
        try:
            page_images = render_pdf_to_page_images(pdf_bytes)
        except Exception as e:
            return {
                "classifications": {},
                "errors": (state.get("errors") or []) + [f"segregator: rasterize failed: {e}"],
            }

    sorted_pages = sorted(page_images.keys())
    merged: dict[int, str] = {}

    # ── Step 3: Split pages into text-rich vs scanned ─────────────────────────
    # A page is "text-rich" if it has more than 30 chars of extractable text
    text_pages = {p: page_texts.get(p, "") for p in sorted_pages if len(page_texts.get(p, "")) > 30}
    scan_pages = [p for p in sorted_pages if p not in text_pages]

    try:
        # Classify text-rich pages — batch all at once (fast, no vision quota)
        if text_pages:
            part = _classify_text_chunk(text_pages)
            merged.update(part)

        # Classify scanned pages — use vision in batches of 6
        if scan_pages:
            batch_size = 6
            for start in range(0, len(scan_pages), batch_size):
                chunk_pages = scan_pages[start: start + batch_size]
                imgs = [page_images[p] for p in chunk_pages]
                part = _classify_vision_chunk(chunk_pages, imgs)
                merged.update(part)

        # Ensure every page has a label
        for p in sorted_pages:
            merged.setdefault(p, "other")

        return {"page_images": page_images, "classifications": merged}

    except Exception as e:
        errs = (state.get("errors") or []) + [f"segregator: {e}"]
        return {
            "page_images": page_images,
            "classifications": {p: "other" for p in sorted_pages},
            "errors": errs,
        }
