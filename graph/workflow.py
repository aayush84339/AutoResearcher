"""
LangGraph Workflow
──────────────────
Defines the StateGraph that connects all seven agents in a linear
supervisor-orchestrated pipeline:

  Planner → Search → Retriever → Analyzer → Comparator → Insight → Report → END

`build_graph()` returns a compiled LangGraph that can be invoked or streamed.
`run_research(query)` is a convenience wrapper for non-Streamlit usage.
"""

import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, StateGraph

from agents.analyzer import analyzer_node
from agents.comparator import comparator_node
from agents.insight import insight_node
from agents.planner import planner_node
from agents.report import report_node
from agents.retriever import retriever_node
from agents.search import search_node
from graph.state import ResearchState

load_dotenv()


# ── LLM factory ───────────────────────────────────────────────────────────────

def _create_llm() -> ChatGoogleGenerativeAI:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise EnvironmentError(
            "GOOGLE_API_KEY is not set. "
            "Create a .env file with GOOGLE_API_KEY=<your-key> "
            "or pass it via the Streamlit sidebar."
        )
    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=api_key,
        temperature=0.3,
        max_retries=0,  # CRITICAL: Disable Langchain's native 10-minute backoff so our custom safe_invoke takes over
    )


# ── Graph builder ──────────────────────────────────────────────────────────────

def build_graph():
    """Build and compile the research pipeline StateGraph."""
    llm = _create_llm()

    builder = StateGraph(ResearchState)

    # Register nodes (lambdas capture `llm` from closure)
    builder.add_node("planner",    lambda s: planner_node(s, llm))
    builder.add_node("search",     lambda s: search_node(s, llm))
    builder.add_node("retriever",  lambda s: retriever_node(s, llm))
    builder.add_node("analyzer",   lambda s: analyzer_node(s, llm))
    builder.add_node("comparator", lambda s: comparator_node(s, llm))
    builder.add_node("insight",    lambda s: insight_node(s, llm))
    builder.add_node("report",     lambda s: report_node(s, llm))

    # Linear pipeline edges
    builder.set_entry_point("planner")
    builder.add_edge("planner",    "search")
    builder.add_edge("search",     "retriever")
    builder.add_edge("retriever",  "analyzer")
    builder.add_edge("analyzer",   "comparator")
    builder.add_edge("comparator", "insight")
    builder.add_edge("insight",    "report")
    builder.add_edge("report",     END)

    return builder.compile()


# ── Convenience runner ─────────────────────────────────────────────────────────

def _initial_state(query: str) -> dict:
    return {
        "query":           query,
        "sub_queries":     [],
        "outline":         "",
        "papers":          [],
        "paper_texts":     [],
        "analyses":        [],
        "comparison_table": "",
        "insights":        "",
        "report":          "",
        "current_step":    "start",
        "logs":            [],
    }


def run_research(query: str) -> dict:
    """
    Run the full research pipeline for `query` and return the final state.
    Suitable for CLI or notebook use.
    """
    graph = build_graph()
    return graph.invoke(_initial_state(query))


# ── CLI entry-point ────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    q = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "KV Cache Compression in Large Language Models"
    print(f"\nStarting research: {q!r}\n{'='*60}")
    state = run_research(q)
    print("\n" + "="*60)
    print("Research complete. Report preview (first 500 chars):")
    print(state["report"][:500])
