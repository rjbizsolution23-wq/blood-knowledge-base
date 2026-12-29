"""Unit tests for the Blood Lang Brain (SQLite FTS5, lookups, progress persistence, MCP registration)."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

BRAIN_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BRAIN_DIR))

import brain_engine as be  # noqa: E402
import mcp_brain_server as mbs  # noqa: E402


def test_build_brain_and_counts(tmp_path: Path) -> None:
    db = tmp_path / "test_blood.db"
    stats = be.build_brain(preserve_user_data=True, db_path=db)
    assert stats["chunks_indexed"] > 100
    assert stats["error_codes"] >= 70
    assert stats["packages"] >= 80
    assert stats["papers"] == 15
    assert stats["mastery_modules"] == 12


def test_ask_brain_and_punctuation_sanitization(tmp_path: Path) -> None:
    db = tmp_path / "test_blood.db"
    be.build_brain(db_path=db)

    res = be.ask_brain("needs provide MemFs", limit=5, db_path=db)
    assert res["count"] > 0

    for tricky in ["std.sys.Fs", "@derive(std.Json)", "A -> B", "v[i]", 'foo:"bar"*']:
        out = be.ask_brain(tricky, limit=3, db_path=db)
        assert isinstance(out, dict)
        assert "results" in out


def test_lookup_error_and_packages(tmp_path: Path) -> None:
    db = tmp_path / "test_blood.db"
    be.build_brain(db_path=db)

    err = be.lookup_error("live_view", db_path=db)
    assert err["exact"] is True
    assert err["matches"][0]["code"] == "live_view"
    assert err["matches"][0]["fix"]

    pkg = be.lookup_package("bsqlite", db_path=db)
    assert pkg["exact"] is True
    assert pkg["matches"][0]["name"] == "bsqlite"

    tls = be.lookup_package("tls", db_path=db)
    assert tls["exact"] is True
    assert tls["matches"][0]["is_unaudited"] == 1


def test_context_pack_respects_budget_and_warns(tmp_path: Path) -> None:
    db = tmp_path / "test_blood.db"
    be.build_brain(db_path=db)

    pack = be.context_pack("zero-mock SQLite HTTP API", max_chars=2500, db_path=db)
    assert len(pack) <= 2500
    assert "unaudited" in pack.lower()
    assert "Blood Context Pack" in pack


def test_progress_persists_across_rebuild(tmp_path: Path) -> None:
    db = tmp_path / "test_blood.db"
    be.build_brain(db_path=db)

    updated = be.log_progress(1, "done", confidence=5, notes="verified locally", db_path=db)
    assert updated["status"] == "done"
    assert updated["confidence"] == 5

    be.build_brain(preserve_user_data=True, db_path=db)
    reloaded = be.get_module(1, db_path=db)
    assert reloaded is not None
    assert reloaded["status"] == "done"
    assert reloaded["notes"] == "verified locally"


def test_mcp_server_registers_all_8_tools() -> None:
    expected = {
        "blood_ask",
        "blood_context_pack",
        "blood_lookup_error",
        "blood_lookup_package",
        "blood_list_papers",
        "blood_get_module",
        "blood_log_progress",
        "blood_study_status",
    }
    tools = asyncio.run(mbs.mcp.list_tools())
    names = {t.name for t in tools}
    assert expected.issubset(names), f"Missing tools: {expected - names}"
