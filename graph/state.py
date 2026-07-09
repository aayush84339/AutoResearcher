"""
Shared state definition that flows through all agents in the LangGraph pipeline.
Each field is populated by a specific agent and carries forward to subsequent nodes.
"""

from typing import TypedDict, List, Annotated
import operator


class ResearchState(TypedDict):
    """Central state object passed between every node in the research graph."""

    # ── Input ──────────────────────────────────────────────────────────────────
    query: str                       # Original user research question

    # ── Planner output ─────────────────────────────────────────────────────────
    sub_queries: List[str]           # Focused search sub-queries
    outline: str                     # High-level report outline

    # ── Search output ──────────────────────────────────────────────────────────
    papers: List[dict]               # Deduplicated paper metadata dicts

    # ── Retriever output ───────────────────────────────────────────────────────
    paper_texts: List[dict]          # {"title", "text", "url", "year", "authors"}

    # ── Analyzer output ────────────────────────────────────────────────────────
    analyses: List[dict]             # Per-paper structured analysis dicts

    # ── Comparator output ──────────────────────────────────────────────────────
    comparison_table: str            # Markdown comparison table + discussion

    # ── Insight agent output ───────────────────────────────────────────────────
    insights: str                    # Trends, gaps, future directions

    # ── Report agent output ────────────────────────────────────────────────────
    report: str                      # Full final Markdown research report

    # ── Pipeline metadata ──────────────────────────────────────────────────────
    current_step: str                # Name of the step currently running
    logs: Annotated[List[str], operator.add]  # Accumulated log messages (reducer)
