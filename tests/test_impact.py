from __future__ import annotations

from mw.ingest.depsdev import fetch_dependents
from mw.risk import impact_tier


class FakeClient:
    def get_json(self, url: str):
        assert 'express' in url
        return {
            "dependentCount": 975,
            "directDependentCount": 434,
            "indirectDependentCount": 558,
        }


def test_fetch_dependents():
    result = fetch_dependents(FakeClient(), "npm", "express", "4.21.2")
    assert result == {
        "dependent_count": 975,
        "direct_dependent_count": 434,
        "indirect_dependent_count": 558,
    }


def test_impact_tiers():
    assert impact_tier(1000) == "critical"
    assert impact_tier(100) == "high"
    assert impact_tier(10) == "medium"
    assert impact_tier(1) == "low"
    assert impact_tier(None) == "unknown"


def test_enrich_impact_falls_back_to_previous_version(tmp_path, monkeypatch):
    from mw import db, pipeline
    from mw.config import load_config
    from mw.models import Package, Version

    cfg = load_config()
    cfg.db_path = tmp_path / "impact.sqlite"
    cfg.data_dir = tmp_path
    conn = db.connect(cfg.db_path)
    db.init_db(conn)
    db.upsert_packages(conn, [Package(system="npm", name="pkg", downloads_weekly=10)])
    db.upsert_versions(conn, [
        Version(system="npm", name="pkg", version="2.0.0", published_at="2026-01-02"),
        Version(system="npm", name="pkg", version="1.0.0", published_at="2026-01-01"),
    ])
    conn.commit()
    conn.close()

    calls = []
    def fake_fetch(client, system, name, version):
        calls.append(version)
        if version == "1.0.0":
            return {"dependent_count": 5, "direct_dependent_count": 2, "indirect_dependent_count": 3}
        return None

    monkeypatch.setattr(pipeline.depsdev, "fetch_dependents", fake_fetch)
    result = pipeline.enrich_impact(cfg, limit=1)
    assert result["updated"] == 1
    assert calls == ["2.0.0", "1.0.0"]
    conn = db.connect(cfg.db_path)
    row = db.get_impact(conn, "npm", "pkg")
    assert row["version"] == "1.0.0"
    conn.close()
