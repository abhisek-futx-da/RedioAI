from app.llm_utils import text_json_prompt, vision_json_prompt
from app.pdf_ops import extract_pdf_page_texts
from app.state import ClaimState


DISCHARGE_SYSTEM = """You are a discharge summary extraction agent.
Extract structured fields from discharge summary page content (text or images).
Return ONLY JSON with keys:
diagnoses (array of strings), admission_date, discharge_date, attending_physician, department,
hospital_name, procedures (array of strings), raw_notes.
Use ISO date strings when possible; otherwise copy visible text. Use null for missing values."""


def discharge_agent_node(state: ClaimState) -> dict:
    page_images = state.get("page_images") or {}
    classifications = state.get("classifications") or {}
    target_pages = sorted(p for p, t in classifications.items() if t == "discharge_summary")
    if not target_pages:
        return {
            "discharge_extraction": {
                "pages_processed": [],
                "data": {},
                "note": "No pages classified as discharge_summary.",
            }
        }

    # Try text-based extraction first
    pdf_bytes = state.get("pdf_bytes")
    page_texts: dict[int, str] = {}
    if pdf_bytes:
        try:
            all_texts = extract_pdf_page_texts(pdf_bytes)
            page_texts = {p: all_texts.get(p, "") for p in target_pages}
        except Exception:
            pass

    text_rich_pages = {p: t for p, t in page_texts.items() if len(t) > 30}

    user_text_base = (
        "These pages are classified as discharge_summary with 0-based indices: "
        + ", ".join(str(p) for p in target_pages)
        + ". Extract discharge summary fields."
    )

    try:
        if text_rich_pages:
            content_lines = [f"--- Page {p} ---\n{t}" for p, t in sorted(text_rich_pages.items())]
            user_text = user_text_base + "\n\nPage content:\n" + "\n\n".join(content_lines)
            data = text_json_prompt(system_prompt=DISCHARGE_SYSTEM, user_text=user_text)
        else:
            images = [page_images[p] for p in target_pages if p in page_images]
            data = vision_json_prompt(system_prompt=DISCHARGE_SYSTEM, user_text=user_text_base, images=images)

        return {
            "discharge_extraction": {
                "pages_processed": target_pages,
                "data": data,
            }
        }
    except Exception as e:
        errs = (state.get("errors") or []) + [f"discharge_agent: {e}"]
        return {
            "discharge_extraction": {
                "pages_processed": target_pages,
                "data": {},
                "error": str(e),
            },
            "errors": errs,
        }
