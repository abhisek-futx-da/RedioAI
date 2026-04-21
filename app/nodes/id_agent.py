from app.llm_utils import text_json_prompt, vision_json_prompt
from app.pdf_ops import extract_pdf_page_texts
from app.state import ClaimState


ID_SYSTEM = """You are an insurance identity document extraction agent.
Extract structured fields from the provided page content (text or images).
Return ONLY JSON with keys:
patient_name, date_of_birth, gender, id_numbers (array of {type, value}), address, policy_number, insurer_name, raw_notes.
Use null for missing values."""


def id_agent_node(state: ClaimState) -> dict:
    page_images = state.get("page_images") or {}
    classifications = state.get("classifications") or {}
    target_pages = sorted(p for p, t in classifications.items() if t == "identity_document")
    if not target_pages:
        return {
            "identity_extraction": {
                "pages_processed": [],
                "data": {},
                "note": "No pages classified as identity_document.",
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
        "These pages are classified as identity_document with 0-based indices: "
        + ", ".join(str(p) for p in target_pages)
        + ". Extract identity fields."
    )

    try:
        if text_rich_pages:
            content_lines = [f"--- Page {p} ---\n{t}" for p, t in sorted(text_rich_pages.items())]
            user_text = user_text_base + "\n\nPage content:\n" + "\n\n".join(content_lines)
            data = text_json_prompt(system_prompt=ID_SYSTEM, user_text=user_text)
        else:
            images = [page_images[p] for p in target_pages if p in page_images]
            data = vision_json_prompt(system_prompt=ID_SYSTEM, user_text=user_text_base, images=images)

        return {
            "identity_extraction": {
                "pages_processed": target_pages,
                "data": data,
            }
        }
    except Exception as e:
        errs = (state.get("errors") or []) + [f"id_agent: {e}"]
        return {
            "identity_extraction": {
                "pages_processed": target_pages,
                "data": {},
                "error": str(e),
            },
            "errors": errs,
        }
