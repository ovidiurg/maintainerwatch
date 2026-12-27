from __future__ import annotations

from collections import Counter

from .. import db
from ..models import SignalEvidence
from .base import Context, days_between, now_utc, parse_ts
from .commit_history import load_author_commits

MIN_COMMITS = 10
MIN_SPAN_DAYS = 180
MIN_HISTORY_COMMITS = 10
MIN_HISTORY_RATIO = 0.1
RECENT_DAYS = 90


def compute(ctx: Context) -> SignalEvidence:
    reference = parse_ts(ctx.as_of) if ctx.as_of else now_utc()
    if reference is None:
        reference = now_utc()
    commits, _, ignored = load_author_commits(ctx, reference)
    if len(commits) < MIN_COMMITS:
        return SignalEvidence(
            value=0.0, applicable=False,
            evidence={"reason": "fewer than 10 commits", "ignored_authors": ignored},
        )
    span = days_between(commits[0][0], reference)
    if span < MIN_SPAN_DAYS:
        return SignalEvidence(
            value=0.0, applicable=False,
            evidence={
                "reason": "commit history shorter than 180 days",
                "span_days": round(span, 1),
                "ignored_authors": ignored,
            },
        )

    recent = [
        (when, author, is_maintainer)
        for when, author, is_maintainer in commits
        if days_between(when, reference) <= RECENT_DAYS
    ]
    historical = [
        (when, author, is_maintainer)
        for when, author, is_maintainer in commits
        if days_between(when, reference) > RECENT_DAYS
    ]
    if (
        len(historical) < MIN_HISTORY_COMMITS
        or len(historical) < len(recent) * MIN_HISTORY_RATIO
    ):
        return SignalEvidence(
            value=0.0, applicable=False,
            evidence={
                "reason": "insufficient historical commit baseline",
                "historical_commits": len(historical),
                "recent_commits": len(recent),
                "span_days": round(span, 1),
                "ignored_authors": ignored,
            },
        )
    if len(recent) < 5:
        return SignalEvidence(
            value=0.0, applicable=False,
            evidence={"reason": "insufficient recent/historical commits"},
        )

    recent_counts = Counter(author for _, author, _ in recent)
    historical_counts = Counter(author for _, author, _ in historical)
    recent_top, recent_count = recent_counts.most_common(1)[0]
    historical_top, historical_count = historical_counts.most_common(1)[0]
    recent_share = recent_count / len(recent)
    historical_share = historical_count / len(historical)
    recent_is_maintainer = any(
        is_maintainer for _, author, is_maintainer in recent if author == recent_top
    )

    if (
        not recent_is_maintainer
        and recent_top not in historical_counts
        and recent_share >= 0.5
    ):
        return SignalEvidence(
            value=0.9,
            evidence={
                "reason": "new top author dominates recent commits",
                "recent_top": recent_top,
                "recent_share": round(recent_share, 3),
                "historical_top": historical_top,
                "historical_commits": len(historical),
                "ignored_authors": ignored,
            },
        )
    if (
        not recent_is_maintainer
        and historical_top != recent_top
        and historical_share >= 0.5
        and recent_share >= 0.5
    ):
        return SignalEvidence(
            value=0.7,
            evidence={
                "reason": "main author handover",
                "recent_top": recent_top,
                "recent_share": round(recent_share, 3),
                "historical_top": historical_top,
                "historical_share": round(historical_share, 3),
                "historical_commits": len(historical),
                "ignored_authors": ignored,
            },
        )
    maintainers = db.get_maintainers(ctx.conn, ctx.system, ctx.name)
    if len(maintainers) <= 1 and span >= 365:
        return SignalEvidence(
            value=0.3,
            evidence={
                "reason": "single registered maintainer on a long-lived project",
                "maintainer_count": len(maintainers),
                "span_days": round(span, 1),
            },
        )
    return SignalEvidence(
        value=0.0,
        applicable=False,
        evidence={"reason": "no continuity anomaly"},
    )
