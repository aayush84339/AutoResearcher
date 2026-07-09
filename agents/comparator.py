"""
Comparison Agent
────────────────
Synthesises the per-paper analyses into:
  • a Markdown comparison table (Paper × Methodology × Dataset × Result × Limitations)
  • a prose discussion of methodological similarities, differences, and trade-offs
"""

from langchain_core.messages import HumanMessage
from graph.state import ResearchState
from agents.utils import safe_invoke


_COMPARISON_PROMPT = """\
You are a research comparison expert.

Research Topic: {query}

Below are structured analyses of {n} papers:

{analyses_text}

Your task — produce the following three sections using proper Markdown:

## Methodology Comparison Table

| # | Paper (Year) | Core Method | Key Dataset(s) | Best Result Reported | Key Limitation |
|---|---|---|---|---|---|
[Fill in one row per paper]

## Methodological Discussion
[3-5 paragraphs comparing the approaches: similarities, key differences, evolution of ideas]

## Performance Trade-offs
[Bullet list of the main accuracy-vs-efficiency (or other) trade-offs across the papers]

Be specific, technical, and precise. Use the exact paper titles as they appear above.
"""


def comparator_node(state: ResearchState, llm) -> dict:
    """LangGraph node: compare all paper analyses → comparison_table (Markdown)."""
    print("[Comparator] Building comparison table...")

    analyses = state.get("analyses") or []
    query = state.get("query", "")

    analyses_text = _format_analyses(analyses)

    prompt = _COMPARISON_PROMPT.format(
        query=query,
        n=len(analyses),
        analyses_text=analyses_text,
    )

    try:
        response = safe_invoke(llm, [HumanMessage(content=prompt)])
        comparison_table = response.content
    except Exception as exc:
        print(f"   ! Comparator error: {exc}")
        comparison_table = f"_Comparison generation failed: {exc}_"

    return {
        "comparison_table": comparison_table,
        "current_step": "insight",
        "logs": [f"Comparator: generated comparison table for {len(analyses)} papers"],
    }


# ── Helper ─────────────────────────────────────────────────────────────────────

def _format_analyses(analyses: list[dict]) -> str:
    lines: list[str] = []
    for i, a in enumerate(analyses, 1):
        authors = a.get("authors", [])
        author_str = ", ".join(authors[:2])
        if len(authors) > 2:
            author_str += " et al."
        lines.append(
            f"Paper {i}: {a.get('title', 'Unknown')} ({a.get('year', 'N/A')}) — {author_str}\n"
            f"  Objective   : {a.get('objective', 'N/A')}\n"
            f"  Methodology : {a.get('methodology', 'N/A')}\n"
            f"  Datasets    : {a.get('datasets', 'N/A')}\n"
            f"  Results     : {a.get('results', 'N/A')}\n"
            f"  Limitations : {a.get('limitations', 'N/A')}\n"
        )
    return "\n".join(lines)
