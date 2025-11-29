from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Sequence

from cachetools import TTLCache
from openai import OpenAI

from providers.models import MarketSnapshot, NewsItem, NewsSection

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

SYSTEM_PROMPT = (
    "You are a friendly financial explainer writing for people with no Wall Street background. "
    "Use plain language, short sentences, and define financial terms the first time they appear. "
    "Focus on why each story matters for everyday households and small businesses, and avoid acronyms or jargon."
)

AI_SYSTEM_PROMPT = (
    "You are a community-focused technology explainer covering artificial intelligence build-outs. "
    "Describe AI investments, data center plans, and chip supply issues in simple language so anyone can follow. "
    "Highlight how these moves affect jobs, power usage, and local communities, and avoid buzzwords."
)

SIX_HOURS = 60 * 60 * 6
SUMMARY_CACHE = TTLCache(maxsize=1, ttl=SIX_HOURS)
AI_SUMMARY_CACHE = TTLCache(maxsize=1, ttl=SIX_HOURS)


def _flatten_articles(sections: Sequence[NewsSection]) -> list[NewsItem]:
    articles: list[NewsItem] = []
    for section in sections:
        articles.extend(section.items)
    return articles


def summarize_news(news_bundle, market_snapshot: MarketSnapshot):
    sections: Sequence[NewsSection] = news_bundle.get("sections", [])
    articles = _flatten_articles(sections)

    if not articles:
        return "", None

    signature = (
        tuple((item.title, item.source) for item in articles[:12]),
        tuple(
            (
                entry.symbol,
                entry.last_close,
                entry.ma100,
                entry.pct_change_100d,
            )
            for entry in market_snapshot.entries[:6]
        ),
    )
    cached = SUMMARY_CACHE.get("summary")
    if cached and cached["signature"] == signature:
        return cached["text"], cached["timestamp"]

    market_lines = []
    for entry in market_snapshot.entries:
        if entry.error:
            continue
        if entry.last_close is None:
            continue
        ma_text = f"MA100 {entry.ma100:.2f}" if entry.ma100 is not None else "MA100 n/a"
        pct_text = (
            f"{entry.pct_change_100d:.2f}% vs 100d"
            if entry.pct_change_100d is not None
            else "Δ n/a"
        )
        relative = ""
        if entry.ma100 is not None:
            diff = entry.last_close - entry.ma100
            direction = "above" if diff >= 0 else "below"
            relative = f"({abs(diff):.2f} {direction} MA)"
        market_lines.append(
            f"- {entry.label}: {entry.last_close:.2f} {relative} | {ma_text}, {pct_text}"
        )

    bullet_text = (
        "MARKET SNAPSHOT (100d view):\n"
        + "\n".join(market_lines[:6])
        + "\n\nHEADLINES:\n"
        + "\n".join(
            f"- {item.title} ({item.source}): {item.description}" for item in articles[:10]
        )
    )

    user_prompt = (
        "Summarize these headlines so a curious reader with no finance training understands the big picture. "
        "Provide exactly three short bullet points that each answer 'what happened' and 'why it matters for regular people'. "
        "Follow with one short paragraph (2-3 sentences) that ties the themes together using plain English.\n\n"
        f"{bullet_text}"
    )

    response = client.responses.create(
        model=MODEL,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    try:
        text = response.output[0].content[0].text
    except Exception:
        text = str(response)

    timestamp = datetime.now(timezone.utc)
    SUMMARY_CACHE["summary"] = {"text": text, "timestamp": timestamp, "signature": signature}
    return text, timestamp


def summarize_ai_news(ai_section: NewsSection | None):
    if not ai_section or not ai_section.items:
        return "", None

    signature = tuple((item.title, item.source) for item in ai_section.items[:8])
    cached = AI_SUMMARY_CACHE.get("ai_summary")
    if cached and cached["signature"] == signature:
        return cached["text"], cached["timestamp"]

    bullet_text = "\n".join(
        f"- {item.title} ({item.source}): {item.description}" for item in ai_section.items[:8]
    )

    user_prompt = (
        "Explain these AI infrastructure headlines in everyday language for readers who do not follow tech news. "
        "Write two friendly paragraphs or three bullets plus a closing sentence that cover: what investments or builds are planned, "
        "when they may happen, and how they could impact US jobs, local communities, or electricity demand. Avoid jargon.\n\n"
        f"{bullet_text}"
    )

    response = client.responses.create(
        model=MODEL,
        input=[
            {"role": "system", "content": AI_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    try:
        text = response.output[0].content[0].text
    except Exception:
        text = str(response)

    timestamp = datetime.now(timezone.utc)
    AI_SUMMARY_CACHE["ai_summary"] = {"text": text, "timestamp": timestamp, "signature": signature}
    return text, timestamp
