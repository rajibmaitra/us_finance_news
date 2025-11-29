from datetime import datetime, timedelta, timezone

import yfinance as yf

from providers.models import MarketEntry, MarketSnapshot


class YFinanceMarketProvider:
    def __init__(self, symbols: list[dict], lookback_days: int = 200):
        self.symbols = symbols
        self.lookback_days = lookback_days

    def fetch(self) -> MarketSnapshot:
        end = datetime.now(timezone.utc)
        start = end - timedelta(days=self.lookback_days)

        entries: list[MarketEntry] = []
        for meta in self.symbols:
            symbol = meta["symbol"]
            label = meta["label"]
            try:
                hist = yf.download(symbol, start=start, end=end, progress=False, auto_adjust=False)
            except Exception as exc:  # pragma: no cover
                entries.append(MarketEntry(symbol=symbol, label=label, error=str(exc)))
                continue

            closes = hist["Close"].dropna() if not hist.empty else []
            if len(closes) == 0:
                entries.append(MarketEntry(symbol=symbol, label=label, error="No price data"))
                continue

            last_close = float(closes.iloc[-1])
            ma100 = float(closes[-100:].mean()) if len(closes) >= 100 else None
            pct_change = None
            if len(closes) >= 100:
                price_ago = float(closes.iloc[-100])
                pct_change = (last_close - price_ago) / price_ago * 100 if price_ago else None

            ma_trend = None
            if len(closes) >= 105 and ma100 is not None:
                ma_prev = float(closes[-105:-5].mean())
                ma_trend = ma100 - ma_prev

            entries.append(
                MarketEntry(
                    symbol=symbol,
                    label=label,
                    last_close=last_close,
                    ma100=ma100,
                    pct_change_100d=pct_change,
                    ma_trend=ma_trend,
                )
            )

        return MarketSnapshot(entries=entries, updated_at=end)
