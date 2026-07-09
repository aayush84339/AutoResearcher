"""
Retriever Agent
───────────────
For each paper returned by the Search Agent, this node attempts to download
and parse the PDF.  If the PDF is unavailable it falls back to the abstract.
"""

from graph.state import ResearchState
from tools.pdf_parser import extract_pdf_text


def retriever_node(state: ResearchState, llm) -> dict:
    """LangGraph node: download paper PDFs (or use abstracts) → paper_texts."""
    print("[Retriever] Fetching paper content...")

    papers = state.get("papers") or []
    paper_texts: list[dict] = []

    for paper in papers:
        title = paper.get("title", "")
        text = None

        # 1️⃣  Try PDF download
        pdf_url = paper.get("pdf_url")
        if pdf_url:
            print(f"   -> PDF: {title[:60]}...")
            text = extract_pdf_text(pdf_url)

        # 2️⃣  Fall back to abstract
        if not text:
            abstract = paper.get("abstract", "").strip()
            if abstract:
                text = abstract
                print(f"   -> Abstract fallback: {title[:60]}...")

        if text:
            paper_texts.append(
                {
                    "title": title,
                    "text": text,
                    "url": paper.get("url", ""),
                    "year": paper.get("year", ""),
                    "authors": paper.get("authors", []),
                }
            )

    print(f"   -> Text retrieved for {len(paper_texts)}/{len(papers)} papers")
    return {
        "paper_texts": paper_texts,
        "current_step": "analyze",
        "logs": [f"Retriever: text ready for {len(paper_texts)} papers"],
    }
