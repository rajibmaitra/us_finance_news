## US Finance & Economic Briefing

A Flask web app that fetches the latest US business headlines (via NewsAPI) and generates a concise AI digest describing what’s happening right now in the US financial and economic landscape.

### Features
- Modular provider system under `providers/` (NewsAPI, Fed RSS, FinancialModelingPrep, yfinance) so you can swap/extend sources quickly—ideal for experimenting with MCP resource providers later.
- Adds a 100-day moving-average market snapshot (S&P 500, S&P 100, Dollar Index, ACWI, Gold, Bitcoin) alongside top US business headlines, latest Federal Reserve press releases, and optional stock-specific headlines every ~10 minutes with caching.
- Uses OpenAI’s Responses API to produce a short analyst-style briefing, cached alongside timestamps so readers know when it was last refreshed.
- Single-page dashboard with refresh button, last-updated badges, and expandable sections.
- Dedicated AI technology section surfaces datacenter build-outs, chip spending, and other AI-infrastructure headlines, paired with a bespoke AI-written briefing.
- Economic indicator cards show CPI, inflation, employment, and Fed funds trends using live FRED data, plus a real-estate–specific snapshot (mortgage rates, home/commercial prices).
- Daily Financial Literacy Corner delivers an easy-to-grasp concept (compound interest, inflation, etc.) with plain-language context for households.
- Optional support link lets readers leave a quick tip (PayPal, Buy Me a Coffee, Stripe checkout, etc.) to offset API/hosting costs.

### Customize sources
- News providers live in `providers/news/`. Update `registry.py` to enable/disable or add new classes (e.g., Treasury RSS, BLS calendar). Each provider only needs to return a list of `NewsItem`s.
- Market snapshot definitions live in `providers/market/registry.py`. Adjust the `SYMBOLS` list or drop in another provider module if you want different analytics (forex baskets, yields, etc.).
- This registry-style setup mirrors a Model Context Protocol resource catalog, so you can eventually expose each provider as an MCP resource without reworking the Flask app.

### Prerequisites
- Python 3.9+
- OpenAI API key with access to `gpt-4.1-mini` (or adjust `OPENAI_MODEL`).
- NewsAPI key (https://newsapi.org/).
- Optional: FinancialModelingPrep API key for ticker-specific news.

### Setup
```bash
git clone https://github.com/<you>/<repo>.git
cd <repo>/us_finance_news
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill in real keys
flask --app app run         # visit http://127.0.0.1:5000
```

### Deployment (Railway)
1. Push the repo to GitHub (keep `.env` local).
2. Create a new Railway service, connect the repo, set build command to `pip install -r requirements.txt`.
3. Set start command to `cd us_finance_news && gunicorn app:app`.
4. Add environment variables in Railway → Variables (`OPENAI_API_KEY`, `OPENAI_MODEL`, `NEWSAPI_KEY`, `FMP_API_KEY`, `FOCUS_TICKERS`, `FED_RSS_URL`, `FLASK_SECRET_KEY` as needed).
5. Deploy; the app binds to `$PORT` automatically.

### Environment Variables
- `OPENAI_API_KEY` – required.
- `OPENAI_MODEL` – optional (default `gpt-4.1-mini`).
- `NEWSAPI_KEY` – required to pull business headlines.
- `AI_TECH_QUERY` – optional override for the AI infrastructure NewsAPI query (defaults to a curated blend of AI investment/datacenter terms).
- `FRED_API_KEY` – required for CPI/employment/real-estate indicators sourced from the St. Louis Fed API.
- `FMP_API_KEY` – optional; enables stock/ticker news via FinancialModelingPrep.
- `FOCUS_TICKERS` – comma-separated tickers (default `SPY,QQQ`) for the stock news endpoint.
- `FED_RSS_URL` – optional override for Federal Reserve RSS feed.
- `FLASK_SECRET_KEY` – for session/flash security.
- `SUPPORT_URL` – optional; set to a PayPal/BMC/Stripe tip link to show the support button in the UI.

### Notes
- NewsAPI terms allow displaying title/source/excerpt with attribution; do not store or repackage full articles.
- Each provider is isolated (see `providers/news/*.py` and `providers/market/*.py`). Additions only require registering a new provider—ideal groundwork for exposing contexts through the Model Context Protocol in the future.
- Consider adding multiple feeds (Treasury, macro calendars, etc.) or scheduling periodic summaries if you expand the scope.
