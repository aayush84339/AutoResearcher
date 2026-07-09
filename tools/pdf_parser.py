"""
PDF parsing tool.
Downloads a PDF from a URL and extracts readable text using pypdf.
"""

import io
from typing import Optional

import requests
from pypdf import PdfReader


_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (AutoResearcher; academic use; "
        "https://github.com/autoResearcher)"
    )
}


def extract_pdf_text(
    pdf_url: str,
    max_pages: int = 15,
    max_chars: int = 12_000,
) -> Optional[str]:
    """
    Download `pdf_url` and return extracted text (up to `max_chars`).

    Returns None if the download or extraction fails.
    """
    try:
        resp = requests.get(pdf_url, headers=_HEADERS, timeout=30)
        if resp.status_code != 200:
            print(f"[pdf_parser.py] HTTP {resp.status_code} for: {pdf_url}")
            return None

        reader = PdfReader(io.BytesIO(resp.content))
        text_parts: list[str] = []

        for i, page in enumerate(reader.pages):
            if i >= max_pages:
                break
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        full_text = "\n".join(text_parts).strip()
        return full_text[:max_chars] if full_text else None

    except Exception as exc:
        print(f"[pdf_parser.py] Failed for {pdf_url}: {exc}")
        return None
