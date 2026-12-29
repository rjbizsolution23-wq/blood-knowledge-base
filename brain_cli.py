#!/usr/bin/env python3
"""Command-line interface for the Blood Lang Brain.

Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brain_engine as be  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blood-brain", description="Blood Lang Brain CLI (FTS5 + mastery tracker)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("build", help="Rebuild blood_brain.db (preserves mastery progress)")

    p_ask = sub.add_parser("ask", help="BM25 search across Blood KB and upstream docs")
    p_ask.add_argument("query")
    p_ask.add_argument("--limit", type=int, default=8)
    p_ask.add_argument("--kind", default=None)

    p_cp = sub.add_parser("context-pack", help="Generate compact Smart-Zone Markdown briefing")
    p_cp.add_argument("task")
    p_cp.add_argument("--max-chars", type=int, default=8000)

    p_err = sub.add_parser("error", help="Look up a Blood checker error code")
    p_err.add_argument("query")

    p_pkg = sub.add_parser("pkg", help="Look up a Blood first-party package")
    p_pkg.add_argument("query")

    sub.add_parser("papers", help="List all 15 verified academic papers")

    p_mod = sub.add_parser("module", help="Show a mastery curriculum module (1-12)")
    p_mod.add_argument("num", type=int)

    p_log = sub.add_parser("log", help="Log progress for a mastery module")
    p_log.add_argument("num", type=int)
    p_log.add_argument("status", choices=["pending", "in_progress", "done", "skipped"])
    p_log.add_argument("--confidence", type=int, default=4)
    p_log.add_argument("--notes", default="")

    sub.add_parser("status", help="Show index counts and mastery completion summary")

    args = parser.parse_args(argv)

    if args.cmd == "build":
        print(json.dumps(be.build_brain(preserve_user_data=True), indent=2))
    elif args.cmd == "ask":
        print(json.dumps(be.ask_brain(args.query, limit=args.limit, kind=args.kind), indent=2, ensure_ascii=False))
    elif args.cmd == "context-pack":
        print(be.context_pack(args.task, max_chars=args.max_chars))
    elif args.cmd == "error":
        print(json.dumps(be.lookup_error(args.query), indent=2, ensure_ascii=False))
    elif args.cmd == "pkg":
        print(json.dumps(be.lookup_package(args.query), indent=2, ensure_ascii=False))
    elif args.cmd == "papers":
        print(json.dumps(be.list_papers(), indent=2, ensure_ascii=False))
    elif args.cmd == "module":
        mod = be.get_module(args.num)
        print(json.dumps(mod or {"error": f"Module not found: {args.num}"}, indent=2, ensure_ascii=False))
    elif args.cmd == "log":
        print(json.dumps(be.log_progress(args.num, args.status, args.confidence, args.notes), indent=2, ensure_ascii=False))
    elif args.cmd == "status":
        print(json.dumps(be.study_status(), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
