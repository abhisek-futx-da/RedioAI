from app.state import ClaimState


def aggregator_node(state: ClaimState) -> dict:
    classifications = state.get("classifications") or {}
    summary_counts: dict[str, int] = {}
    for _, t in sorted(classifications.items()):
        summary_counts[t] = summary_counts.get(t, 0) + 1

    final = {
        "claim_id": state["claim_id"],
        "page_classifications": {str(k): v for k, v in sorted(classifications.items())},
        "classification_summary": summary_counts,
        "identity": state.get("identity_extraction"),
        "discharge_summary": state.get("discharge_extraction"),
        "itemized_bill": state.get("itemized_extraction"),
        "errors": state.get("errors") or [],
    }
    return {"final_output": final}
