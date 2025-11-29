from __future__ import annotations

from abc import ABC, abstractmethod
from typing import List

from providers.models import NewsItem, NewsSection


class NewsProvider(ABC):
    slug: str
    title: str

    @abstractmethod
    def fetch(self) -> List[NewsItem]:
        ...

    def to_section(self) -> NewsSection:
        return NewsSection(slug=self.slug, title=self.title, items=self.fetch())
