<!-- RJ-BRAND-HEADER -->
<div align="center">
  <img src="assets/blood_kb_hero.svg" alt="Blood Knowledge Base & Lang Brain OS — RJ Business Solutions" width="100%" />
  <br /><br />
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
  <p><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em></p>
  <p>
    <a href="https://doi.org/10.5281/zenodo.25872037"><img src="https://zenodo.org/badge/github/1517254226.svg" alt="DOI 10.5281/zenodo.25872037" /></a>
    <a href="https://github.com/rjbizsolution23-wq/blood-knowledge-base/actions/workflows/ci.yml"><img src="https://github.com/rjbizsolution23-wq/blood-knowledge-base/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
    <a href="https://github.com/rjbizsolution23-wq/blood-knowledge-base/stargazers"><img src="https://img.shields.io/github/stars/rjbizsolution23-wq/blood-knowledge-base?style=for-the-badge&color=C5A059&labelColor=071426" alt="GitHub Stars" /></a>
    <a href="https://github.com/rjbizsolution23-wq/blood-knowledge-base/network/members"><img src="https://img.shields.io/github/forks/rjbizsolution23-wq/blood-knowledge-base?style=for-the-badge&color=4FD1E0&labelColor=071426" alt="GitHub Forks" /></a>
    <a href="https://github.com/rjbizsolution23-wq/blood-knowledge-base/issues"><img src="https://img.shields.io/github/issues/rjbizsolution23-wq/blood-knowledge-base?style=for-the-badge&color=C5A059&labelColor=071426" alt="Open Issues" /></a>
    <a href="https://github.com/rjbizsolution23-wq/blood-knowledge-base/discussions"><img src="https://img.shields.io/badge/Discussions-Join%20Community-4FD1E0?style=for-the-badge&labelColor=071426" alt="GitHub Discussions" /></a>
  </p>
  <p>
    <img src="https://img.shields.io/badge/Blood-v0.0.25%20Verified-C5A059?style=for-the-badge&labelColor=071426" alt="Blood v0.0.25 Verified" />
    <img src="https://img.shields.io/badge/Tests-6%2F6%20Passing-4FD1E0?style=for-the-badge&labelColor=071426" alt="Tests 6/6 Passing" />
    <img src="https://img.shields.io/badge/MCP-8%20FastMCP%20Tools-C5A059?style=for-the-badge&labelColor=071426" alt="MCP 8 FastMCP Tools" />
    <img src="https://img.shields.io/badge/Papers-15%20Verified%20CS%20Papers-4FD1E0?style=for-the-badge&labelColor=071426" alt="15 Verified CS Papers" />
    <img src="https://img.shields.io/badge/License-MIT-C5A059?style=for-the-badge&labelColor=071426" alt="MIT License" />
    <a href="./CLA.md"><img src="https://img.shields.io/badge/Contributors-CLA%20Protected-4FD1E0?style=for-the-badge&labelColor=071426" alt="CLA Protected" /></a>
    <a href="./COMMERCIAL-LICENSE.md"><img src="https://img.shields.io/badge/Enterprise-RJ%20Business%20Solutions-C5A059?style=for-the-badge&labelColor=071426" alt="Enterprise Licensing" /></a>
  </p>
</div>

> **If this repo saved you hours exploring Blood or improved your coding agent's accuracy, please give it a Star!**  
> Stars help more developers and AI builders find this verified resource. · [**Live Interactive Funnel**](https://rjbizsolution23-wq.github.io/blood-knowledge-base/) · [**Join Discussions**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/discussions) · [**Submit Your Blood Build**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/issues/new?template=submit_resource.yml) · [**Good First Issues**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/labels/good%20first%20issue)

---

# Blood Programming Language — Master Knowledge Base, Code & Papers Vault

**Architected & Published by [Rick Jefferson](docs/RICK_JEFFERSON_BIO.md) · [RJ Business Solutions](https://rjbusinesssolutions.org)**  
> *"Knowledge creates options. Systems create freedom."* — **Rick Jefferson**

> **Primary Subject:** **Blood** (`anomalyco/blood` · [blood-lang.org](https://blood-lang.org)) — an open-source, self-hosting, memory-safe systems programming language built by **Anomaly** (the team behind OpenCode), compiling to native machine code and WebAssembly with zero garbage collection, zero lifetime annotations, typed effects (`needs`/`fails`), sub-second incremental checks, and built-in verification.
>
> **Source Video:** [AI Agents Just Got a New Programming Language (Blood is INSANE)](https://youtu.be/7K14OLdGvu8) — **Igor Kudryk** (13:24, uploaded 2026-12-27)
>
> **Upstream Snapshots Cloned Locally:**
> - `repos/blood/` — `anomalyco/blood` at commit `df48e3cd24a0ae4413174160f8a1ce361bf79596` (2026-12-27, syntax snapshot `v0.0.25`)
> - `repos/blood-benchmarks/` — `anomalyco/blood-benchmarks` at commit `0e90979cd3e180ba52350dc0aea21c9154237f90` (2026-12-23, pinned `0.0.19`, receipts `v0.0.12`–`v0.0.17`)

> [!WARNING]
> **Pre-Alpha Reality Check:** Blood is early pre-alpha (`0.x`) with **no backward compatibility before 1.0**. The ownership checker has known gaps and can still accept some unsafe programs. Its cryptography (`std.crypto`, BLAKE3 in `std.hash`, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) and TLS (`pkg/tls`, `pkg/tls/io`, `pkg/http/tls`) are **unaudited — do not use them in production**. Windows x86-64 support is experimental throughout `0.x`.

---

## Executive Summary: Why Blood Matters

1. **Zero-GC, Zero-Lifetime Ownership:** One writer or many readers, single-owner 24-byte buffers (`buf<T>`, `str` with <=23B inline SSO), zero hidden refcounts or CoW, and **no Rust-style `'a` lifetime syntax**. Interprocedural origin summaries handle patterns even Rust rejects without Polonius (such as returning a view from one branch and mutating in the other).
2. **Typed Effects & Zero-Mock Testing:** Functions explicitly declare side effects (`needs { std.sys.Fs }`) and typed failures (`fails { std.sys.IoError }`). Tests swap real OS services for `std.sys.MemFs`, `std.sys.Clock.{Test,Fixed}`, `std.sys.Env.Test`, `std.sys.Stdio.Capture`, or `std.tasks.Tasks.Deterministic` via `provide { ... }` at compile time.
3. **Sub-Second Incremental Feedback:** Store-backed compilation (cache in `~/.cache/blood` or `%LOCALAPPDATA%\blood\cache`, since `v0.0.23`) lets `blood check` verify a one-line body edit in ~0.2s across Blood's own 3.6M lines (77.84 ms median in the synthetic 1.045M LOC `compile-scale` benchmark), and `blood test` skips unaffected tests.
4. **Built-In Verification (`std.Tape` + `pkg/verify`):** Property-based testing with ShortLex shrinking and `bt1_` replay tokens, differential testing, exhaustive BFS state-space model checking, Tarjan SCC liveness under weak/strong fairness, Wing–Gong linearizability with Lowe's memo, Antithesis-style `ReachTracker`, Groce swarm masks, and fail-first mutation gates.
5. **Agent-Native DX:** Ships `AGENTS.md`, `skills/blood/SKILL.md`, offline `blood guide <topic>`, `blood map --sig`, `blood show --docs`, compact piped output, `--json` modes, and eval-gated syntax/diagnostic design.
6. **Batteries Included:** 90+ first-party packages (`pkg/`), 25+ CLI apps (`apps/`: `bgrep`, `bfd`, `bjq`, `bsqlite`, `bbat`, `bcsv`, `bdev`, `bterm`, etc.), GPU-accelerated native `ui`, `http` (HTTP/1.1, HTTP/2, H3 early, OpenAPI, SSE, WS), `bsqlite` (SQLite in Blood), `pg`, `redis`, and freestanding WebAssembly builds **25%–27% smaller gzipped** than production Rust builds in the 6-workload `bench/wasm` duel.

---

## Critical Disambiguation: Two Languages Named "Blood"

Do **not** confuse these two distinct open-source repositories:

| Attribute | **Anomaly's Blood** (`anomalyco/blood`) — **THIS KB** | Justin Kindrix's Blood (`jkindrix/blood`) |
| --- | --- | --- |
| **Website / Origin** | `blood-lang.org`, Anomaly (OpenCode team), Dec 2026 | Independent PL research repository |
| **Primary Focus** | General-purpose, systems, WASM, UI, agent-native velocity | Research synthesis of PL paradigms |
| **Memory Model** | Zero-RC compile-time ownership, no lifetimes, origin summaries | Generational references (Vale-inspired) |
| **Effects Model** | Static `service`/`layer`/`needs`/`fails`/`provide` | Algebraic effects & handlers (Koka-inspired) |
| **Dispatch & Code** | Static dispatch, traits, companion methods, store-backed | Multiple dispatch (Julia), content-addressed (Unison) |
| **Compiler** | Self-hosting (written in Blood), LLVM / ThinLTO / Wasm | Research compiler |

See [04_ACADEMIC_PAPERS_AND_THEORY_COMPENDIUM.md](04_ACADEMIC_PAPERS_AND_THEORY_COMPENDIUM.md#appendix-disambiguation) for the full technical comparison.

---

## Quick-Start Installation (Do Not Modify System Automatically)

| Platform | Requirements |
| --- | --- |
| **macOS 15+ (Apple Silicon)** | Xcode Command Line Tools (`xcode-select --install`; 16.3+ for `pkg/ui`) |
| **Linux x86-64** | `glibc 2.27+`, Clang 16+, Haswell/Zen CPU or newer (`BLOOD_CPU=generic` for older) |
| **Linux arm64** | `glibc 2.27+`, Clang 16+, Graviton2 / Raspberry Pi 5 or newer |
| **Windows 10/11 x86-64** | **Experimental in `0.x`** — Clang 16+, `lld-link.exe`, MSVC C++ Build Tools, Windows SDK (see `repos/blood/docs/windows-bootstrap.md` or use **WSL2** for the smoothest experience) |

**macOS / Linux:**
```sh
curl -fsSLO https://github.com/anomalyco/blood/raw/HEAD/tools/install/install.sh && sh install.sh
export PATH="$HOME/.blood/bin:$PATH"
blood --version
blood new hello && cd hello
blood test
blood run
```

**Windows (PowerShell — experimental):**
```powershell
# Download and inspect https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1
pwsh -File install.ps1 -Version latest
```

**Agent-First Bootstrap Prompt (from upstream README):**
```text
Set up Blood from https://github.com/anomalyco/blood and read its skill.
```

*(Note: WebAssembly targets require `wasm-ld`. Update on macOS/Linux with `blood update`. Starting in `v0.0.23`, Blood keeps its cache in `~/.cache/blood` or `%LOCALAPPDATA%\blood\cache`.)*

---

## Knowledge Base Index

| File | Description |
| --- | --- |
| [01_VIDEO_BREAKDOWN_7K14OLdGvu8.md](01_VIDEO_BREAKDOWN_7K14OLdGvu8.md) | Timestamped chapter-by-chapter breakdown of Igor Kudryk's video, Charlie Marsh's benchmark, overnight community builds, and fact-checked reality vs. hype |
| [02_LANGUAGE_REFERENCE_AND_SYNTAX.md](02_LANGUAGE_REFERENCE_AND_SYNTAX.md) | Upstream-verified Blood `v0.0.25` syntax, 16 ownership rules, `service`/`layer`/`needs`/`fails`/`provide`, closures, derives, concurrency, `pkg/verify`, and pitfalls |
| [03_COMPILER_ARCHITECTURE_AND_TOOLING.md](03_COMPILER_ARCHITECTURE_AND_TOOLING.md) | Self-hosting compiler pipeline, `.blood` store & cache, CLI reference, full `std/` + `pkg/` + `apps/` inventory, `blood-benchmarks` scoreboard (incl. honest losses), security audit matrix |
| [04_ACADEMIC_PAPERS_AND_THEORY_COMPENDIUM.md](04_ACADEMIC_PAPERS_AND_THEORY_COMPENDIUM.md) | Verified peer-reviewed papers, DOIs, and systems theory behind every Blood pillar (MVS, effects/capabilities, incremental builds, PBT/shrinking, model checking, DST, structured concurrency) |
| [05_BLOOD_MASTERY_CURRICULUM.md](05_BLOOD_MASTERY_CURRICULUM.md) | Structured 6-week / 12-module mastery roadmap with hands-on labs, acceptance criteria, and 3 graduated capstone projects |
| [06_RESOURCES_AND_ECOSYSTEM_DIRECTORY.md](06_RESOURCES_AND_ECOSYSTEM_DIRECTORY.md) | Complete directory of official repos, docs, skills, editors, benchmark suites, community projects, and companion tools |
| [docs/RICK_JEFFERSON_BIO.md](docs/RICK_JEFFERSON_BIO.md) | Official Founder & Architect biography for Rick Jefferson (RJ Business Solutions) |
| [docs/FOUNDER_DOSSIER.md](docs/FOUNDER_DOSSIER.md) | Executive dossier, technical asset inventory, moat, quickstart & ecosystem cross-sell map |
| [catalog.json](catalog.json) | Machine-readable JSON index of all docs, branding, video metadata, cloned repos, packages, papers, examples, and mastery modules |

### Local Folders & Assets

- [`assets/`](assets/) — Official **RJ Business Solutions** brand suite (`blood_kb_hero.svg`, `rj_business_solutions_logo.jpg`, `rj_logo.svg`).
- [`docs/`](docs/) — Founder biography (`RICK_JEFFERSON_BIO.md`) and executive dossier (`FOUNDER_DOSSIER.md`).

- [`agent_skills/`](agent_skills/) — Local copies of upstream [`AGENTS.md`](agent_skills/AGENTS.md), [`SKILL.md`](agent_skills/blood/SKILL.md), references (`language.md`, `errors.md`, `packages.md`, `traps.md`), and 15+ passing upstream `.blood` examples.
- [`examples/`](examples/) — 4 clean, idiomatic reference `.blood` programs covering ownership, services/testing, property/model verification, and structured concurrency.
- [`video/`](video/) — Sanitized public video metadata (`7K14OLdGvu8_metadata.json`) and description (`7K14OLdGvu8.description`).
- [`blood_playground/`](blood_playground/) — Ready-to-run Blood `v0.0.25` starter workspace (`package.blood`, `main.blood`, `lab01`–`lab04`).
- [`scripts/bootstrap_repos.py`](scripts/bootstrap_repos.py) — Shallow-clones `anomalyco/blood` & `anomalyco/blood-benchmarks` into `repos/` and builds `blood_brain.db`.
- [`scripts/search_kb.py`](scripts/search_kb.py) — Zero-dependency Python CLI to search, list, inspect papers, and verify KB integrity.
- [`brain_engine.py`](brain_engine.py), [`mcp_brain_server.py`](mcp_brain_server.py), [`brain_cli.py`](brain_cli.py), [`install_global.py`](install_global.py) — SQLite FTS5 Brain + FastMCP server (`blood-lang-brain`, 8 tools) + global skill/rule/MCP installer.

---

## Using the Knowledge Base, Brain CLI & MCP Server

```sh
# 1. Fetch upstream anomalyco/blood repos & build local SQLite FTS5 DB
python scripts/bootstrap_repos.py

# 2. Verify catalog.json and run the 6-test Brain suite
python scripts/search_kb.py --verify
python -m pytest tests/test_blood_brain.py -v

# 3. Query the Blood Brain CLI (build, ask, context-pack, error, pkg, papers, module, log, status)
python brain_cli.py status
python brain_cli.py context-pack "zero-mock SQLite HTTP API"
python brain_cli.py error live_view
python brain_cli.py pkg bsqlite

# 4. Install globally (Antigravity, Cursor, Codex, Claude Code skills + MCP + rule + CLI shim)
python install_global.py --local-only   # DB only inside this repo
python install_global.py                # Full global wiring with timestamped .bak backups

# 5. Full-text search across docs, examples, agent skills, and video metadata
python scripts/search_kb.py "needs"
python scripts/search_kb.py --list
python scripts/search_kb.py --papers
```

### FastMCP Tools (`blood-lang-brain`)
- `blood_ask` — BM25 FTS5 search across KB, upstream docs, skills & `.blood` examples
- `blood_context_pack` — Compact Smart-Zone Markdown briefing (guardrails, packages, error fixes & docs)
- `blood_lookup_error` — Exact/fuzzy checker error code & fix lookup (93 codes)
- `blood_lookup_package` — First-party package lookup with authority `caps` & `UNAUDITED` flags (116 entries)
- `blood_list_papers` — All 15 verified peer-reviewed papers & theory essays
- `blood_get_module` / `blood_log_progress` / `blood_study_status` — Persistent 12-module mastery tracker

---

## Community Showcase & Call for Builders

Built something cool with **`anomalyco/blood`**? Ported a benchmark, wrote a `pkg/verify` model, built a tiny Wasm32 demo, or recorded a walkthrough?

**We feature community builds right here and in [`06_RESOURCES_AND_ECOSYSTEM_DIRECTORY.md`](06_RESOURCES_AND_ECOSYSTEM_DIRECTORY.md)!**

- [**Submit Your Project (2 min form)**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/issues/new?template=submit_resource.yml)
- [**Use the Live Interactive Funnel (Explorer, Rating & Collab)**](https://rjbizsolution23-wq.github.io/blood-knowledge-base/)
- [**Facebook Funnel & Ads Playbook**](docs/FACEBOOK_FUNNEL_PLAYBOOK.md)
- [**Share & Ask Questions in GitHub Discussions**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/discussions)
- [**Browse the Launch & Visibility Playbook**](docs/COMMUNITY_LAUNCH_PLAYBOOK.md)

## Contribute & Get Credited

We love first-time and seasoned open-source contributors! Every merged contributor is credited in release notes and the Community Showcase.

1. Read [**CONTRIBUTING.md**](CONTRIBUTING.md) and our [**Public Roadmap**](ROADMAP.md)
2. Grab an open [**`good first issue`**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/labels/good%20first%20issue) or [**`help wanted`**](https://github.com/rjbizsolution23-wq/blood-knowledge-base/labels/help%20wanted) ticket
3. Verify locally with `python scripts/search_kb.py --verify --ci && python -m pytest tests/test_blood_brain.py -v`
4. Open a PR using our [Pull Request template](.github/PULL_REQUEST_TEMPLATE.md)

> Need enterprise advisory, workshops, or help deploying custom MCP knowledge brains? See [**SUPPORT.md**](SUPPORT.md). · Security reports: [**SECURITY.md**](SECURITY.md). · Community standards: [**CODE_OF_CONDUCT.md**](CODE_OF_CONDUCT.md).

---

## Founder & Architect — Rick Jefferson (RJ Business Solutions)

**Rick Jefferson** is a Financial, Technology & Operational Systems Strategist, AI Systems Builder, Credit Expert, Business Consultant, Author, Motivational Speaker, and Founder of **RJ Business Solutions** (*Empowering Generational Wealth*, Mansfield / DFW, Texas).

> *"Knowledge creates options. Systems create freedom."*

- **Full Biography:** [docs/RICK_JEFFERSON_BIO.md](docs/RICK_JEFFERSON_BIO.md)
- **Founder Dossier:** [docs/FOUNDER_DOSSIER.md](docs/FOUNDER_DOSSIER.md)
- **Website:** https://rickjefferson.com · **Email:** [rickjefferson@rickjeffersonsolutions.com](mailto:rickjefferson@rickjeffersonsolutions.com) · **Phone:** (817) 587-4783
- **HQ:** 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 · **GitHub:** [@rjbizsolution23-wq](https://github.com/rjbizsolution23-wq)

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
