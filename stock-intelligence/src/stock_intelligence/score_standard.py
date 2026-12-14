"""Versioned, bounded scoring rules shared by all strategies.

Both inputs are expressed on the same -100..+100 scale. Scores are
deterministic heuristics, not probabilities or machine-learning predictions.
"""
from __future__ import annotations

SCORING_VERSION = "standard-v1"
SCORE_MIN = -100.0
SCORE_MAX = 100.0
SIGNAL_THRESHOLD = 25.0


def clamp_score(value: float) -> float:
    return float(max(SCORE_MIN, min(SCORE_MAX, float(value))))


def decision_from_score(score: float) -> str:
    score = clamp_score(score)
    if score >= SIGNAL_THRESHOLD:
        return "CALL"
    if score <= -SIGNAL_THRESHOLD:
        return "PUT"
    return "HOLD"


def combined_score(technical_score: float, news_score: float,
                   technical_weight: float = 0.60) -> float:
    if not 0 <= technical_weight <= 1:
        raise ValueError("technical_weight must be between 0 and 1")
    news_weight = 1.0 - technical_weight
    return clamp_score(technical_weight * clamp_score(technical_score)
                       + news_weight * clamp_score(news_score))
