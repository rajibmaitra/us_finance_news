from __future__ import annotations

import os
from datetime import datetime

import httpx

from providers.models import NewsItem
from providers.news.base import NewsProvider

NEWSAPI_EVERYTHING_ENDPOINT = "https://newsapi.org/v2/everything"
DEFAULT_AI_QUERY = (
    "artificial intelligence investment OR data center build OR ai infrastructure OR hyperscale datacenter"
)


class AITechProvider(NewsProvider):
    slug = "ai-tech"
    title = "AI Infrastructure & Investment"

    def __init__(self, query: str | None = None, page_size: int = 8):
        self.query = query or os.getenv("AI_TECH_QUERY", DEFAULT_AI_QUERY)
        self.page_size = page_size

    def fetch(self):
        api_key = os.getenv("NEWSAPI_KEY")
        if not api_key:
            raise RuntimeError("NEWSAPI_KEY is missing. Add it to your environment variables.")

        params = {
            "q": self.query,
            "language": "en",
            "sortBy": "publishedAt",
            "pageSize": self.page_size,
            "apiKey": api_key,
        }

        try:
            response = httpx.get(NEWSAPI_EVERYTHING_ENDPOINT, params=params, timeout=10.0)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"AI tech NewsAPI fetch failed: {exc}") from exc

        payload = response.json()
        items = []
        for article in payload.get("articles", []):
            published_at = None
            published_raw = article.get("publishedAt")
            if published_raw:
                try:
                    published_at = datetime.fromisoformat(published_raw.replace("Z", "+00:00"))
                except ValueError:
                    published_at = None

            items.append(
                NewsItem(
                    title=article.get("title") or "AI technology update",
                    source=article.get("source", {}).get("name", "Unknown"),
                    url=article.get("url"),
                    description=article.get("description") or "",
                    published_at=published_at,
                )
            )

        return items
