from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

import httpx
from cachetools import TTLCache

from providers.models import EconomicIndicator

FRED_ENDPOINT = "https://api.stlouisfed.org/fred/series/observations"
INDICATOR_LOOKBACK_DAYS = 600
INDICATOR_CACHE = TTLCache(maxsize=1, ttl=600)


IndicatorDef = Dict[str, str]

INDICATOR_DEFINITIONS: List[IndicatorDef] = [
    {
        "slug": "cpi",
        "name": "Consumer Price Index",
        "series_id": "CPIAUCSL",
        "unit": "Index",
        "notes": "Urban consumers, NSA",
    },
    {
        "slug": "inflation",
        "name": "Inflation (YoY)",
        "series_id": "CPIAUCSL",
        "unit": "%",
        "transform": "yoy_percent",
        "notes": "Calculated from CPIAUCSL",
    },
    {
        "slug": "unemployment",
        "name": "Unemployment Rate",
        "series_id": "UNRATE",
        "unit": "%",
        "notes": "Seasonally adjusted",
    },
    {
        "slug": "employment",
        "name": "Nonfarm Payrolls",
        "series_id": "PAYEMS",
        "unit": "M jobs",
        "scale": "millions",
    },
    {
        "slug": "fed_funds",
        "name": "Fed Funds Rate",
        "series_id": "FEDFUNDS",
        "unit": "%",
    },
    {
        "slug": "mortgage_rate",
        "name": "30yr Fixed Mortgage",
        "series_id": "MORTGAGE30US",
        "unit": "%",
    },
    {
        "slug": "home_prices",
        "name": "Case-Shiller Home Price",
        "series_id": "CSUSHPINSA",
        "unit": "Index",
        "notes": "National, SA",
    },
    {
        "slug": "commercial_prices",
        "name": "Commercial Property Price",
        "series_id": "COMREPUSQ159N",
        "unit": "Index",
        "notes": "Moody's/REAL",
    },
]

FEATURED_MACRO_SLUGS = ["cpi", "inflation", "employment", "unemployment", "fed_funds"]
REAL_ESTATE_SLUGS = ["mortgage_rate", "home_prices", "commercial_prices"]


def collect_economic_indicators():
    cached = INDICATOR_CACHE.get("indicators")
    if cached:
        return cached

    api_key = os.getenv("FRED_API_KEY")
    if not api_key:
        raise RuntimeError("FRED_API_KEY missing. Add it to fetch economic indicators.")

    indicators: List[EconomicIndicator] = []
    for definition in INDICATOR_DEFINITIONS:
        indicators.append(_fetch_indicator(definition, api_key))

    payload = {
        "all": indicators,
        "macro": [indicator for indicator in indicators if indicator.slug in FEATURED_MACRO_SLUGS],
        "real_estate": [indicator for indicator in indicators if indicator.slug in REAL_ESTATE_SLUGS],
    }
    INDICATOR_CACHE["indicators"] = payload
    return payload


def _fetch_indicator(definition: IndicatorDef, api_key: str) -> EconomicIndicator:
    params = {
        "series_id": definition["series_id"],
        "api_key": api_key,
        "file_type": "json",
        "observation_start": (datetime.utcnow() - timedelta(days=INDICATOR_LOOKBACK_DAYS)).strftime("%Y-%m-%d"),
    }

    try:
        response = httpx.get(FRED_ENDPOINT, params=params, timeout=10.0)
        response.raise_for_status()
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        return EconomicIndicator(
            slug=definition["slug"],
            name=definition["name"],
            value=None,
            unit=definition.get("unit", ""),
            notes=definition.get("notes"),
            error=f"FRED error {status}. Check API key or series ID.",
        )
    except httpx.HTTPError:
        return EconomicIndicator(
            slug=definition["slug"],
            name=definition["name"],
            value=None,
            unit=definition.get("unit", ""),
            notes=definition.get("notes"),
            error="Unable to reach FRED API. Try again soon.",
        )

    observations = response.json().get("observations", [])
    points = _parse_points(observations)
    if not points:
        return EconomicIndicator(
            slug=definition["slug"],
            name=definition["name"],
            value=None,
            unit=definition.get("unit", ""),
            notes=definition.get("notes"),
            error="No recent data.",
        )

    transform = definition.get("transform")
    latest_date = points[-1][0]
    latest_value: Optional[float] = None
    change_100d: Optional[float] = None
    pct_100d: Optional[float] = None

    if transform == "yoy_percent":
        latest_value = _compute_yoy(points, latest_date)
        past_value = _compute_yoy(points, latest_date - timedelta(days=100))
        if latest_value is not None and past_value is not None:
            change_100d = latest_value - past_value
            pct_100d = change_100d
    else:
        latest_value = _scale_value(points[-1][1], definition)
        past_point = _find_point(points, latest_date - timedelta(days=100))
        if past_point:
            past_value = _scale_value(past_point[1], definition)
            if latest_value is not None and past_value is not None:
                change_100d = latest_value - past_value
                pct_100d = (change_100d / past_value * 100) if past_value else None

    return EconomicIndicator(
        slug=definition["slug"],
        name=definition["name"],
        value=latest_value,
        unit=definition.get("unit", ""),
        change_100d=change_100d,
        pct_change_100d=pct_100d,
        last_updated=latest_date.replace(tzinfo=timezone.utc),
        notes=definition.get("notes"),
    )


def _parse_points(observations: List[Dict[str, str]]) -> List[Tuple[datetime, float]]:
    points: List[Tuple[datetime, float]] = []
    for entry in observations:
        value = entry.get("value")
        if not value or value in (".", "NaN"):
            continue
        try:
            points.append((datetime.fromisoformat(entry["date"]), float(value)))
        except (ValueError, TypeError):
            continue
    points.sort(key=lambda x: x[0])
    return points


def _find_point(points: List[Tuple[datetime, float]], target_date: datetime) -> Optional[Tuple[datetime, float]]:
    eligible = [point for point in points if point[0] <= target_date]
    return eligible[-1] if eligible else None


def _compute_yoy(points: List[Tuple[datetime, float]], reference_date: datetime) -> Optional[float]:
    current_point = _find_point(points, reference_date)
    if not current_point:
        return None
    base_point = _find_point(points, reference_date - timedelta(days=365))
    if not base_point or base_point[1] == 0:
        return None
    return (current_point[1] - base_point[1]) / base_point[1] * 100


def _scale_value(value: float, definition: IndicatorDef) -> float:
    if definition.get("scale") == "millions":
        return value / 1_000_000
    return value
