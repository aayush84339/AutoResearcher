"""
Report Generation Agent
───────────────────────
Assembles all prior agent outputs into a structured Markdown research report
and saves it to the reports/ directory.
"""

import os
from datetime import datetime

from langchain_core.messages import HumanMessage
from graph.state import ResearchState
from agents.utils import safe_invoke


_EXEC_SUMMARY_PROMPT = """\
You are a scientific report writer tasked with writing the executive summary of a research report.

Topic           : {query}
Papers reviewed : {n}
Research outline: {outline}

Papers in scope:
{papers_list}

Write a compelling executive summary in 3-4 paragraphs:
 1. Introduce the topic and why it matters now.
 2. Describe the scope (number of papers, time range, diversity of approaches).
 3. Highlight the 2-3 most important findings across the reviewed literature.
 4. Conclude with the current state of the field and its direction.

Be professional, precise, and academic in tone. Do NOT use bullet lists here — prose only.
"""


def report_node(state: ResearchState, llm) -> dict:
    """LangGraph node: assemble all outputs → final Markdown report."""
    print("[Report] Generating final research report...")

    analyses = state.get("analyses") or []
    query = state.get("query", "")

    # 1. Generate executive summary via LLM
    papers_list = "\n".join(
        f"  {i}. {a.get('title', 'Unknown')} ({a.get('year', 'N/A')})"
        for i, a in enumerate(analyses, 1)
    )
    exec_prompt = _EXEC_SUMMARY_PROMPT.format(
        query=query,
        n=len(analyses),
        outline=state.get("outline", ""),
        papers_list=papers_list,
    )
    try:
        exec_response = safe_invoke(llm, [HumanMessage(content=exec_prompt)])
        executive_summary = exec_response.content
    except Exception as exc:
        executive_summary = f"_Executive summary generation failed: {exc}_"

    # 2. Assemble the full report
    report = _assemble_report(state, executive_summary)

    # 3. Save to disk
    filepath = _save_report(query, report)
    print(f"   -> Report saved: {filepath}")

    return {
        "report": report,
        "current_step": "done",
        "logs": [f"Report: final report generated and saved to {filepath}"],
    }


# ── Assembly ───────────────────────────────────────────────────────────────────

def _assemble_report(state: ResearchState, executive_summary: str) -> str:
    query            = state.get("query", "")
    outline          = state.get("outline", "")
    analyses         = state.get("analyses") or []
    comparison_table = state.get("comparison_table", "")
    insights         = state.get("insights", "")
    date_str         = datetime.now().strftime("%B %d, %Y")

    sections: list[str] = []

    # ── Header ────────────────────────────────────────────────────────────────
    sections.append(f"# Research Report: {query}\n")
    sections.append(
        f"**Generated:** {date_str}  \n"
        f"**Papers Reviewed:** {len(analyses)}  \n"
        f"**Powered by:** AutoResearcher (Multi-Agent LangGraph Pipeline)\n"
    )
    sections.append("---\n")

    # ── Table of Contents ─────────────────────────────────────────────────────
    sections.append("## Table of Contents\n")
    toc = [
        "1. [Executive Summary](#executive-summary)",
        "2. [Research Objectives](#research-objectives)",
        "3. [Paper-wise Summaries](#paper-wise-summaries)",
        "4. [Methodology Comparison](#methodology-comparison)",
        "5. [Trends & Insights](#trends--insights)",
        "6. [References](#references)",
    ]
    sections.append("\n".join(toc) + "\n")
    sections.append("---\n")

    # ── Executive Summary ─────────────────────────────────────────────────────
    sections.append("## Executive Summary\n")
    sections.append(executive_summary + "\n")
    sections.append("---\n")

    # ── Research Objectives ───────────────────────────────────────────────────
    sections.append("## Research Objectives\n")
    sections.append(outline + "\n")
    sections.append("---\n")

    # ── Paper-wise Summaries ──────────────────────────────────────────────────
    sections.append("## Paper-wise Summaries\n")
    for i, a in enumerate(analyses, 1):
        authors = a.get("authors") or []
        author_str = ", ".join(authors[:3])
        if len(authors) > 3:
            author_str += " et al."
        url = a.get("url", "#")
        sections.append(f"### {i}. {a.get('title', 'Unknown')}\n")
        sections.append(
            f"**Authors:** {author_str or 'N/A'}  \n"
            f"**Year:** {a.get('year', 'N/A')}  \n"
            f"**Source:** [{url}]({url})\n"
        )
        sections.append(f"**Objective:** {a.get('objective', 'N/A')}\n")
        sections.append(f"**Methodology:** {a.get('methodology', 'N/A')}\n")
        sections.append(f"**Datasets:** {a.get('datasets', 'N/A')}\n")
        sections.append(f"**Key Results:** {a.get('results', 'N/A')}\n")
        sections.append(f"**Limitations:** {a.get('limitations', 'N/A')}\n")
    sections.append("---\n")

    # ── Methodology Comparison ────────────────────────────────────────────────
    sections.append("## Methodology Comparison\n")
    sections.append(comparison_table + "\n")
    sections.append("---\n")

    # ── Trends & Insights ─────────────────────────────────────────────────────
    sections.append("## Trends & Insights\n")
    sections.append(insights + "\n")
    sections.append("---\n")

    # ── References ────────────────────────────────────────────────────────────
    sections.append("## References\n")
    for i, a in enumerate(analyses, 1):
        authors = a.get("authors") or []
        author_str = ", ".join(authors[:3])
        if len(authors) > 3:
            author_str += " et al."
        url = a.get("url", "#")
        sections.append(
            f"[{i}] {author_str or 'Unknown'}. "
            f"\"{a.get('title', 'Unknown')}.\" "
            f"({a.get('year', 'N/A')}). "
            f"[{url}]({url})"
        )

    return "\n".join(sections)


# ── Save ───────────────────────────────────────────────────────────────────────

def _save_report(query: str, report: str) -> str:
    os.makedirs("reports", exist_ok=True)
    safe_name = "".join(c if c.isalnum() or c in " _-" else "_" for c in query)
    safe_name = safe_name[:50].strip().replace(" ", "_")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filepath = os.path.join("reports", f"{safe_name}_{timestamp}.md")
    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(report)
    return filepath
