"""
Blood Lang Brain Engine — SQLite FTS5 Knowledge Base, Error/Package Lookup & Mastery Tracker
============================================================================================
Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"Empowering Generational Wealth" — "Knowledge creates options. Systems create freedom."

Indexes:
  - All core KB docs (README.md, 01-06_*.md, docs/*.md)
  - Upstream anomalyco/blood docs (AGENTS.md, SKILL.md, references/*, docs/*, SECURITY.md,
    pkg/verify/README.md, bench/wasm/README.md, blood-benchmarks/README.md, METHODOLOGY.md)
  - All .blood examples (examples/ and agent_skills/blood/examples/)
  - Structured tables: error_codes, packages, papers, mastery_modules (preserves progress)
"""

from __future__ import annotations

import datetime as dt
import json
import re
import sqlite3
from pathlib import Path
from typing import Optional

BRAIN_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BRAIN_DIR / "blood_brain.db"
CATALOG_PATH = BRAIN_DIR / "catalog.json"

UNAUDITED_PACKAGES = {
    "bls",
    "kzg",
    "merkle",
    "secp256k1",
    "tls",
    "tls.io",
    "http.tls",
    "jwt",
    "std.crypto",
    "std.hash",
}

STD_BUILTINS_NOTE = (
    "Already in std (no `blood pkg add` needed): std.Redacted, std.sync.SingleFlight, "
    "std.tasks (PoolTasks, Tasks.Deterministic, SimClock), std.sys.Clock.{Test,Fixed}, "
    "std.sys.MemFs, std.sys.Stdio.{Capture,Null,BrokenPipe,Full}, std.sys.Env.Test, "
    "std.sys.Process.Test, std.sys.Host, std.Log, cli, std.compress (gzip/deflate/zstd), "
    "std.json, std.url, std.SecureMap (SipHash-1-3 for untrusted keys), std.Tape."
)

CORE_GUARDRAILS = """### Blood v0.0.25 Core Guardrails
- **Syntax:** Dotted `namespace` (no imports), `//` / `///` only (no `/* */`), `let` is mutable (no `let mut`), no `as` cast (`x.to_u64()`), Rule P' (`.Some(x)`, `.Ok(x)`), brace closures (`{ x => ... }`), `fn f(x: T) -> U needs { S } fails { E }`.
- **Ownership:** Zero-RC 24B buffers, no lifetimes. Keep `: view str` on slices (`let tail: view str = s[a..b]`). Avoid silent clones (`get_view`, `retain`, `std.mem.take`, `Vec.replace`).
- **Workflow:** Inner loop: `blood test`. Finish gate: `blood check && blood lint` (+ `blood build` for binaries).
- **Security:** `std.Map`/`std.Set`/`std.OrderedMap` are unseeded (use `std.SecureMap` for untrusted keys). Crypto & TLS (`std.crypto`, BLAKE3, `bls`, `jwt`, `kzg`, `merkle`, `secp256k1`, `tls`, `tls.io`, `http.tls`) are **unaudited — not for production**. Ownership checker has known pre-alpha gaps.
- **Disambiguation:** This brain covers `anomalyco/blood` (`blood-lang.org`), NOT `jkindrix/blood`."""


def get_conn(db_path: Path | None = None) -> sqlite3.Connection:
    target = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    conn = sqlite3.connect(str(target))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE VIRTUAL TABLE IF NOT EXISTS docs_fts USING fts5(
            doc_id UNINDEXED,
            kind,
            title,
            path UNINDEXED,
            body,
            tokenize='porter unicode61'
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS error_codes (
            code TEXT PRIMARY KEY,
            raised_when TEXT NOT NULL,
            fix TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS packages (
            name TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            purpose TEXT NOT NULL,
            authority TEXT NOT NULL,
            is_early INTEGER NOT NULL DEFAULT 0,
            is_unaudited INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS papers (
            id INTEGER PRIMARY KEY,
            pillar TEXT NOT NULL,
            authors TEXT NOT NULL,
            year INTEGER NOT NULL,
            title TEXT NOT NULL,
            venue TEXT NOT NULL,
            doi TEXT
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS mastery_modules (
            module_num INTEGER PRIMARY KEY,
            week INTEGER NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            confidence INTEGER NOT NULL DEFAULT 0,
            notes TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL DEFAULT ''
        )
        """
    )


def _load_catalog() -> dict:
    with CATALOG_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _split_markdown_sections(text: str, doc_title: str) -> list[tuple[str, str]]:
    """Split markdown into (section_title, body) chunks on ## / ### headings."""
    chunks: list[tuple[str, str]] = []
    current_title = doc_title
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("## ") or line.startswith("### "):
            body = "\n".join(buf).strip()
            if body:
                chunks.append((current_title, body))
            heading = line.lstrip("#").strip()
            current_title = f"{doc_title} :: {heading}"
            buf = [line]
        else:
            buf.append(line)
    body = "\n".join(buf).strip()
    if body:
        chunks.append((current_title, body))
    if not chunks and text.strip():
        chunks.append((doc_title, text.strip()))
    return chunks


def _collect_doc_files() -> list[tuple[str, str, Path]]:
    """Return list of (kind, rel_path, full_path) to index into docs_fts."""
    items: list[tuple[str, str, Path]] = []
    seen: set[Path] = set()

    def add(kind: str, path: Path) -> None:
        if not path.is_file():
            return
        resolved = path.resolve()
        if resolved in seen:
            return
        seen.add(resolved)
        try:
            rel = path.relative_to(BRAIN_DIR).as_posix()
        except ValueError:
            rel = str(path)
        items.append((kind, rel, path))

    # 1. Core KB docs & founder docs
    for p in sorted(BRAIN_DIR.glob("*.md")):
        add("kb_doc", p)
    docs_dir = BRAIN_DIR / "docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.glob("*.md")):
            add("kb_doc", p)

    # 2. Local reference examples
    for p in sorted((BRAIN_DIR / "examples").glob("*.blood")):
        add("example", p)

    # 3. Upstream skill docs & examples (prefer repos/blood where present, fallback to agent_skills)
    blood_repo = BRAIN_DIR / "repos" / "blood"
    skill_root = blood_repo / "skills" / "blood"
    if not skill_root.exists():
        skill_root = BRAIN_DIR / "agent_skills" / "blood"

    add("upstream_doc", blood_repo / "AGENTS.md")
    add("upstream_doc", blood_repo / ".github" / "SECURITY.md")
    add("upstream_doc", blood_repo / "compiler" / "README.md")
    add("upstream_doc", blood_repo / "pkg" / "verify" / "README.md")
    add("upstream_doc", blood_repo / "bench" / "wasm" / "README.md")
    add("upstream_doc", blood_repo / "docs" / "compiler-workflow.md")
    add("upstream_doc", blood_repo / "docs" / "targets.md")
    add("upstream_doc", blood_repo / "docs" / "windows-bootstrap.md")
    add("upstream_doc", blood_repo / "docs" / "blood-defaults.md")
    add("upstream_doc", blood_repo / "docs" / "features" / "ownership-spec.md")

    guide_dir = blood_repo / "docs" / "guide"
    if guide_dir.is_dir():
        for p in sorted(guide_dir.glob("*.md")):
            add("guide", p)

    add("skill", skill_root / "SKILL.md")
    ref_dir = skill_root / "references"
    if ref_dir.is_dir():
        for p in sorted(ref_dir.glob("*.md")):
            add("reference", p)

    for p in sorted((BRAIN_DIR / "agent_skills" / "blood" / "examples").rglob("*.blood")):
        add("upstream_example", p)

    # 4. Benchmarks repo docs
    bench_repo = BRAIN_DIR / "repos" / "blood-benchmarks"
    add("benchmark_doc", bench_repo / "README.md")
    add("benchmark_doc", bench_repo / "METHODOLOGY.md")

    # 5. Video description
    add("video", BRAIN_DIR / "video" / "7K14OLdGvu8.description")

    return items


def _parse_error_codes(errors_md: Path) -> list[tuple[str, str, str]]:
    if not errors_md.is_file():
        return []
    rows: list[tuple[str, str, str]] = []
    for line in errors_md.read_text(encoding="utf-8", errors="replace").splitlines():
        if not line.startswith("| `"):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) < 3:
            continue
        code = parts[0].strip("`").strip()
        raised_when = parts[1]
        fix = parts[2]
        if code:
            rows.append((code, raised_when, fix))
    return rows


def _parse_packages(packages_md: Path) -> list[tuple[str, str, str, str, int, int]]:
    if not packages_md.is_file():
        return []
    rows: list[tuple[str, str, str, str, int, int]] = []
    category = "General"
    for line in packages_md.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("## "):
            category = line[3:].strip()
            continue
        if not line.startswith("| `"):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) < 3:
            continue
        raw_name = parts[0]
        m = re.search(r"`([^`]+)`", raw_name)
        if not m:
            continue
        name = m.group(1).strip()
        is_early = 1 if "early" in raw_name.lower() else 0
        is_unaudited = 1 if (name in UNAUDITED_PACKAGES or category.lower().startswith("cryptography")) else 0
        purpose = parts[1]
        authority = parts[2]
        rows.append((name, category, purpose, authority, is_early, is_unaudited))
    return rows


def _sanitize_fts_terms(query: str) -> list[str]:
    """Extract safe alphanumeric/underscore tokens for FTS5 MATCH queries."""
    tokens = re.findall(r"[A-Za-z0-9_]+", query)
    # Deduplicate preserving order, drop empty
    out: list[str] = []
    seen: set[str] = set()
    for t in tokens:
        tl = t.lower()
        if tl and tl not in seen:
            seen.add(tl)
            out.append(tl)
    return out


def build_brain(preserve_user_data: bool = True, db_path: Path | None = None) -> dict:
    catalog = _load_catalog()
    with get_conn(db_path) as conn:
        ensure_schema(conn)

        saved_progress: dict[int, tuple[str, int, str, str]] = {}
        if preserve_user_data:
            for row in conn.execute(
                "SELECT module_num, status, confidence, notes, updated_at FROM mastery_modules"
            ):
                saved_progress[int(row["module_num"])] = (
                    row["status"],
                    int(row["confidence"]),
                    row["notes"],
                    row["updated_at"],
                )

        # Rebuild FTS index cleanly
        conn.execute("DELETE FROM docs_fts")
        doc_files = _collect_doc_files()
        chunk_count = 0
        for file_idx, (kind, rel_path, full_path) in enumerate(doc_files):
            text = full_path.read_text(encoding="utf-8", errors="replace")
            base_title = full_path.stem
            if full_path.suffix.lower() == ".md":
                # Prefer first H1 as title if present
                for ln in text.splitlines():
                    if ln.startswith("# "):
                        base_title = ln[2:].strip()
                        break
                chunks = _split_markdown_sections(text, base_title)
            else:
                chunks = [(rel_path, text)]
            for c_idx, (ctitle, cbody) in enumerate(chunks):
                doc_id = f"{file_idx}:{c_idx}"
                conn.execute(
                    "INSERT INTO docs_fts (doc_id, kind, title, path, body) VALUES (?, ?, ?, ?, ?)",
                    (doc_id, kind, ctitle, rel_path, cbody),
                )
                chunk_count += 1

        # Rebuild error_codes
        conn.execute("DELETE FROM error_codes")
        errors_md = BRAIN_DIR / "agent_skills" / "blood" / "references" / "errors.md"
        err_rows = _parse_error_codes(errors_md)
        conn.executemany(
            "INSERT OR REPLACE INTO error_codes (code, raised_when, fix) VALUES (?, ?, ?)",
            err_rows,
        )

        # Rebuild packages
        conn.execute("DELETE FROM packages")
        packages_md = BRAIN_DIR / "agent_skills" / "blood" / "references" / "packages.md"
        pkg_rows = _parse_packages(packages_md)
        conn.executemany(
            "INSERT OR REPLACE INTO packages (name, category, purpose, authority, is_early, is_unaudited) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            pkg_rows,
        )

        # Rebuild papers
        conn.execute("DELETE FROM papers")
        paper_rows = [
            (
                i,
                p["pillar"],
                p["authors"],
                int(p["year"]),
                p["title"],
                p["venue"],
                p.get("doi"),
            )
            for i, p in enumerate(catalog.get("academic_papers", []), 1)
        ]
        conn.executemany(
            "INSERT INTO papers (id, pillar, authors, year, title, venue, doi) VALUES (?, ?, ?, ?, ?, ?, ?)",
            paper_rows,
        )

        # Sync mastery_modules preserving user progress
        conn.execute("DELETE FROM mastery_modules")
        for mod in catalog.get("mastery_modules", []):
            num = int(mod["module"])
            if num in saved_progress:
                status, confidence, notes, updated_at = saved_progress[num]
            else:
                status, confidence, notes, updated_at = "pending", 0, "", ""
            conn.execute(
                "INSERT INTO mastery_modules (module_num, week, title, status, confidence, notes, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (num, int(mod["week"]), mod["title"], status, confidence, notes, updated_at),
            )

        conn.commit()

    return {
        "db_path": str(Path(db_path) if db_path is not None else DEFAULT_DB_PATH),
        "files_indexed": len(doc_files),
        "chunks_indexed": chunk_count,
        "error_codes": len(err_rows),
        "packages": len(pkg_rows),
        "papers": len(paper_rows),
        "mastery_modules": len(catalog.get("mastery_modules", [])),
    }


def _ensure_built(db_path: Path | None = None) -> None:
    target = Path(db_path) if db_path is not None else DEFAULT_DB_PATH
    if not target.exists():
        build_brain(preserve_user_data=True, db_path=target)


def _snippet(text: str, query_terms: list[str], max_len: int = 420) -> str:
    flat = re.sub(r"\s+", " ", text).strip()
    if len(flat) <= max_len:
        return flat
    low = flat.lower()
    pos = 0
    for t in query_terms:
        idx = low.find(t)
        if idx != -1:
            pos = max(0, idx - 80)
            break
    end = min(len(flat), pos + max_len)
    prefix = "..." if pos > 0 else ""
    suffix = "..." if end < len(flat) else ""
    return f"{prefix}{flat[pos:end].strip()}{suffix}"


def ask_brain(
    query: str,
    limit: int = 8,
    kind: Optional[str] = None,
    db_path: Path | None = None,
) -> dict:
    _ensure_built(db_path)
    terms = _sanitize_fts_terms(query)
    if not terms:
        return {"query": query, "mode": "empty", "count": 0, "results": []}

    def _run(match_expr: str) -> list[sqlite3.Row]:
        with get_conn(db_path) as conn:
            if kind:
                sql = (
                    "SELECT doc_id, kind, title, path, body, bm25(docs_fts) AS score "
                    "FROM docs_fts WHERE docs_fts MATCH ? AND kind = ? "
                    "ORDER BY score LIMIT ?"
                )
                return conn.execute(sql, (match_expr, kind, limit)).fetchall()
            sql = (
                "SELECT doc_id, kind, title, path, body, bm25(docs_fts) AS score "
                "FROM docs_fts WHERE docs_fts MATCH ? "
                "ORDER BY score LIMIT ?"
            )
            return conn.execute(sql, (match_expr, limit)).fetchall()

    and_expr = " AND ".join(f'"{t}"' for t in terms)
    rows = _run(and_expr)
    mode = "and"
    if not rows and len(terms) > 1:
        or_expr = " OR ".join(f'"{t}"' for t in terms)
        rows = _run(or_expr)
        mode = "or_fallback"

    results = [
        {
            "kind": r["kind"],
            "title": r["title"],
            "path": r["path"],
            "score": round(float(r["score"]), 4),
            "snippet": _snippet(r["body"], terms),
        }
        for r in rows
    ]
    return {"query": query, "mode": mode, "count": len(results), "results": results}


def lookup_error(query: str, db_path: Path | None = None) -> dict:
    _ensure_built(db_path)
    q = query.strip().strip("`").lower()
    with get_conn(db_path) as conn:
        exact = conn.execute(
            "SELECT code, raised_when, fix FROM error_codes WHERE LOWER(code) = ?", (q,)
        ).fetchone()
        if exact:
            return {"query": query, "exact": True, "matches": [dict(exact)]}
        like = f"%{q}%"
        rows = conn.execute(
            "SELECT code, raised_when, fix FROM error_codes "
            "WHERE LOWER(code) LIKE ? OR LOWER(raised_when) LIKE ? OR LOWER(fix) LIKE ? "
            "ORDER BY code LIMIT 10",
            (like, like, like),
        ).fetchall()
    return {"query": query, "exact": False, "matches": [dict(r) for r in rows]}


def lookup_package(query: str, db_path: Path | None = None) -> dict:
    _ensure_built(db_path)
    q = query.strip().strip("`").lower()
    with get_conn(db_path) as conn:
        exact = conn.execute(
            "SELECT name, category, purpose, authority, is_early, is_unaudited "
            "FROM packages WHERE LOWER(name) = ?",
            (q,),
        ).fetchone()
        if exact:
            return {
                "query": query,
                "exact": True,
                "std_note": STD_BUILTINS_NOTE,
                "matches": [dict(exact)],
            }
        like = f"%{q}%"
        rows = conn.execute(
            "SELECT name, category, purpose, authority, is_early, is_unaudited "
            "FROM packages WHERE LOWER(name) LIKE ? OR LOWER(purpose) LIKE ? OR LOWER(category) LIKE ? "
            "ORDER BY name LIMIT 12",
            (like, like, like),
        ).fetchall()
    return {
        "query": query,
        "exact": False,
        "std_note": STD_BUILTINS_NOTE,
        "matches": [dict(r) for r in rows],
    }


def list_papers(db_path: Path | None = None) -> list[dict]:
    _ensure_built(db_path)
    with get_conn(db_path) as conn:
        rows = conn.execute(
            "SELECT id, pillar, authors, year, title, venue, doi FROM papers ORDER BY id"
        ).fetchall()
    return [dict(r) for r in rows]


def get_module(module_num: int, db_path: Path | None = None) -> Optional[dict]:
    _ensure_built(db_path)
    with get_conn(db_path) as conn:
        row = conn.execute(
            "SELECT module_num, week, title, status, confidence, notes, updated_at "
            "FROM mastery_modules WHERE module_num = ?",
            (module_num,),
        ).fetchone()
    if not row:
        return None
    data = dict(row)
    # Attach relevant curriculum section snippet from 05_BLOOD_MASTERY_CURRICULUM.md
    curr_path = BRAIN_DIR / "05_BLOOD_MASTERY_CURRICULUM.md"
    if curr_path.is_file():
        text = curr_path.read_text(encoding="utf-8", errors="replace")
        marker = f"### Module {module_num}:"
        idx = text.find(marker)
        if idx != -1:
            end_next = text.find("\n### Module ", idx + len(marker))
            end_week = text.find("\n## ", idx + len(marker))
            ends = [e for e in (end_next, end_week) if e != -1]
            data["curriculum_detail"] = text[idx : min(ends) if ends else len(text)].strip()
    return data


def log_progress(
    module_num: int,
    status: str,
    confidence: int = 4,
    notes: str = "",
    db_path: Path | None = None,
) -> dict:
    _ensure_built(db_path)
    valid_statuses = {"pending", "in_progress", "done", "skipped"}
    if status not in valid_statuses:
        raise ValueError(f"status must be one of {sorted(valid_statuses)}, got {status!r}")
    conf = max(0, min(5, int(confidence)))
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with get_conn(db_path) as conn:
        cur = conn.execute(
            "UPDATE mastery_modules SET status = ?, confidence = ?, notes = ?, updated_at = ? "
            "WHERE module_num = ?",
            (status, conf, notes, now, int(module_num)),
        )
        conn.commit()
        if cur.rowcount == 0:
            raise ValueError(f"Module {module_num} not found (valid: 1-12)")
    return get_module(module_num, db_path=db_path) or {}


def study_status(db_path: Path | None = None) -> dict:
    _ensure_built(db_path)
    with get_conn(db_path) as conn:
        modules = [
            dict(r)
            for r in conn.execute(
                "SELECT module_num, week, title, status, confidence, notes, updated_at "
                "FROM mastery_modules ORDER BY module_num"
            ).fetchall()
        ]
        counts = {
            "chunks_indexed": conn.execute("SELECT COUNT(*) FROM docs_fts").fetchone()[0],
            "error_codes": conn.execute("SELECT COUNT(*) FROM error_codes").fetchone()[0],
            "packages": conn.execute("SELECT COUNT(*) FROM packages").fetchone()[0],
            "papers": conn.execute("SELECT COUNT(*) FROM papers").fetchone()[0],
        }
    done = sum(1 for m in modules if m["status"] == "done")
    in_prog = sum(1 for m in modules if m["status"] == "in_progress")
    total = len(modules)
    next_mod = next((m for m in modules if m["status"] in ("in_progress", "pending")), None)
    return {
        "index_counts": counts,
        "mastery_summary": {
            "done": done,
            "in_progress": in_prog,
            "remaining": total - done,
            "total": total,
            "completion_pct": round((done / total * 100.0) if total else 0.0, 1),
            "next_module": next_mod,
        },
        "modules": modules,
    }


def context_pack(task: str, max_chars: int = 8000, db_path: Path | None = None) -> str:
    """Build a compact Smart-Zone Markdown briefing pack for any Blood task."""
    _ensure_built(db_path)
    terms = _sanitize_fts_terms(task)
    sections: list[str] = [
        f"# Blood Context Pack: {task}",
        "",
        CORE_GUARDRAILS,
    ]

    # Matched packages (up to 6)
    pkg_matches: dict[str, dict] = {}
    for t in terms:
        if len(t) < 2:
            continue
        res = lookup_package(t, db_path=db_path)
        for m in res["matches"][:3]:
            pkg_matches[m["name"]] = m
        if len(pkg_matches) >= 6:
            break
    if pkg_matches:
        pkg_lines = ["", "### Relevant First-Party Packages"]
        for m in list(pkg_matches.values())[:6]:
            flags = []
            if m["is_early"]:
                flags.append("early")
            if m["is_unaudited"]:
                flags.append("UNAUDITED")
            flag_str = f" [{', '.join(flags)}]" if flags else ""
            pkg_lines.append(f"- **`{m['name']}`**{flag_str} ({m['authority']}): {m['purpose']}")
        sections.append("\n".join(pkg_lines))

    # Matched checker error codes (up to 5)
    err_matches: dict[str, dict] = {}
    for t in terms:
        if len(t) < 3:
            continue
        res = lookup_error(t, db_path=db_path)
        for m in res["matches"][:2]:
            err_matches[m["code"]] = m
        if len(err_matches) >= 5:
            break
    if err_matches:
        err_lines = ["", "### Relevant Checker Diagnostics"]
        for m in list(err_matches.values())[:5]:
            err_lines.append(f"- **`{m['code']}`**: {m['raised_when']} → *Fix:* {m['fix']}")
        sections.append("\n".join(err_lines))

    # Top BM25 document sections
    hits = ask_brain(task, limit=6, db_path=db_path)
    if hits["results"]:
        doc_lines = ["", "### Grounded Documentation & Examples"]
        for r in hits["results"]:
            doc_lines.append(f"- **[{r['kind']}] {r['title']}** (`{r['path']}`): {r['snippet']}")
        sections.append("\n".join(doc_lines))

    out = "\n".join(sections).strip()
    if len(out) > max_chars:
        suffix = "\n\n...(truncated to fit budget)"
        if max_chars <= len(suffix):
            return out[:max_chars]
        out = out[: max_chars - len(suffix)].rstrip() + suffix
    return out
