from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class NewsItem:
    title: str
    source: str
    url: str
    description: str = ""
    published_at: Optional[datetime] = None


@dataclass
class NewsSection:
    slug: str
    title: str
    items: list[NewsItem]
    error: str | None = None


@dataclass
class MarketEntry:
    symbol: str
    label: str
    last_close: Optional[float] = None
    ma100: Optional[float] = None
    pct_change_100d: Optional[float] = None
    ma_trend: Optional[float] = None
    error: Optional[str] = None


@dataclass
class MarketSnapshot:
    entries: list[MarketEntry]
    updated_at: Optional[datetime]


@dataclass
class EconomicIndicator:
    slug: str
    name: str
    value: Optional[float]
    unit: str
    change_100d: Optional[float] = None
    pct_change_100d: Optional[float] = None
    last_updated: Optional[datetime] = None
    notes: Optional[str] = None
    error: Optional[str] = None
