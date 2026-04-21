from langgraph.graph import END, START, StateGraph

from app.nodes.aggregator import aggregator_node
from app.nodes.discharge_agent import discharge_agent_node
from app.nodes.id_agent import id_agent_node
from app.nodes.itemized_agent import itemized_agent_node
from app.nodes.segregator import segregator_node
from app.state import ClaimState


def _route_after_segregator(_state: ClaimState) -> list[str]:
    """Assignment flow: Segregator fans out to the three extraction agents in parallel."""
    return ["id_agent", "discharge_agent", "itemized_agent"]


def build_claim_graph():
    """
    Assignment topology (Document Processing Pipeline Assignment):

    START → Segregator Agent (AI) → [ID Agent, Discharge Summary Agent, Itemized Bill Agent]
          (parallel)                    ↘           ↓           ↙
                                    → Aggregator → END

    The segregator rasterizes the PDF to per-page images (required for
    final_image_protected.pdf), classifies each page into nine types, then routes
    only the relevant page images to each extraction agent.
    """
    g = StateGraph(ClaimState)
    g.add_node("segregator", segregator_node)
    g.add_node("id_agent", id_agent_node)
    g.add_node("discharge_agent", discharge_agent_node)
    g.add_node("itemized_agent", itemized_agent_node)
    g.add_node("aggregator", aggregator_node)

    g.add_edge(START, "segregator")
    g.add_conditional_edges("segregator", _route_after_segregator)
    g.add_edge(["id_agent", "discharge_agent", "itemized_agent"], "aggregator")
    g.add_edge("aggregator", END)
    return g.compile()


_claim_graph = None


def get_claim_graph():
    global _claim_graph
    if _claim_graph is None:
        _claim_graph = build_claim_graph()
    return _claim_graph
