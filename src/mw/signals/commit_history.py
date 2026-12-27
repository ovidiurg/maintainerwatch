from __future__ import annotations

import re
from datetime import datetime

from .. import db
from ..resolve import canonical
from .base import Context, parse_ts

PLACEHOLDER_AUTHORS = {"unknown", "admin@admin.example.org", "web-flow"}
IDENTITY_PREFIXES = {
    "github", "gitlab", "keybase", "npm", "pypi", "crates", "maven",
    "twitter", "dns", "generic_web_site", "source_repo",
}


def bare_identity(value: str | None) -> str:
    text = str(value or "").strip().lower()
    if "://" in text:
        return text
    if ":" in text:
        prefix, rest = text.split(":", 1)
        if prefix in IDENTITY_PREFIXES:
            return rest
    return text


def _automation_checker(ctx: Context):
    identities = {
        str(item).strip().lower()
        for item in (ctx.automation_identities or [])
        if item
    }
    patterns = []
    for item in ctx.automation_patterns or []:
        try:
            patterns.append(re.compile(item, re.IGNORECASE))
        except re.error:
            continue

    def is_automation(value: str | None) -> bool:
        if not value:
            return False
        key = str(value).strip().lower()
        return key in identities or any(pattern.search(key) for pattern in patterns)

    return is_automation


def _known_maintainers(ctx: Context) -> set[str]:
    known: set[str] = set()
    for row in db.get_maintainers(ctx.conn, ctx.system, ctx.name):
        raw = str(row["identity"] or "").strip().lower()
        if raw:
            known.add(raw)
            known.add(bare_identity(raw))
    if not known:
        return known
    links = ctx.conn.execute(
        "SELECT id_a, id_b FROM identity_links WHERE system=? AND name=?",
        (ctx.system, ctx.name),
    ).fetchall()
    changed = True
    while changed:
        changed = False
        for row in links:
            left = str(row["id_a"] or "").strip().lower()
            right = str(row["id_b"] or "").strip().lower()
            if not left or not right:
                continue
            aliases = {left, right, bare_identity(left), bare_identity(right)}
            if aliases & known and not aliases <= known:
                known |= aliases
                changed = True
    return known


def _author_identity(ctx: Context, row, is_automation):
    login = str(row["author_login"] or "").strip()
    email = str(row["author_email"] or "").strip().lower()
    raw = login or email
    if not raw:
        return None, "placeholder"
    lowered = raw.lower()
    if lowered in PLACEHOLDER_AUTHORS or bare_identity(lowered) in PLACEHOLDER_AUTHORS:
        return None, "placeholder"
    if is_automation(lowered):
        return None, "automation"
    if login:
        identity = bare_identity(canonical(f"github:{login.lower()}", ctx.identity_mapping))
    else:
        identity = bare_identity(canonical(lowered, ctx.identity_mapping))
    if not identity or identity in PLACEHOLDER_AUTHORS:
        return None, "placeholder"
    if is_automation(identity):
        return None, "automation"
    return identity, None


def load_author_commits(ctx: Context, reference: datetime):
    is_automation = _automation_checker(ctx)
    known = _known_maintainers(ctx)
    commits: list[tuple[datetime, str, bool]] = []
    ignored = {"automation": 0, "placeholder": 0}
    for row in db.get_commits(ctx.conn, ctx.system, ctx.name):
        when = parse_ts(row["committed_at"])
        if when is None or when > reference:
            continue
        identity, reason = _author_identity(ctx, row, is_automation)
        if identity is None:
            ignored[reason] = ignored.get(reason, 0) + 1
            continue
        commits.append((when, identity, identity in known))
    commits.sort(key=lambda item: item[0])
    return commits, known, ignored
