from typing import Any, TypedDict

from typing_extensions import NotRequired


DOC_TYPES = frozenset(
    {
        "claim_forms",
        "cheque_or_bank_details",
        "identity_document",
        "itemized_bill",
        "discharge_summary",
        "prescription",
        "investigation_report",
        "cash_receipt",
        "other",
    }
)


class ClaimState(TypedDict):
    """Shared LangGraph state for the claims pipeline."""

    claim_id: str
    pdf_bytes: NotRequired[bytes]
    page_images: NotRequired[dict[int, bytes]]
    classifications: NotRequired[dict[int, str]]
    identity_extraction: NotRequired[dict[str, Any]]
    discharge_extraction: NotRequired[dict[str, Any]]
    itemized_extraction: NotRequired[dict[str, Any]]
    final_output: NotRequired[dict[str, Any]]
    errors: NotRequired[list[str]]
