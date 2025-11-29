from __future__ import annotations

import os
from datetime import datetime

import httpx

from providers.models import NewsItem
from providers.news.base import NewsProvider

FMP_NEWS_ENDPOINT = "https://financialmodelingprep.com/api/v3/stock_news"


class FMPProvider(NewsProvider):
    slug = "stocks"
    title = "Focus Tickers"

    def __init__(self, tickers: str | None = None, limit: int = 6):
        self.tickers = tickers or os.getenv("FOCUS_TICKERS", "SPY,QQQ").replace(" ", "")
        self.limit = limit

    def fetch(self):
        api_key = os.getenv("FMP_API_KEY")
        if not api_key:
            return []

        params = {"tickers": self.tickers, "limit": self.limit, "apikey": api_key}
        try:
            response = httpx.get(FMP_NEWS_ENDPOINT, params=params, timeout=10.0)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise RuntimeError(f"FMP news fetch failed: {exc}") from exc

        data = response.json()
        items = []
        for entry in data[: self.limit]:
            published_at = None
            published_raw = entry.get("publishedDate")
            if published_raw:
                try:
                    published_at = datetime.fromisoformat(published_raw.replace("Z", "+00:00"))
                except ValueError:
                    published_at = None

            items.append(
                NewsItem(
                    title=entry.get("title", "Stock update"),
                    source=entry.get("site", "Stocks"),
                    url=entry.get("url"),
                    description=(entry.get("text", "")[:220] + "..."),
                    published_at=published_at,
                )
            )
        return items
