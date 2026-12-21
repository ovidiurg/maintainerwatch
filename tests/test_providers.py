from __future__ import annotations

import json

from mw import db, providers
from mw.models import Package, RepoStats, Version


def test_provider_context_confirms_advisory_and_findings(tmp_path):
    conn = db.connect(tmp_path / "providers.sqlite")
    db.init_db(conn)
    db.upsert_packages(conn, [Package(system="npm", name="pkg")])
    db.upsert_versions(conn, [
        Version(system="npm", name="pkg", version="1.0.0", published_at="2026-01-01T00:00:00Z"),
    ])
    db.upsert_osv(conn, [(
        "npm", "pkg", "MAL-2026-1", "high", "2026-01-02T00:00:00Z",
        json.dumps([{"package": {"ecosystem": "npm", "name": "pkg"}, "versions": ["1.0.0"]}]),
        "malicious", None,
    )])
    db.upsert_findings(conn, [(
        "npm", "pkg", "1.0.0",
        json.dumps({"requestedVersion": {"findings": [{"type": "MALICIOUS", "risk": "RISK_HIGH"}]}}),
        "2026-01-03",
    )])
    db.upsert_repo_stats(conn, [RepoStats(system="npm", name="pkg", scorecard_score=3.0)])
    conn.commit()

    result = providers.build_context(conn, "npm", "pkg")
    assert result is not None
    assert result["current_version"] == "1.0.0"
    assert result["osv"]["status"] == "affected"
    assert result["osv"]["score"] == 1.0
    assert result["depsdev"]["status"] == "findings"
    assert result["depsdev"]["score"] == 1.0
    assert result["scorecard"]["status"] == "available"
    assert result["scorecard"]["score"] == 3.0
    assert result["scorecard"]["risk_score"] == 0.5714
    assert result["consensus"]["advisory"] == "confirmed"
    assert result["consensus"]["providers_available"] == 3
    conn.close()


def test_bulk_context_matches_single(tmp_path):
    conn = db.connect(tmp_path / "bulk.sqlite")
    db.init_db(conn)
    db.upsert_packages(conn, [Package(system="npm", name="pkg")])
    db.upsert_versions(conn, [
        Version(system="npm", name="pkg", version="1.0.0", published_at="2026-01-01"),
    ])
    conn.commit()
    single = providers.build_context(conn, "npm", "pkg")
    bulk = providers.bulk_context(conn, [("npm", "pkg")])[("npm", "pkg")]
    assert single == bulk
    conn.close()


def test_bulk_context_matches_single_with_scorecard_history(tmp_path):
    conn = db.connect(tmp_path / "bulk-trend.sqlite")
    db.init_db(conn)
    db.upsert_packages(conn, [Package(system="npm", name="pkg")])
    db.upsert_repo_stats(conn, [RepoStats(system="npm", name="pkg", scorecard_score=5.0)])
    conn.executemany(
        "INSERT INTO scorecard_history (system,name,observed_at,score,checks_json) "
        "VALUES (?,?,?,?,?)",
        [
            ("npm", "pkg", "2026-01-01T00:00:00+00:00", 3.0, "[]"),
            ("npm", "pkg", "2026-02-01T00:00:00+00:00", 4.0, "[]"),
            ("npm", "pkg", "2026-03-01T00:00:00+00:00", 5.0, '[{"score": 0}]'),
        ],
    )
    conn.commit()

    single = providers.build_context(conn, "npm", "pkg")
    bulk = providers.bulk_context(conn, [("npm", "pkg")])[("npm", "pkg")]
    assert single == bulk
    trend = single["scorecard"]["trend"]
    assert trend["observations"] == 3
    assert trend["latest"] == 5.0
    assert trend["previous"] == 4.0
    assert trend["delta"] == 1.0
    assert trend["latest_at"] == "2026-03-01T00:00:00+00:00"
    conn.close()


def _assemble(osv_status, finding_types):
    return providers._assemble_context(
        "npm",
        "pkg",
        "1.0.0",
        {
            "status": osv_status,
            "score": 0.0,
            "current_version": "1.0.0",
            "advisories": [],
            "reason": None,
        },
        {
            "status": "findings" if finding_types else "none",
            "score": 0.2 if finding_types else 0.0,
            "version": "1.0.0",
            "finding_types": finding_types,
            "risks": [],
            "findings": [{"type": name} for name in finding_types],
        },
        {
            "status": "available",
            "score": 5.0,
            "risk_score": 0.2857,
            "failed_checks": [],
            "trend": {},
        },
    )


def test_consensus_deprecated_finding_is_not_conflict():
    result = _assemble("not_affected", ["DEPRECATED"])
    assert result["consensus"]["advisory"] == "none"
    assert result["consensus"]["conflicts"] == []


def test_consensus_vulnerable_finding_conflicts_with_osv():
    result = _assemble("not_affected", ["VULNERABLE"])
    assert result["consensus"]["advisory"] == "conflict"
    assert result["consensus"]["conflicts"] == [
        "deps.dev vulnerable; OSV reports not affected"
    ]


def test_consensus_malicious_finding_confirms_and_records_conflict():
    result = _assemble("not_affected", ["MALICIOUS"])
    assert result["consensus"]["advisory"] == "confirmed"
    assert result["consensus"]["conflicts"] == [
        "deps.dev malicious; OSV does not confirm current version"
    ]


def test_provider_context_without_data_is_none(tmp_path):
    conn = db.connect(tmp_path / "providers-empty.sqlite")
    db.init_db(conn)
    db.upsert_packages(conn, [Package(system="npm", name="pkg")])
    conn.commit()
    result = providers.build_context(conn, "npm", "pkg")
    assert result is not None
    assert result["osv"]["status"] == "none"
    assert result["depsdev"]["status"] == "unavailable"
    assert result["consensus"]["advisory"] == "none"
    conn.close()
