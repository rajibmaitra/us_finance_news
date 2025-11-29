import os
from datetime import datetime

import httpx

from providers.models import NewsItem
from providers.news.base import NewsProvider

NEWSAPI_ENDPOINT = "https://newsapi.org/v2/top-headlines"


class NewsAPIProvider(NewsProvider):
    slug = "business"
    title = "Business Headlines"

    def __init__(self, country: str = "us", category: str = "business", page_size: int = 15):
        self.country = country
        self.category = category
        self.page_size = page_size

    def fetch(self):
        api_key = os.getenv("NEWSAPI_KEY")
        if not api_key:
            raise RuntimeError("NEWSAPI_KEY is missing. Add it to your environment variables.")

        params = {
            "country": self.country,
            "category": self.category,
            "pageSize": self.page_size,
            "apiKey": api_key,
        }

        try:
            response = httpx.get(NEWSAPI_ENDPOINT, params=params, timeout=10.0)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"NewsAPI fetch failed: {exc}") from exc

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
                    title=article.get("title") or "Untitled",
                    source=article.get("source", {}).get("name", "Unknown"),
                    url=article.get("url"),
                    description=article.get("description") or "",
                    published_at=published_at,
                )
            )

        return items
