"""
Planner Agent
─────────────
Decomposes the user's research query into focused search sub-queries
and produces a high-level outline for the final report.
"""

from langchain_core.messages import HumanMessage
from graph.state import ResearchState
from agents.utils import safe_invoke


_SYSTEM_PROMPT = """\
You are an expert research planning agent.

Your job: given a research query, produce:
1. 3-5 concise, searchable sub-queries (suitable for arXiv / Semantic Scholar search boxes)
2. A 3-5 sentence research outline describing what the final report will cover

Respond in EXACTLY this format — no preamble, no extra text:

SUB_QUERIES:
- <sub-query 1>
- <sub-query 2>
- <sub-query 3>

OUTLINE:
<outline paragraph>
"""


def planner_node(state: ResearchState, llm) -> dict:
    """LangGraph node: decompose query → sub_queries + outline."""
    print("[Planner] Decomposing research query...")
    query = state["query"]

    response = safe_invoke(llm, [HumanMessage(content=f"{_SYSTEM_PROMPT}\n\nResearch Query: {query}")])
    content = response.content

    sub_queries, outline = _parse_planner_output(content, query)

    print(f"   -> {len(sub_queries)} sub-queries generated")
    return {
        "sub_queries": sub_queries,
        "outline": outline,
        "current_step": "search",
        "logs": [f"Planner: generated {len(sub_queries)} sub-queries for '{query}'"],
    }


# ── Parsing helpers ────────────────────────────────────────────────────────────

def _parse_planner_output(content: str, fallback_query: str):
    sub_queries: list[str] = []
    outline_lines: list[str] = []
    in_sq = False
    in_outline = False

    for line in content.splitlines():
        stripped = line.strip()
        if stripped.upper().startswith("SUB_QUERIES:"):
            in_sq = True
            in_outline = False
        elif stripped.upper().startswith("OUTLINE:"):
            in_sq = False
            in_outline = True
            remainder = stripped[8:].strip()
            if remainder:
                outline_lines.append(remainder)
        elif in_sq and stripped.startswith("-"):
            sq = stripped.lstrip("- ").strip()
            if sq:
                sub_queries.append(sq)
        elif in_outline and stripped:
            outline_lines.append(stripped)

    if not sub_queries:
        sub_queries = [fallback_query]
    outline = " ".join(outline_lines) or f"A comprehensive literature review on: {fallback_query}"
    return sub_queries, outline
