from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, relative: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / relative)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


INTAKE = _load("intake_v6_labels", "scripts/intake_v6_labels.py")
HOLDOUT = _load("build_holdout", "scripts/build_holdout.py")


def _range_entry(events):
    return {
        "package": {"name": "pkg", "ecosystem": "npm"},
        "ranges": [{"type": "SEMVER", "events": events}],
    }


def test_range_only_entry_matches_current_version():
    entry = _range_entry([{"introduced": "0"}])
    assert entry["package"]["name"] == "pkg"
    assert INTAKE.matches_current_version(entry, "npm", "pkg", "0.0.1") is True


def test_range_entry_stops_at_fixed_version():
    entry = _range_entry([{"introduced": "0"}, {"fixed": "0.0.1"}])
    assert INTAKE.matches_current_version(entry, "npm", "pkg", "0.0.1") is False


def test_explicit_versions_entry():
    entry = {"package": {"name": "pkg", "ecosystem": "npm"}, "versions": ["1.0.0"]}
    assert INTAKE.matches_current_version(entry, "npm", "pkg", "1.0.0") is True
    assert INTAKE.matches_current_version(entry, "npm", "pkg", "1.0.1") is False


def test_holdout_extracts_range_only_label():
    rows = [{
        "id": "MAL-2026-21427",
        "published": "2026-12-07T18:22:14Z",
        "ecosystem": "npm",
        "affected": [_range_entry([{"introduced": "0"}])],
    }]
    labels = HOLDOUT.extract_labels(rows, {("npm", "pkg"): "0.0.1"})
    assert len(labels) == 1
    assert labels[0]["package"] == "pkg"
    assert labels[0]["affected_versions"] == []


def test_holdout_skips_package_at_fixed_version():
    rows = [{
        "id": "MAL-2026-21427",
        "published": "2026-12-07T18:22:14Z",
        "ecosystem": "npm",
        "affected": [_range_entry([{"introduced": "0"}, {"fixed": "0.0.1"}])],
    }]
    assert HOLDOUT.extract_labels(rows, {("npm", "pkg"): "0.0.1"}) == []


def test_new_label_records_reports_only_unseen_ids():
    existing = [{"id": "MAL-2026-21427", "affected": []}]
    selected = [
        {"id": "MAL-2026-21427", "affected": []},
        {"id": "MAL-2026-99999", "affected": []},
    ]
    added = INTAKE.new_label_records(selected, existing)
    assert [item["id"] for item in added] == ["MAL-2026-99999"]
    assert INTAKE.new_label_records(selected, []) == selected


def test_freeze_snapshot_allows_same_path(tmp_path):
    db = tmp_path / "maintainerwatch.sqlite"
    db.write_bytes(b"snapshot")
    HOLDOUT.freeze_snapshot(db, db)
    assert db.read_bytes() == b"snapshot"
    dest = tmp_path / "copy.sqlite"
    HOLDOUT.freeze_snapshot(db, dest)
    assert dest.read_bytes() == b"snapshot"


def test_build_holdout_marks_manifest_frozen(tmp_path):
    out = tmp_path / "v6"
    out.mkdir()
    (out / "manifest.json").write_text(
        json.dumps({"status": "awaiting_labels", "frozen": False}),
        encoding="utf-8",
    )
    HOLDOUT.mark_manifest_frozen(out, 3, 9)
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["status"] == "frozen"
    assert manifest["frozen"] is True
    assert manifest["labels"] == 3
    assert manifest["controls"] == 9
    HOLDOUT.mark_manifest_frozen(tmp_path / "missing", 1, 1)
