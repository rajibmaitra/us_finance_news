from __future__ import annotations

from datetime import date
from typing import Dict, Optional

CONCEPTS: list[Dict[str, str]] = [
    {
        "title": "Emergency Fund",
        "summary": (
            "Setting aside 3–6 months of essential expenses in cash protects a household from job loss or medical bills. "
            "Keeping the money in a high-yield savings account keeps it accessible without risking heavy losses."
        ),
        "why_it_matters": "Prevents families from turning to high-interest debt when life surprises arrive.",
    },
    {
        "title": "Inflation vs. Purchasing Power",
        "summary": (
            "Inflation means the same basket of goods costs more each year. If wages or savings do not grow as fast, "
            "a family's purchasing power shrinks."
        ),
        "why_it_matters": "Helps people understand why raises or interest on savings must at least match inflation to stay even.",
    },
    {
        "title": "Compound Interest",
        "summary": (
            "Compound interest occurs when interest is paid on both the original amount and on past interest earnings. "
            "The earlier someone saves or invests, the more time compounding has to multiply their money."
        ),
        "why_it_matters": "Explains why starting retirement savings in your 20s can be far more powerful than waiting a decade.",
    },
    {
        "title": "Debt-to-Income Ratio",
        "summary": (
            "Lenders divide your monthly debt payments by your monthly income to find this ratio. Lower ratios signal "
            "you can comfortably handle new loans; high ratios can mean stress during economic shocks."
        ),
        "why_it_matters": "Guides households on how much debt is safe relative to their paycheck.",
    },
    {
        "title": "Dollar-Cost Averaging",
        "summary": (
            "Investing a fixed amount on a regular schedule, regardless of market swings, reduces the risk of buying only "
            "when prices are high."
        ),
        "why_it_matters": "Helps long-term savers stay disciplined and avoid emotional timing mistakes.",
    },
    {
        "title": "Credit Utilization",
        "summary": (
            "Credit scores track how much of your available credit lines you currently use. Staying below about 30% "
            "signals responsible borrowing."
        ),
        "why_it_matters": "A low utilization rate can keep borrowing costs down on future loans or mortgages.",
    },
    {
        "title": "Diversification",
        "summary": (
            "Spreading investments across different assets (stocks, bonds, cash, real estate) keeps one bad day in a single "
            "market from derailing long-term goals."
        ),
        "why_it_matters": "Reduces the chance that a family's college or retirement fund hinges on one company or sector.",
    },
]


def get_daily_concept(current_date: Optional[date] = None) -> Dict[str, str]:
    """Return a deterministic concept based on the calendar date."""
    today = current_date or date.today()
    if not CONCEPTS:
        return {
            "title": "Financial Literacy",
            "summary": "Learn the basics of saving, budgeting, and investing to stay resilient.",
            "why_it_matters": "Informed decisions lower stress when the economy shifts.",
        }

    index = today.toordinal() % len(CONCEPTS)
    concept = CONCEPTS[index]
    return {**concept, "date_label": today.strftime("%B %d, %Y")}
