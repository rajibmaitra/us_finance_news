from providers.market.yfinance_provider import YFinanceMarketProvider

SYMBOLS = [
    {"symbol": "^GSPC", "label": "S&P 500"},
    {"symbol": "^OEX", "label": "S&P 100"},
    {"symbol": "DX-Y.NYB", "label": "US Dollar Index"},
    {"symbol": "ACWI", "label": "Global Equities (ACWI)"},
    {"symbol": "GC=F", "label": "Gold Futures"},
    {"symbol": "BTC-USD", "label": "Bitcoin"},
]


def get_market_provider():
    return YFinanceMarketProvider(symbols=SYMBOLS)
