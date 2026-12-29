<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Blood Resources & Ecosystem Directory

All URLs and local paths verified as of **2026-12-27**.

---

## 1. Official Repositories & Websites

| Resource | URL / Local Path | Description |
| --- | --- | --- |
| **Official Website** | https://blood-lang.org | Official Blood landing page & docs portal |
| **Main Repository** | https://github.com/anomalyco/blood ([`repos/blood/`](repos/blood/)) | Self-hosting compiler, `std/`, 90+ `pkg/` libraries, 25 `apps/`, examples, skills (MIT) |
| **Benchmark Suite** | https://github.com/anomalyco/blood-benchmarks ([`repos/blood-benchmarks/`](repos/blood-benchmarks/)) | 42-suite reproducible benchmark harness (`bbench`), `METHODOLOGY.md`, immutable JSON receipts & honest losses |
| **Releases** | https://github.com/anomalyco/blood/releases | Prebuilt tarballs (`macos-arm64`, `linux-x86_64`, `linux-arm64`, experimental Windows ZIP) + `SHA256SUMS.txt` |
| **Security Policy** | [`repos/blood/.github/SECURITY.md`](repos/blood/.github/SECURITY.md) | Vulnerability reporting, known ownership checker gaps, unaudited crypto/TLS list |
| **Issues** | https://github.com/anomalyco/blood/issues | Bug reports & `pain`/`debt` issues (no outside PRs accepted currently) |

---

## 2. Primary Source Video & Related Media

| Resource | URL / Local Path | Details |
| --- | --- | --- |
| **Source Video** | https://youtu.be/7K14OLdGvu8 | *"AI Agents Just Got a New Programming Language (Blood is INSANE)"* — Igor Kudryk (13:24, 2026-12-27) |
| **Local Video Metadata** | [`video/7K14OLdGvu8_metadata.json`](video/7K14OLdGvu8_metadata.json) | Sanitized extracted chapters, metrics, tags, description |
| **Local Video Description** | [`video/7K14OLdGvu8.description`](video/7K14OLdGvu8.description) | Chapter timestamps & link |
| **Video Breakdown Doc** | [`01_VIDEO_BREAKDOWN_7K14OLdGvu8.md`](01_VIDEO_BREAKDOWN_7K14OLdGvu8.md) | Complete chapter analysis + fact-check vs. cloned upstream repos |

---

## 3. Agent Skills & Machine-Readable Docs (Ready to Reuse)

| File | Local Copy | Upstream Source |
| --- | --- | --- |
| **Agent Skill Entry** | [`agent_skills/blood/SKILL.md`](agent_skills/blood/SKILL.md) | `repos/blood/skills/blood/SKILL.md` |
| **Repo Agent Rules** | [`agent_skills/AGENTS.md`](agent_skills/AGENTS.md) | `repos/blood/AGENTS.md` |
| **Language Reference** | [`agent_skills/blood/references/language.md`](agent_skills/blood/references/language.md) | `repos/blood/skills/blood/references/language.md` |
| **Checker Error Codes** | [`agent_skills/blood/references/errors.md`](agent_skills/blood/references/errors.md) | `repos/blood/skills/blood/references/errors.md` |
| **First-Party Packages** | [`agent_skills/blood/references/packages.md`](agent_skills/blood/references/packages.md) | `repos/blood/skills/blood/references/packages.md` |
| **Traps & Silent Clones** | [`agent_skills/blood/references/traps.md`](agent_skills/blood/references/traps.md) | `repos/blood/skills/blood/references/traps.md` |
| **15+ Passing Examples** | [`agent_skills/blood/examples/`](agent_skills/blood/examples/) | `repos/blood/skills/blood/examples/` |

---

## 4. Deep-Dive Upstream Documentation (Inside Cloned `repos/blood/docs/`)

- [`docs/features/ownership-spec.md`](repos/blood/docs/features/ownership-spec.md) — All 16 ownership rules with accepted/refused examples
- [`docs/compiler-workflow.md`](repos/blood/docs/compiler-workflow.md) — Compiler workflow, testing, debugging (`--trace`, `--fuzz`, `--replay`), cache layout
- [`docs/targets.md`](repos/blood/docs/targets.md) — Every supported `--target` triple & `--emit` output
- [`docs/windows-bootstrap.md`](repos/blood/docs/windows-bootstrap.md) — Experimental native Windows x86-64/ARM64 bootstrap & install guide
- [`docs/guide/ownership.md`](repos/blood/docs/guide/ownership.md) — Ownership & zero-RC guide
- [`docs/guide/effects.md`](repos/blood/docs/guide/effects.md) — Services, layers, bundles, failures, `defer`/`errdefer`
- [`docs/guide/concurrency.md`](repos/blood/docs/guide/concurrency.md) — Structured concurrency, `PoolTasks`, `Tasks.Deterministic`, channels, atomics
- [`docs/guide/ui.md`](repos/blood/docs/guide/ui.md) — Native GPU UI & terminal UI guide
- [`docs/guide/perf.md`](repos/blood/docs/guide/perf.md) — Profiling & benchmarking guide
- [`docs/blood-defaults.md`](repos/blood/docs/blood-defaults.md) — Runtime defaults, trade-offs & overrides
- [`pkg/verify/README.md`](repos/blood/pkg/verify/README.md) — Full `pkg/verify` formal verification & simulation manual
- [`bench/wasm/README.md`](repos/blood/bench/wasm/README.md) — Freestanding Wasm32 benchmark duel vs. Rust

---

## 5. Editor Support (`repos/blood/editors/`)

- **VS Code** (`editors/`)
- **Zed** (`editors/zed/`)
- **Neovim** (`editors/nvim/`)
- **Sublime Text** (`editors/sublime/`)
- **Tree-sitter & TextMate grammars** (`editors/tree-sitter/`, `editors/textmate/`)
- **Built-in Language Server:** `blood lsp`

---

## 6. Notable Overnight Community Projects (Mentioned in Launch Coverage)

- **WebDevCody:** 1 million zombies browser simulation (WebAssembly)
- **Robert Courson:** 1.6 MB macOS computer-use tool & *Blood Transfusion* file-drop utility
- **Richard Artoul:** B-tree port (~13 minutes)
- **Dan van der Merwe:** *Dracula* Rust agent port to Blood
- **Charlie Marsh (creator of Ruff / uv):** Clean-slate Python parser comparison (1.5× faster in Blood vs. 2× faster with same clean-slate design in Rust)

---

## 7. Unrelated Namesake (For Disambiguation Only)

- **Justin Kindrix's Blood** — https://github.com/jkindrix/blood (research language exploring Vale-style generational references, Koka algebraic effects, Julia multiple dispatch, and Unison content-addressing; **not** `anomalyco/blood`).

---

## 8. Install Scripts (Inspect Before Running)

- **macOS / Linux:** `https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.sh` (local copy: `repos/blood/tools/install/install.sh`)
- **Windows (experimental):** `https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.ps1` (local copy: `repos/blood/tools/install/install.ps1`)

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
