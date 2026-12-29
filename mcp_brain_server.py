"""
Standalone FastMCP Stdio Server — Blood Lang Brain (8 Tools)
============================================================
Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"Empowering Generational Wealth" — "Knowledge creates options. Systems create freedom."

  1. blood_ask             — BM25 FTS5 search across KB, upstream docs, skills & examples
  2. blood_context_pack    — Compact Smart-Zone Markdown briefing pack for any Blood task
  3. blood_lookup_error    — Exact/fuzzy lookup of Blood checker diagnostic codes
  4. blood_lookup_package  — Lookup first-party packages, authority caps & unaudited warnings
  5. blood_list_papers     — List all 15 verified academic papers & theory pillars
  6. blood_get_module      — Fetch a mastery curriculum module (1-12) with status & lab detail
  7. blood_log_progress    — Record completion status, confidence (0-5) & notes for a module
  8. blood_study_status    — Return DB index counts & overall mastery completion summary
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Optional

from mcp.server.fastmcp import FastMCP

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brain_engine as be  # noqa: E402

mcp = FastMCP("Blood-Lang-Brain")


@mcp.tool()
def blood_ask(query: str, limit: int = 8, kind: Optional[str] = None) -> str:
    """BM25 search across Blood KB docs, upstream anomalyco/blood docs, skills, guides & .blood examples."""
    return json.dumps(be.ask_brain(query, limit=limit, kind=kind), indent=2, ensure_ascii=False)


@mcp.tool()
def blood_context_pack(task: str, max_chars: int = 8000) -> str:
    """Return a compact Smart-Zone Markdown briefing pack (guardrails, packages, error fixes & docs) for a Blood task."""
    return be.context_pack(task, max_chars=max_chars)


@mcp.tool()
def blood_lookup_error(query: str) -> str:
    """Look up a Blood checker error code (e.g. 'live_view', 'service_wiring', 'unhandled_failure') and its fix."""
    return json.dumps(be.lookup_error(query), indent=2, ensure_ascii=False)


@mcp.tool()
def blood_lookup_package(query: str) -> str:
    """Look up Blood first-party packages (e.g. 'bsqlite', 'http', 'tls', 'verify') with authority caps and audit flags."""
    return json.dumps(be.lookup_package(query), indent=2, ensure_ascii=False)


@mcp.tool()
def blood_list_papers() -> str:
    """List all 15 verified peer-reviewed papers and theory essays grounding Blood's design."""
    return json.dumps(be.list_papers(), indent=2, ensure_ascii=False)


@mcp.tool()
def blood_get_module(module_num: int) -> str:
    """Fetch a Blood mastery curriculum module (1-12) with current status and lab details."""
    mod = be.get_module(module_num)
    return json.dumps(mod or {"error": f"Module not found: {module_num}"}, indent=2, ensure_ascii=False)


@mcp.tool()
def blood_log_progress(module_num: int, status: str = "done", confidence: int = 4, notes: str = "") -> str:
    """Update mastery progress for a Blood curriculum module (status: pending|in_progress|done|skipped)."""
    return json.dumps(
        be.log_progress(module_num, status=status, confidence=confidence, notes=notes),
        indent=2,
        ensure_ascii=False,
    )


@mcp.tool()
def blood_study_status() -> str:
    """Return Blood Brain index counts and overall mastery curriculum progress."""
    return json.dumps(be.study_status(), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    mcp.run()
