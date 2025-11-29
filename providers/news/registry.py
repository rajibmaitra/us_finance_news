from providers.news.ai_tech_provider import AITechProvider
from providers.news.base import NewsProvider
from providers.news.fed_rss_provider import FedRSSProvider
from providers.news.fmp_provider import FMPProvider
from providers.news.newsapi_provider import NewsAPIProvider


def get_news_providers() -> list[NewsProvider]:
    return [
        NewsAPIProvider(),
        AITechProvider(),
        FedRSSProvider(),
        FMPProvider(),
    ]
