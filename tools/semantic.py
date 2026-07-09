"""
Semantic Scholar search tool.
Uses the free Semantic Scholar Graph API (no API key required for basic access).
"""

import time
import requests
from typing import List


_SS_SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
_FIELDS = "title,authors,abstract,year,externalIds,openAccessPdf,url"


def search_semantic_scholar(query: str, limit: int = 8) -> List[dict]:
    """
    Search Semantic Scholar for papers matching `query`.

    Returns a list of dicts with keys:
        title, authors, abstract, year, url, arxiv_id, pdf_url, source
    """
    params = {"query": query, "limit": limit, "fields": _FIELDS}

    try:
        time.sleep(1.0)  # polite rate-limiting (free tier is 100 req/5 min)
        resp = requests.get(_SS_SEARCH_URL, params=params, timeout=20)
        if resp.status_code != 200:
            print(f"[semantic.py] HTTP {resp.status_code} for query: {query}")
            return []

        papers = []
        for p in resp.json().get("data", []):
            arxiv_id = (p.get("externalIds") or {}).get("ArXiv")

            # Prefer open-access PDF; fall back to arXiv PDF if we have an ID
            pdf_url = None
            oap = p.get("openAccessPdf")
            if oap:
                pdf_url = oap.get("url")
            if not pdf_url and arxiv_id:
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}"

            paper_url = p.get("url") or (
                f"https://www.semanticscholar.org/paper/{p.get('paperId', '')}"
            )

            title = (p.get("title") or "").strip()
            if not title:
                continue  # skip papers without a title

            papers.append(
                {
                    "title": title,
                    "authors": [a.get("name", "") for a in (p.get("authors") or [])],
                    "abstract": (p.get("abstract") or "").replace("\n", " ").strip(),
                    "year": str(p.get("year") or ""),
                    "url": paper_url,
                    "arxiv_id": arxiv_id,
                    "pdf_url": pdf_url,
                    "source": "semantic_scholar",
                }
            )
        return papers

    except Exception as exc:
        print(f"[semantic.py] Error: {exc}")
        return []
