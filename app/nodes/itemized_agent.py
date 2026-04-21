from app.llm_utils import text_json_prompt, vision_json_prompt
from app.pdf_ops import extract_pdf_page_texts
from app.state import ClaimState


ITEMIZED_SYSTEM = """You are an itemized hospital bill extraction agent.
Extract every billed line item from the provided page content (text or images).
Return ONLY a single valid JSON object with these exact keys:
- line_items: array of objects each with {description, quantity, unit_price, amount, category}
- subtotal: number
- taxes: number
- discounts: number or null
- grand_total: number
- currency: string
- raw_notes: string or null

CRITICAL: The JSON must be complete and valid. Do NOT truncate. Do NOT add trailing commas.
Amounts should be numbers. Use null for missing values.
If multiple pages continue one table, merge all rows in order."""


def itemized_agent_node(state: ClaimState) -> dict:
    page_images = state.get("page_images") or {}
    classifications = state.get("classifications") or {}
    target_pages = sorted(p for p, t in classifications.items() if t == "itemized_bill")
    if not target_pages:
        return {
            "itemized_extraction": {
                "pages_processed": [],
                "data": {},
                "note": "No pages classified as itemized_bill.",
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
        "These pages are classified as itemized_bill with 0-based indices: "
        + ", ".join(str(p) for p in target_pages)
        + ". Extract all billed items and totals."
    )

    try:
        if text_rich_pages:
            content_lines = [f"--- Page {p} ---\n{t}" for p, t in sorted(text_rich_pages.items())]
            user_text = user_text_base + "\n\nPage content:\n" + "\n\n".join(content_lines)
            data = text_json_prompt(system_prompt=ITEMIZED_SYSTEM, user_text=user_text)
        else:
            images = [page_images[p] for p in target_pages if p in page_images]
            data = vision_json_prompt(system_prompt=ITEMIZED_SYSTEM, user_text=user_text_base, images=images)

        return {
            "itemized_extraction": {
                "pages_processed": target_pages,
                "data": data,
            }
        }
    except Exception as e:
        errs = (state.get("errors") or []) + [f"itemized_agent: {e}"]
        return {
            "itemized_extraction": {
                "pages_processed": target_pages,
                "data": {},
                "error": str(e),
            },
            "errors": errs,
        }
