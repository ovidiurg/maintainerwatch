from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_action_sticky_comment_clears_stale_marker():
    action = yaml.safe_load((ROOT / "action.yml").read_text(encoding="utf-8"))
    step = next(s for s in action["runs"]["steps"] if s.get("name") == "Sticky PR summary")
    script = step["with"]["script"]
    assert "deleteComment" in script
    assert "existing.length" in script
    assert "maintainerwatch:pr-summary" in script
