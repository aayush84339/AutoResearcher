"""
Paper Analysis Agent
────────────────────
Reads each paper's text (or abstract) and asks the LLM to extract a
structured breakdown: objective, methodology, datasets, results, limitations.
"""

from langchain_core.messages import HumanMessage
from graph.state import ResearchState
from agents.utils import safe_invoke

_MAX_PAPERS = 8          # Analyze at most this many papers (cost / latency)
_TEXT_LIMIT  = 6_000     # Characters fed to the LLM per paper

_ANALYSIS_PROMPT = """\
You are a scientific paper analyst. Carefully read the paper excerpt below and extract key information.

Paper Title : {title}
Year        : {year}
Authors     : {authors}

--- BEGIN PAPER CONTENT ---
{text}
--- END PAPER CONTENT ---

Respond in EXACTLY this format (keep each section to 2-4 sentences):

OBJECTIVE:
<What problem does this paper address?>

METHODOLOGY:
<What technique / approach / model is proposed?>

DATASETS:
<Which datasets or benchmarks are used? List them comma-separated.>

RESULTS:
<What are the main quantitative or qualitative results?>

LIMITATIONS:
<What limitations do the authors acknowledge, or are evident?>
"""


def analyzer_node(state: ResearchState, llm) -> dict:
    """LangGraph node: per-paper LLM analysis → structured analyses list."""
    print("[Analyzer] Analyzing papers...")

    paper_texts = state.get("paper_texts") or []
    analyses: list[dict] = []

    for pt in paper_texts[:_MAX_PAPERS]:
        title = pt.get("title", "Unknown")
        print(f"   -> Analyzing: {title[:65]}...")

        prompt = _ANALYSIS_PROMPT.format(
            title=title,
            year=pt.get("year", "N/A"),
            authors=", ".join((pt.get("authors") or [])[:4]),
            text=pt.get("text", "")[:_TEXT_LIMIT],
        )

        import time
        time.sleep(4)  # Prevent Gemini Free Tier rate limits (15 RPM)
        try:
            response = safe_invoke(llm, [HumanMessage(content=prompt)])
            parsed = _parse_analysis(response.content)
            parsed.update(
                {
                    "title":   title,
                    "url":     pt.get("url", ""),
                    "year":    pt.get("year", ""),
                    "authors": pt.get("authors", []),
                }
            )
            analyses.append(parsed)
        except Exception as exc:
            print(f"   ! Analysis failed for '{title}': {exc}")

    print(f"   -> Analyzed {len(analyses)} papers")
    return {
        "analyses": analyses,
        "current_step": "compare",
        "logs": [f"Analyzer: completed structured analysis for {len(analyses)} papers"],
    }


# ── Parsing helper ─────────────────────────────────────────────────────────────

def _parse_analysis(content: str) -> dict:
    _SECTIONS = ["OBJECTIVE", "METHODOLOGY", "DATASETS", "RESULTS", "LIMITATIONS"]
    result = {s.lower(): "" for s in _SECTIONS}

    current: str | None = None
    current_lines: list[str] = []

    for line in content.splitlines():
        stripped = line.strip()
        matched = False
        for section in _SECTIONS:
            if stripped.upper().startswith(section + ":"):
                if current:
                    result[current.lower()] = " ".join(current_lines).strip()
                current = section
                current_lines = []
                remainder = stripped[len(section) + 1:].strip()
                if remainder:
                    current_lines.append(remainder)
                matched = True
                break
        if not matched and current and stripped:
            current_lines.append(stripped)

    if current:
        result[current.lower()] = " ".join(current_lines).strip()

    return result
