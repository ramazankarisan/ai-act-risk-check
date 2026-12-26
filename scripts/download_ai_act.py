"""Download the English texts of the EU AI Act (Regulation (EU) 2024/1689) once.

Two versions are needed: the 2024 Official Journal text (recitals) and the consolidated text
in force since 2026-07-27 (articles and annexes).

EUR-Lex's HTML pages sit behind a bot-protection challenge, so the files are fetched from the
Publications Office CELLAR service, the official machine-readable source for the same
documents. Chunks still cite the human-readable EUR-Lex pages.
"""

import hashlib
from pathlib import Path

import httpx2

from ai_act_check.corpus import (
    CELEX_ID,
    CONSOLIDATED_CELEX_ID,
    CONSOLIDATED_HTML_PATH,
    RAW_HTML_PATH,
)

CELLAR_URL = "https://publications.europa.eu/resource/celex/"
DOCUMENTS = {CELEX_ID: RAW_HTML_PATH, CONSOLIDATED_CELEX_ID: CONSOLIDATED_HTML_PATH}
TIMEOUT_SECONDS = 60.0
EXPECTED_MARKER = "Article 5".encode()  # EUR-Lex uses a non-breaking space


def fetch_html(celex_id: str) -> bytes:
    """Fetch the English XHTML of a document via CELLAR content negotiation.

    Raises `ValueError` if the response is not a complete document, e.g. an empty body.
    """
    response = httpx2.get(
        f"{CELLAR_URL}{celex_id}",
        timeout=TIMEOUT_SECONDS,
        follow_redirects=True,
        headers={
            "Accept": "application/xhtml+xml, text/html",
            "Accept-Language": "eng",
            "User-Agent": "ai-act-risk-check corpus downloader",
        },
    )
    response.raise_for_status()
    if response.status_code != 200 or EXPECTED_MARKER not in response.content:
        raise ValueError(
            f"Unexpected response from {response.url}: status {response.status_code}, "
            f"{len(response.content)} bytes, marker {EXPECTED_MARKER!r} missing"
        )
    return response.content


def download(celex_id: str, target: Path) -> Path:
    """Save the document's HTML to `target`, skipping the download if the file already exists.

    Returns the path of the (existing or newly written) file.
    """
    if target.exists():
        print(f"Already downloaded, skipping: {target}")
        return target

    content = fetch_html(celex_id)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)
    sha256 = hashlib.sha256(content).hexdigest()
    print(f"Saved {len(content):,} bytes to {target} (sha256 {sha256})")
    return target


if __name__ == "__main__":
    for document_id, path in DOCUMENTS.items():
        download(document_id, path)
