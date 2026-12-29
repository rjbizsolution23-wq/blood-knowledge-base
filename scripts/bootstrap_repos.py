#!/usr/bin/env python3
"""Bootstrap upstream Blood repositories and rebuild the local SQLite FTS5 Brain DB.

Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

KB_ROOT = Path(__file__).resolve().parent.parent
REPOS_DIR = KB_ROOT / "repos"

UPSTREAM_REPOS = [
    ("blood", "https://github.com/anomalyco/blood.git"),
    ("blood-benchmarks", "https://github.com/anomalyco/blood-benchmarks.git"),
]


def clone_if_missing(name: str, url: str) -> str:
    dest = REPOS_DIR / name
    if dest.exists() and (dest / ".git").exists():
        return f"exists: {dest}"
    REPOS_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "clone", "--depth", "1", url, str(dest)],
        check=True,
    )
    return f"cloned: {dest}"


def main() -> int:
    results = {}
    for name, url in UPSTREAM_REPOS:
        results[name] = clone_if_missing(name, url)

    sys.path.insert(0, str(KB_ROOT))
    import brain_engine as be  # noqa: E402

    stats = be.build_brain(preserve_user_data=True)
    print(json.dumps({"repos": results, "brain_built": stats}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
