import time
import re
from typing import Tuple

import requests
from bs4 import BeautifulSoup
import httpx


USER_AGENT = "Mozilla/5.0 (compatible; WikiParser/1.0; +https://example.local)"


def fetch_title(url: str, timeout_seconds: float = 15.0) -> Tuple[str, float]:
    start = time.perf_counter()
    resp = requests.get(
        url, timeout=timeout_seconds, headers={"User-Agent": USER_AGENT}
    )
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    title_text = soup.title.string.strip() if soup.title and soup.title.string else ""

    # Remove common Wikipedia suffix like " - Wikipedia"
    title_text = re.sub(r"\s*-\s*Wikipedia\s*$", "", title_text, flags=re.IGNORECASE)

    duration = time.perf_counter() - start
    return title_text, duration


async def fetch_title_async(
    url: str, timeout_seconds: float = 15.0
) -> Tuple[str, float]:
    start = time.perf_counter()
    async with httpx.AsyncClient(
        headers={"User-Agent": USER_AGENT}, timeout=timeout_seconds
    ) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        title_text = (
            soup.title.string.strip() if soup.title and soup.title.string else ""
        )
        title_text = re.sub(
            r"\s*-\s*Wikipedia\s*$", "", title_text, flags=re.IGNORECASE
        )
    duration = time.perf_counter() - start
    return title_text, duration
