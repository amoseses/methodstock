"""Timestamp-aware, transparent headline sentiment scoring.

Finnhub supplies article metadata and timestamps; it does not supply a free
company-news sentiment score. This module applies a fixed phrase lexicon to
the returned headline/summary and normalizes the result to -100..+100.
"""
import re
from datetime import datetime, timezone
from .score_standard import clamp_score, SCORING_VERSION

POSITIVE = {
    "earnings beat": 25, "beats estimates": 25, "raises guidance": 25,
    "guidance raised": 25, "record revenue": 18, "contract win": 18,
    "wins contract": 18, "analyst upgrade": 12, "price target raised": 12,
    "fda approval": 25, "share buyback": 10, "strong demand": 12,
    "profit increase": 18, "margin expansion": 12, "debt reduction": 10,
}
NEGATIVE = {
    "earnings miss": -30, "misses estimates": -25, "cuts guidance": -25,
    "guidance lowered": -25, "revenue decline": -18, "fraud": -40,
    "investigation": -20, "sec probe": -30, "bankruptcy": -50,
    "going concern": -50, "analyst downgrade": -12, "price target cut": -10,
    "fda rejection": -30, "recall": -18, "data breach": -20,
    "weak demand": -12, "profit warning": -25, "accounting restatement": -35,
}
CRITICAL_TERMS = ("bankruptcy", "going concern", "fraud", "sec probe", "accounting scandal")


def parse_timestamp(value):
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc)
    except (TypeError, ValueError):
        return None


def article_sentiment(article):
    text = ((article.get("headline") or "") + " " +
            (article.get("summary") or "")).lower()
    raw = sum(weight for phrase, weight in POSITIVE.items() if phrase in text)
    raw += sum(weight for phrase, weight in NEGATIVE.items() if phrase in text)
    return clamp_score(raw * 2.0)


def score_news(articles, as_of=None):
    if as_of is None:
        as_of = datetime.now(timezone.utc)
    elif isinstance(as_of, str):
        as_of = parse_timestamp(as_of)
    if as_of is None or as_of.tzinfo is None:
        raise ValueError("as_of must be timezone-aware")
    as_of = as_of.astimezone(timezone.utc)
    seen, accepted = set(), []
    weighted_total, weight_total = 0.0, 0.0
    critical = False
    for article in articles or []:
        headline = (article.get("headline") or "").strip()
        published = parse_timestamp(article.get("published_at"))
        if not headline or published is None or published > as_of:
            continue
        identity = article.get("id") or article.get("url") or re.sub(r"\W+", "", headline.lower())
        if identity in seen:
            continue
        seen.add(identity)
        score = article_sentiment(article)
        age_hours = max(0.0, (as_of - published).total_seconds() / 3600.0)
        recency_weight = 0.5 ** (age_hours / 72.0)
        accepted.append({**article, "article_score": score, "recency_weight": recency_weight})
        weighted_total += score * recency_weight
        weight_total += recency_weight
        text = (headline + " " + (article.get("summary") or "")).lower()
        critical = critical or (score < 0 and any(term in text for term in CRITICAL_TERMS))
    available = bool(accepted and weight_total)
    score = clamp_score(weighted_total / weight_total) if available else 0.0
    return {"news_score": score, "news_available": available,
            "scoring_version": SCORING_VERSION, "major_negative": critical,
            "article_count": len(accepted), "articles": accepted,
            "news_status": "ok" if available else "no_timestamped_articles_before_cutoff"}
