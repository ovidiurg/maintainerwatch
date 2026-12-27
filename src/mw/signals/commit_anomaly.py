from __future__ import annotations

from collections import Counter

from ..models import SignalEvidence
from .base import Context, clamp, days_between, now_utc, parse_ts
from .commit_history import load_author_commits

WINDOW_DAYS = 90
NEW_AUTHOR_DAYS = 90
MIN_COMMITS = 5
MIN_HISTORY_COMMITS = 10
MIN_HISTORY_RATIO = 0.1
MIN_PREVIOUS_COMMITS = 5


def compute(ctx: Context) -> SignalEvidence:
    reference = parse_ts(ctx.as_of) if ctx.as_of else now_utc()
    if reference is None:
        reference = now_utc()

    commits, _, ignored = load_author_commits(ctx, reference)
    if len(commits) < MIN_COMMITS:
        return SignalEvidence(
            value=0.0,
            applicable=False,
            evidence={"reason": "fewer than 5 commits", "ignored_authors": ignored},
        )

    history_span = days_between(commits[0][0], reference)
    if history_span < 180:
        return SignalEvidence(
            value=0.0,
            applicable=False,
            evidence={
                "reason": "commit history shorter than 180 days",
                "history_span_days": round(history_span, 1),
                "ignored_authors": ignored,
            },
        )

    window = [
        item for item in commits
        if days_between(item[0], reference) <= WINDOW_DAYS
    ]
    if len(window) < MIN_COMMITS:
        return SignalEvidence(
            value=0.0,
            applicable=False,
            evidence={"reason": "fewer than 5 commits in the last 90 days"},
        )

    historical = [
        item for item in commits
        if days_between(item[0], reference) > NEW_AUTHOR_DAYS
    ]
    if (
        len(historical) < MIN_HISTORY_COMMITS
        or len(historical) < len(window) * MIN_HISTORY_RATIO
    ):
        return SignalEvidence(
            value=0.0,
            applicable=False,
            evidence={
                "reason": "insufficient historical commit baseline",
                "historical_commits": len(historical),
                "recent_commits": len(window),
                "history_span_days": round(history_span, 1),
                "ignored_authors": ignored,
            },
        )

    first_seen: dict[str, object] = {}
    for when, author, _ in commits:
        first_seen.setdefault(author, when)
    known_maintainers = {author for _, author, is_maintainer in commits if is_maintainer}
    new_authors = {
        author
        for author, when in first_seen.items()
        if days_between(when, reference) <= NEW_AUTHOR_DAYS
        and author not in known_maintainers
    }

    new_commits = [item for item in window if item[1] in new_authors]
    new_share = len(new_commits) / len(window)
    new_value = clamp((new_share - 0.5) / 0.5)

    last_30 = sum(1 for when, _, _ in window if days_between(when, reference) <= 30)
    previous = [
        when
        for when, _, _ in commits
        if 30 < days_between(when, reference) <= 120
    ]
    previous_avg_30 = len(previous) / 3.0
    if len(previous) < MIN_PREVIOUS_COMMITS:
        burst_ratio = 0.0
        burst_value = 0.0
    else:
        burst_ratio = (last_30 / previous_avg_30) if previous_avg_30 else float(last_30)
        burst_value = (
            clamp((burst_ratio - 2.0) / 4.0) if last_30 >= 10 else 0.0
        )

    counts = Counter(author for _, author, _ in window)
    top_share = max(counts.values()) / len(window) if counts else 0.0

    value = clamp(max(new_value, burst_value))
    return SignalEvidence(
        value=value,
        evidence={
            "commits_window": len(window),
            "historical_commits": len(historical),
            "new_authors": sorted(new_authors),
            "new_author_share": round(new_share, 3),
            "new_author_value": round(new_value, 3),
            "last_30_days": last_30,
            "previous_30_day_avg": round(previous_avg_30, 2),
            "burst_ratio": round(burst_ratio, 2),
            "burst_value": round(burst_value, 3),
            "top_author_share": round(top_share, 3),
            "history_span_days": round(history_span, 1),
            "ignored_authors": ignored,
        },
    )
