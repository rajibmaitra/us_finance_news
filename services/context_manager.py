from datetime import datetime, timezone

from cachetools import TTLCache

from providers.models import MarketSnapshot, NewsSection
from providers.market.registry import get_market_provider
from providers.news.registry import get_news_providers

NEWS_CACHE = TTLCache(maxsize=1, ttl=600)
MARKET_CACHE = TTLCache(maxsize=1, ttl=900)


def collect_news_sections() -> dict:
    cached = NEWS_CACHE.get("news")
    if cached:
        return cached

    sections: list[NewsSection] = []
    for provider in get_news_providers():
        try:
            section = provider.to_section()
            if section.items:
                sections.append(section)
            else:
                sections.append(
                    NewsSection(slug=provider.slug, title=provider.title, items=[], error="No items returned.")
                )
        except RuntimeError as exc:
            sections.append(
                NewsSection(slug=provider.slug, title=provider.title, items=[], error=str(exc))
            )
        except Exception as exc:  # pragma: no cover
            sections.append(
                NewsSection(slug=provider.slug, title=provider.title, items=[], error=str(exc))
            )

    bundle = {
        "sections": sections,
        "updated_at": datetime.now(timezone.utc),
    }
    NEWS_CACHE["news"] = bundle
    return bundle


def collect_market_snapshot() -> MarketSnapshot:
    cached = MARKET_CACHE.get("market")
    if cached:
        return cached

    provider = get_market_provider()
    snapshot = provider.fetch()
    MARKET_CACHE["market"] = snapshot
    return snapshot
