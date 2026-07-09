"""
Insight Extraction Agent
────────────────────────
Reads all paper analyses and identifies:
  • Emerging trends in the research area
  • Gaps / open problems in the literature
  • Promising future research directions
  • Key takeaways for practitioners
"""

from langchain_core.messages import HumanMessage
from graph.state import ResearchState
from agents.utils import safe_invoke


_INSIGHT_PROMPT = """\
You are a senior research analyst specializing in identifying trends and gaps in scientific literature.

Research Topic: {query}

Papers reviewed ({n} total):
{paper_summaries}

Based on the above, write a thorough analysis using proper Markdown:

## Recent Trends
[Identify 4-6 major trends emerging in this research area. Be specific — cite paper titles.]

## Research Gaps & Open Problems
[Identify 4-6 important unsolved problems or gaps that the reviewed papers collectively expose.]

## Promising Future Research Directions
[Suggest 4-6 concrete, actionable future research directions, with brief rationale for each.]

## Key Takeaways
[5 bullet-point takeaways a researcher entering this field should know immediately.]

Be insightful, technical, and honest about what the literature does NOT yet answer.
"""


def insight_node(state: ResearchState, llm) -> dict:
    """LangGraph node: synthesise analyses → trends, gaps, future work."""
    print("[Insight] Extracting trends and research gaps...")

    analyses = state.get("analyses") or []
    query = state.get("query", "")

    paper_summaries = "\n".join(
        f"- {a.get('title', 'Unknown')} ({a.get('year', 'N/A')}): "
        f"{a.get('objective', '')[:180]} | Method: {a.get('methodology', '')[:180]}"
        for a in analyses
    )

    prompt = _INSIGHT_PROMPT.format(
        query=query,
        n=len(analyses),
        paper_summaries=paper_summaries,
    )

    try:
        response = safe_invoke(llm, [HumanMessage(content=prompt)])
        insights = response.content
    except Exception as exc:
        print(f"   ! Insight error: {exc}")
        insights = f"_Insight extraction failed: {exc}_"

    return {
        "insights": insights,
        "current_step": "report",
        "logs": ["Insight: extracted trends, gaps, and future directions"],
    }
