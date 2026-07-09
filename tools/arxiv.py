"""
arXiv search tool.
Uses the official `arxiv` Python client to retrieve paper metadata.
"""

import arxiv
from typing import List


def search_arxiv(query: str, max_results: int = 8) -> List[dict]:
    """
    Search arXiv for papers matching `query`.

    Returns a list of dicts with keys:
        title, authors, abstract, year, url, arxiv_id, pdf_url, source
    """
    client = arxiv.Client()
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.Relevance,
    )

    papers = []
    for r in client.results(search):
        papers.append(
            {
                "title": r.title.strip(),
                "authors": [a.name for a in r.authors],
                "abstract": r.summary.replace("\n", " ").strip(),
                "year": str(r.published.year),
                "url": r.entry_id,
                "arxiv_id": r.entry_id.split("/abs/")[-1],
                "pdf_url": r.pdf_url,
                "source": "arxiv",
            }
        )
    return papers
