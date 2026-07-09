"""
Search Agent
────────────
Queries arXiv and Semantic Scholar using the sub-queries produced by the
Planner Agent, then deduplicates and returns the top N papers.
"""

from graph.state import ResearchState
from tools.arxiv import search_arxiv
from tools.semantic import search_semantic_scholar

_MAX_PAPERS = 10          # Hard cap on papers forwarded to the retriever
_QUERIES_TO_USE = 3       # Use at most this many sub-queries


def search_node(state: ResearchState, llm) -> dict:
    """LangGraph node: search arXiv + Semantic Scholar → deduplicated paper list."""
    print("[Search] Querying arXiv and Semantic Scholar...")

    sub_queries = state.get("sub_queries") or [state["query"]]
    all_papers: list[dict] = []
    seen_titles: set[str] = set()

    for query in sub_queries[:_QUERIES_TO_USE]:
        print(f"   -> Searching: '{query}'")

        for paper in search_arxiv(query, max_results=6):
            key = paper["title"].lower().strip()
            if key and key not in seen_titles:
                seen_titles.add(key)
                all_papers.append(paper)

        for paper in search_semantic_scholar(query, limit=6):
            key = paper["title"].lower().strip()
            if key and key not in seen_titles:
                seen_titles.add(key)
                all_papers.append(paper)

    papers = all_papers[:_MAX_PAPERS]
    print(f"   -> {len(papers)} unique papers collected")

    return {
        "papers": papers,
        "current_step": "retrieve",
        "logs": [f"Search: collected {len(papers)} unique papers across {min(len(sub_queries), _QUERIES_TO_USE)} sub-queries"],
    }
