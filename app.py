import os

from dotenv import load_dotenv
from flask import Flask, flash, render_template

from providers.models import MarketSnapshot
from services.context_manager import collect_market_snapshot, collect_news_sections
from services.economic_indicators import collect_economic_indicators
from services.literacy import get_daily_concept
from services.summarizer import summarize_ai_news, summarize_news

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-secret")


@app.route("/", methods=["GET"])
def index():
    combined_news = {"sections": [], "updated_at": None}
    summary = ""
    summary_timestamp = None
    ai_summary = ""
    ai_summary_timestamp = None
    daily_concept = get_daily_concept()
    support_url = os.getenv("SUPPORT_URL")
    macro_indicators = []
    real_estate_snapshot = []

    try:
        combined_news = collect_news_sections()
    except RuntimeError as exc:
        flash(str(exc), "error")

    try:
        market_snapshot = collect_market_snapshot()
    except RuntimeError as exc:
        flash(str(exc), "error")
        market_snapshot = MarketSnapshot(entries=[], updated_at=None)

    try:
        indicator_bundle = collect_economic_indicators()
        macro_indicators = indicator_bundle.get("macro", [])
        real_estate_snapshot = indicator_bundle.get("real_estate", [])
    except RuntimeError as exc:
        flash(str(exc), "error")

    ai_section = None
    if combined_news:
        sections = combined_news.get("sections") or []
        ai_section = next((section for section in sections if section.slug == "ai-tech"), None)

        try:
            summary, summary_timestamp = summarize_news(combined_news, market_snapshot)
        except Exception as exc:  # pragma: no cover - API failure path
            flash("Unable to generate AI summary. Check API keys and quota.", "error")
            app.logger.exception("OpenAI summarization error: %s", exc)

        if ai_section and ai_section.items:
            try:
                ai_summary, ai_summary_timestamp = summarize_ai_news(ai_section)
            except Exception as exc:  # pragma: no cover - API failure path
                flash("Unable to generate AI tech briefing.", "error")
                app.logger.exception("AI tech summarization error: %s", exc)

    return render_template(
        "index.html",
        news=combined_news,
        market_snapshot=market_snapshot,
        summary=summary,
        summary_timestamp=summary_timestamp,
        ai_summary=ai_summary,
        ai_summary_timestamp=ai_summary_timestamp,
        daily_concept=daily_concept,
        support_url=support_url,
        macro_indicators=macro_indicators,
        real_estate_snapshot=real_estate_snapshot,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)), debug=False)
