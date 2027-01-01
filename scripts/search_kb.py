#!/usr/bin/env python3
"""Zero-dependency CLI to search, inspect, and verify the Blood Knowledge Base.

Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

KB_ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = KB_ROOT / "catalog.json"

SEARCH_EXTS = {".md", ".blood", ".txt", ".json"}
SEARCH_ROOTS = [
    KB_ROOT,
    KB_ROOT / "examples",
    KB_ROOT / "agent_skills",
    KB_ROOT / "video",
]


def load_catalog() -> dict:
    with CATALOG_PATH.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def cmd_list(catalog: dict) -> int:
    print(f"=== {catalog['name']} ({catalog['syntax_snapshot']}) ===")
    print(f"Subject: {catalog['subject']}\n")

    print("Documents:")
    for doc in catalog["documents"]:
        print(f"  - {doc['path']}: {doc['title']}")

    print("\nExamples:")
    for ex in catalog["examples"]:
        print(f"  - {ex['path']}: {ex['topic']}")

    print("\nAgent Skills:")
    for sk in catalog["agent_skills"]:
        print(f"  - {sk['path']}: {sk['role']}")

    print("\nMastery Modules:")
    for mod in catalog["mastery_modules"]:
        print(f"  - W{mod['week']} M{mod['module']:02d}: {mod['title']}")
    return 0


def cmd_papers(catalog: dict) -> int:
    papers = catalog["academic_papers"]
    print(f"=== Verified Academic Papers & Theory ({len(papers)}) ===\n")
    for idx, p in enumerate(papers, 1):
        doi_str = f" | DOI: {p['doi']}" if p.get("doi") else ""
        print(f"{idx:2d}. [{p['pillar']}]")
        print(f"    {p['authors']} ({p['year']}). \"{p['title']}\".")
        print(f"    {p['venue']}{doi_str}")
    return 0


def cmd_verify(catalog: dict, ci: bool = False) -> int:
    errors: list[str] = []
    checked = 0

    groups = [
        ("documents", catalog.get("documents", []), "path"),
        ("assets", catalog.get("assets", []), "path"),
        ("funnel_site", catalog.get("funnel_site", []), "path"),
        ("agent_skills", catalog.get("agent_skills", []), "path"),
        ("examples", catalog.get("examples", []), "path"),
        ("brain_stack", catalog.get("brain_stack", []), "path"),
        ("playground", catalog.get("playground", []), "path"),
    ]
    if not ci:
        groups.append(("upstream_repos", catalog.get("upstream_repos", []), "local_path"))
    for group_name, items, key in groups:
        for item in items:
            rel = item[key]
            target = KB_ROOT / rel
            checked += 1
            if not target.exists():
                errors.append(f"MISSING ({group_name}): {rel}")

    sv = catalog.get("source_video", {})
    for key in ("metadata_file", "description_file"):
        rel = sv.get(key)
        if rel:
            checked += 1
            if not (KB_ROOT / rel).exists():
                errors.append(f"MISSING (source_video.{key}): {rel}")

    if errors:
        print(f"VERIFY FAILED: {len(errors)} missing out of {checked} checked:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print(f"VERIFY OK: {checked}/{checked} local files and repos exist, catalog.json valid.")
    return 0


def iter_search_files() -> list[Path]:
    seen: set[Path] = set()
    files: list[Path] = []
    for root in SEARCH_ROOTS:
        if not root.exists():
            continue
        if root == KB_ROOT:
            candidates = [p for p in root.iterdir() if p.is_file()]
        else:
            candidates = [p for p in root.rglob("*") if p.is_file()]
        for p in sorted(candidates):
            if p.suffix.lower() in SEARCH_EXTS and p not in seen:
                seen.add(p)
                files.append(p)
    return files


def cmd_search(query: str, max_hits: int) -> int:
    q = query.lower()
    hits = 0
    for path in iter_search_files():
        if path.name.endswith(".info.json"):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        file_hits = 0
        for lineno, line in enumerate(lines, 1):
            if q in line.lower():
                rel = path.relative_to(KB_ROOT).as_posix()
                snippet = line.strip()
                if len(snippet) > 140:
                    snippet = snippet[:137] + "..."
                print(f"{rel}:{lineno}: {snippet}")
                hits += 1
                file_hits += 1
                if hits >= max_hits:
                    print(f"\n(Truncated at {max_hits} hits; pass --limit N for more.)")
                    return 0
                if file_hits >= 5:
                    break
    if hits == 0:
        print(f"No hits for {query!r}.")
        return 1
    print(f"\nTotal hits shown: {hits}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Search and verify the Blood Knowledge Base.")
    parser.add_argument("query", nargs="?", help="Case-insensitive search term")
    parser.add_argument("--list", action="store_true", help="List KB docs, examples, skills, and modules")
    parser.add_argument("--papers", action="store_true", help="List verified academic papers")
    parser.add_argument("--verify", action="store_true", help="Validate catalog.json and all local paths")
    parser.add_argument("--ci", action="store_true", help="In CI mode, skip gitignored upstream repos/ clones")
    parser.add_argument("--limit", type=int, default=40, help="Max search hits to display (default: 40)")
    args = parser.parse_args()

    catalog = load_catalog()

    if args.verify:
        return cmd_verify(catalog, ci=args.ci)
    if args.list:
        return cmd_list(catalog)
    if args.papers:
        return cmd_papers(catalog)
    if args.query:
        return cmd_search(args.query, args.limit)

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
