from __future__ import annotations

import os
from datetime import datetime, timezone

import feedparser

from providers.models import NewsItem
from providers.news.base import NewsProvider

DEFAULT_FEED = "https://www.federalreserve.gov/feeds/press_all.xml"


class FedRSSProvider(NewsProvider):
    slug = "fed"
    title = "Federal Reserve Updates"

    def __init__(self, feed_url: str | None = None, limit: int = 6):
        self.feed_url = feed_url or os.getenv("FED_RSS_URL", DEFAULT_FEED)
        self.limit = limit

    def fetch(self):
        feed = feedparser.parse(self.feed_url)
        items = []
        for entry in feed.entries[: self.limit]:
            published_at = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published_at = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

            items.append(
                NewsItem(
                    title=entry.get("title", "Federal Reserve Update"),
                    source="Federal Reserve",
                    url=entry.get("link"),
                    description=entry.get("summary", ""),
                    published_at=published_at,
                )
            )

        return items
