"""
Installer for Blood Lang Brain & Global Agent Intelligence
==========================================================
Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"Empowering Generational Wealth" — "Knowledge creates options. Systems create freedom."

Modes:
  python blood_knowledge_base/install_global.py --local-only
      Builds blood_brain.db strictly inside blood_knowledge_base/.

  python blood_knowledge_base/install_global.py
      Builds blood_brain.db PLUS idempotent global wiring (with timestamped .bak backups):
        - Copies full agent_skills/blood/ tree (SKILL.md, references/, examples/) to:
            ~/.gemini/config/skills/blood
            ~/.agents/skills/blood
            ~/.claude/skills/blood
            ~/.codex/skills/blood
        - Registers `blood-lang-brain` MCP server in:
            ~/.gemini/config/mcp_config.json
            ~/.cursor/mcp.json
            ~/.codex/config.toml
            Claude Code CLI (`claude mcp add -s user ...`) if present
        - Writes conditional rule (trigger: model_decision) to:
            ~/.gemini/config/rules/blood-lang-brain.md
        - Adds idempotent pointer section to ~/.claude/CLAUDE.md & ~/.codex/AGENTS.md
        - Installs `blood-brain` CLI shim in ~/.local/bin and Python Scripts/
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

BRAIN_DIR = Path(__file__).resolve().parent
HOME = Path.home()
PY_EXE = sys.executable
MCP_SCRIPT = str(BRAIN_DIR / "mcp_brain_server.py")
CLI_SCRIPT = str(BRAIN_DIR / "brain_cli.py")
SERVER_KEY = "blood-lang-brain"


def backup_file(path: Path) -> None:
    if path.exists():
        ts = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(path, path.with_name(f"{path.name}.bak_{ts}"))


def wire_skills() -> dict[str, str]:
    src = BRAIN_DIR / "agent_skills" / "blood"
    if not (src / "SKILL.md").exists():
        raise FileNotFoundError(f"Missing skill directory: {src}")
    targets = [
        HOME / ".gemini" / "config" / "skills" / "blood",
        HOME / ".agents" / "skills" / "blood",
        HOME / ".claude" / "skills" / "blood",
        HOME / ".codex" / "skills" / "blood",
    ]
    report: dict[str, str] = {}
    for dest in targets:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src, dest, dirs_exist_ok=True)
        report[str(dest)] = "copied full skill tree"
    return report


def wire_json_mcp(cfg: Path) -> str:
    cfg.parent.mkdir(parents=True, exist_ok=True)
    if cfg.exists():
        raw = cfg.read_text(encoding="utf-8")
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"Refusing to overwrite malformed JSON config {cfg}: {exc}") from exc
        backup_file(cfg)
    else:
        data = {}
    data.setdefault("mcpServers", {})[SERVER_KEY] = {"command": PY_EXE, "args": [MCP_SCRIPT]}
    cfg.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return f"wired -> {cfg}"


def wire_codex_toml(toml: Path) -> str:
    toml.parent.mkdir(parents=True, exist_ok=True)
    existing = toml.read_text(encoding="utf-8") if toml.exists() else ""
    header = f"[mcp_servers.{SERVER_KEY}]"
    if header in existing:
        return f"already present -> {toml}"
    if toml.exists():
        backup_file(toml)
    py_t = PY_EXE.replace("\\", "\\\\")
    sc_t = MCP_SCRIPT.replace("\\", "\\\\")
    toml.write_text(
        existing.rstrip() + f'\n\n{header}\ncommand = "{py_t}"\nargs = ["{sc_t}"]\n',
        encoding="utf-8",
    )
    return f"wired -> {toml}"


def wire_claude_cli() -> str:
    claude = shutil.which("claude")
    if not claude:
        return "skipped (claude CLI not on PATH)"
    subprocess.run([claude, "mcp", "remove", "-s", "user", SERVER_KEY], capture_output=True, text=True)
    p = subprocess.run(
        [claude, "mcp", "add", "-s", "user", SERVER_KEY, "--", PY_EXE, MCP_SCRIPT],
        capture_output=True,
        text=True,
    )
    return (
        "wired (claude user scope)"
        if p.returncode == 0
        else f"failed ({p.returncode}): {(p.stderr or p.stdout).strip()[:120]}"
    )


def wire_global_rule() -> str:
    rdir = HOME / ".gemini" / "config" / "rules"
    rdir.mkdir(parents=True, exist_ok=True)
    rp = rdir / "blood-lang-brain.md"
    if rp.exists():
        backup_file(rp)
    rp.write_text(
        f"""---
trigger: model_decision
description: Blood programming language (anomalyco/blood, blood-lang.org, .blood files, package.blood, blood CLI, zero-lifetime ownership, needs/fails/provide effects, pkg/verify).
---

# Blood Lang Brain Router

When reading, writing, testing, debugging, or architecting `.blood` code, `package.blood` / `workspace.blood` manifests, or `blood` CLI workflows:
- Query **`{SERVER_KEY}`** MCP (`blood_context_pack`, `blood_ask`, `blood_lookup_error`, `blood_lookup_package`, `blood_list_papers`, `blood_get_module`, `blood_log_progress`, `blood_study_status`) OR run `blood-brain context-pack "<task>"`.
- Load the **`blood`** skill (`~/.gemini/config/skills/blood/SKILL.md`) for exact `v0.0.25` syntax (`let` is mutable, no `let mut`, no `/* */`, no `as`, no `import`, brace closures `{{ x => ... }}`, Rule P' `.Some(x)`).
- Enforce the canonical loop: inner loop `blood test`, finish gate `blood check && blood lint` (+ `blood build` for binaries).
- Security & honesty guardrails: use `std.SecureMap` for untrusted keys (`std.Map` is unseeded), treat `std.crypto`/BLAKE3/`pkg/bls`/`pkg/jwt`/`pkg/kzg`/`pkg/merkle`/`pkg/secp256k1`/`pkg/tls`/`pkg/http/tls` as **unaudited (not for production)**, and note pre-alpha ownership checker gaps.
- Always distinguish `anomalyco/blood` (`blood-lang.org`) from unrelated `jkindrix/blood`.
- Local Brain Root: `{BRAIN_DIR}`
""",
        encoding="utf-8",
    )
    return f"wired (model_decision) -> {rp}"


def _wire_markdown_pointer(md_path: Path) -> str:
    md_path.parent.mkdir(parents=True, exist_ok=True)
    existing = md_path.read_text(encoding="utf-8") if md_path.exists() else ""
    heading = "## Blood Lang Brain (Conditional)"
    section = (
        f"{heading}\n"
        f"- For any `.blood`, `package.blood`, `blood` CLI, or `anomalyco/blood` task, query **`{SERVER_KEY}`** MCP (`blood_context_pack`, `blood_ask`, `blood_lookup_error`, `blood_lookup_package`) or run `blood-brain context-pack \"<task>\"`.\n"
        "- Follow the `blood` skill: inner loop `blood test`, finish gate `blood check && blood lint`, `std.SecureMap` for untrusted keys, and never ship unaudited `std.crypto`/`pkg/tls` in production.\n"
        f"- Local Brain Root: `{BRAIN_DIR}`.\n"
    )
    if md_path.exists():
        backup_file(md_path)
    if heading in existing:
        pattern = re.compile(rf"{re.escape(heading)}[\s\S]*?(?=\n## |\Z)")
        new_text = pattern.sub(lambda _: section.rstrip("\n"), existing, count=1).rstrip() + "\n"
        status = f"updated -> {md_path}"
    else:
        new_text = (existing.rstrip() + "\n\n" + section) if existing.strip() else section
        status = f"wired -> {md_path}"
    md_path.write_text(new_text, encoding="utf-8")
    return status


def wire_global_cli() -> list[str]:
    out: list[str] = []
    for bdir in (HOME / ".local" / "bin", Path(PY_EXE).parent / "Scripts"):
        try:
            bdir.mkdir(parents=True, exist_ok=True)
            if os.name == "nt":
                shim = bdir / "blood-brain.cmd"
                shim.write_text(f'@echo off\r\n"{PY_EXE}" "{CLI_SCRIPT}" %*\r\n', encoding="utf-8")
            else:
                shim = bdir / "blood-brain"
                shim.write_text(f'#!/usr/bin/env bash\nexec "{PY_EXE}" "{CLI_SCRIPT}" "$@"\n', encoding="utf-8")
                shim.chmod(0o755)
            out.append(str(shim))
        except Exception as exc:
            out.append(f"skipped {bdir}: {exc}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Install Blood Lang Brain (local-only or global)")
    parser.add_argument("--local-only", action="store_true", help="Only build blood_brain.db inside blood_knowledge_base/")
    args = parser.parse_args(argv)

    sys.path.insert(0, str(BRAIN_DIR))
    import brain_engine as be  # noqa: E402

    stats = be.build_brain(preserve_user_data=True)
    report: dict = {
        "mode": "local_only" if args.local_only else "global",
        "brain_built": stats,
    }
    if not args.local_only:
        report.update(
            {
                "skills": wire_skills(),
                "mcp_antigravity": wire_json_mcp(HOME / ".gemini" / "config" / "mcp_config.json"),
                "mcp_cursor": wire_json_mcp(HOME / ".cursor" / "mcp.json"),
                "mcp_codex": wire_codex_toml(HOME / ".codex" / "config.toml"),
                "mcp_claude": wire_claude_cli(),
                "global_rule": wire_global_rule(),
                "claude_md": _wire_markdown_pointer(HOME / ".claude" / "CLAUDE.md"),
                "codex_agents_md": _wire_markdown_pointer(HOME / ".codex" / "AGENTS.md"),
                "global_cli": wire_global_cli(),
            }
        )

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
