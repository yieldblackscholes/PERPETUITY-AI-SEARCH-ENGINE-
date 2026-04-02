"""
Trust Score Engine
Scores 0-100 based on:
- Source diversity (more sources = more trust)
- Cross-source consistency (similar snippets = consensus)
- Platform credibility weights
- Sentiment variance
"""
import re
import numpy as np
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_vader = SentimentIntensityAnalyzer()

# Platform credibility weights
PLATFORM_WEIGHT = {
    "Wikipedia":  1.0,
    "NewsAPI":    0.85,
    "Marketaux":  0.80,
    "Web":        0.60,
    "DuckDuckGo": 0.60,
    "YouTube":    0.50,
}


def _clean(text: str) -> set[str]:
    """Tokenise text into a word set for overlap comparison."""
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    return set(words)


def cross_source_consistency(results: dict) -> float:
    """
    Measures how much sources agree with each other.
    Returns 0.0 (total disagreement) to 1.0 (perfect agreement).
    """
    snippets = []
    for key in ("web", "news", "market"):
        for item in results.get(key, []):
            t = (item.get("title", "") + " " + item.get("snippet", "")).strip()
            if t:
                snippets.append(_clean(t))

    wiki = results.get("wikipedia")
    if wiki:
        snippets.append(_clean(wiki.get("snippet", "")))

    if len(snippets) < 2:
        return 0.5  # not enough data

    overlaps = []
    for i in range(len(snippets)):
        for j in range(i + 1, len(snippets)):
            a, b = snippets[i], snippets[j]
            if a and b:
                jaccard = len(a & b) / len(a | b)
                overlaps.append(jaccard)

    return float(np.mean(overlaps)) if overlaps else 0.5


def sentiment_scores(results: dict) -> list[float]:
    scores = []
    for key in ("web", "news", "market"):
        for item in results.get(key, []):
            # Use pre-computed score if available (Marketaux)
            pre = item.get("sentiment_score")
            if pre is not None:
                scores.append(float(pre))
                continue
            text = (item.get("title", "") + " " + item.get("snippet", "")).strip()
            if text:
                scores.append(_vader.polarity_scores(text)["compound"])
    return scores


def source_diversity_score(results: dict) -> float:
    """How many different platforms contributed results."""
    active = 0
    if results.get("web"):        active += 1
    if results.get("news"):       active += 1
    if results.get("wikipedia"):  active += 1
    if results.get("youtube"):    active += 1
    if results.get("market"):     active += 1
    return active / 5.0


def calculate_trust(results: dict) -> dict:
    """
    Returns full trust breakdown dict:
    {
      score: int 0-100,
      label: str,
      color: str,
      consistency: float,
      diversity: float,
      sentiment_avg: float,
      sentiment_label: str,
      total_sources: int,
      conflict_flag: bool,
    }
    """
    consistency = cross_source_consistency(results)
    diversity   = source_diversity_score(results)
    scores      = sentiment_scores(results)
    sent_avg    = float(np.mean(scores)) if scores else 0.0
    sent_var    = float(np.var(scores))  if scores else 0.0

    # Count total results
    total = (
        len(results.get("web", []))
        + len(results.get("news", []))
        + len(results.get("market", []))
        + len(results.get("youtube", []))
        + (1 if results.get("wikipedia") else 0)
    )

    # Score formula
    consistency_pts = consistency * 35       # max 35
    diversity_pts   = diversity * 30         # max 30
    volume_pts      = min(20, total * 2)     # max 20
    stability_pts   = max(0, 15 - int(sent_var * 30))  # max 15, penalise high variance

    raw = consistency_pts + diversity_pts + volume_pts + stability_pts
    score = max(0, min(100, int(raw)))

    # Conflict detection: high variance + low consistency
    conflict = sent_var > 0.15 and consistency < 0.08

    if score >= 75:
        label, color = "High Confidence ✅", "#22c55e"
    elif score >= 50:
        label, color = "Moderate Confidence ⚠️", "#f59e0b"
    elif score >= 30:
        label, color = "Low Confidence ❌", "#ef4444"
    else:
        label, color = "Insufficient Data 🔍", "#64748b"

    if sent_avg >= 0.3:
        sent_label = "Very Positive 🟢"
    elif sent_avg >= 0.1:
        sent_label = "Positive 🟡"
    elif sent_avg <= -0.3:
        sent_label = "Very Negative 🔴"
    elif sent_avg <= -0.1:
        sent_label = "Negative 🟠"
    else:
        sent_label = "Neutral ⚪"

    return {
        "score":          score,
        "label":          label,
        "color":          color,
        "consistency":    round(consistency, 3),
        "diversity":      round(diversity, 2),
        "sentiment_avg":  round(sent_avg, 3),
        "sentiment_label": sent_label,
        "total_sources":  total,
        "conflict_flag":  conflict,
        "scores":         scores,
    }
