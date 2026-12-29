<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Contributing to Blood Knowledge Base & Lang Brain OS

Thank you for helping make **the most accurate, verified, agent-native Blood programming language resource on GitHub**! Whether you're fixing a single `v0.0.25` syntax detail, contributing a `pkg/verify` model-checking lab, sharing your own Blood demo, or keeping docs aligned with new `0.x` releases — **you are welcome here and will be credited.**

## Ground Rules (Why Builders Trust This Repo)

1. **Verify against the real `anomalyco/blood` compiler or repo.** Never copy unverified web-summary syntax or conflate `anomalyco/blood` with `jkindrix/blood`.
2. **Zero hallucinated citations.** Every ArXiv ID, DOI, benchmark number, and URL must come from a real, verifiable source.
3. **Document trade-offs honestly.** Keep pre-alpha limitations, unaudited crypto/TLS warnings, ownership-checker gaps, and benchmark losses front and center.
4. **No secrets or machine-specific paths.** Never commit API keys, tokens, `.env` files, or personal absolute paths (e.g., `C:\Users\...` or `/home/...`).
5. **Keep it clean and beginner-friendly.** Blood comments use `//` or `///` only (never `/* */`), and new `.blood` examples should follow `v0.0.25` conventions.

## Ways to Contribute

| Contribution Type | Where to Go |
| --- | --- |
| **Share a Blood project, demo, or talk** | Open a [Submit Resource issue](.github/ISSUE_TEMPLATE/submit_resource.yml) or PR into `06_RESOURCES_AND_ECOSYSTEM_DIRECTORY.md` |
| **Add a `.blood` lab or example** | Add to `blood_playground/` or `examples/` and update `catalog.json` |
| **Track a new Blood `0.x` release** | Update syntax, error codes, or CLI docs and note the exact compiler version (`blood --version`) |
| **Add a verified CS paper** | Add to `04_ACADEMIC_PAPERS_AND_THEORY_COMPENDIUM.md` and `catalog.json` (venue, authors, year, verified DOI if available) |
| **Improve the FTS5 / FastMCP Brain** | Update `brain_engine.py`, `mcp_brain_server.py`, or `brain_cli.py` and add a pytest case in `tests/test_blood_brain.py` |
| **Pick up a beginner task** | Filter Issues by [`good first issue`](https://github.com/rjbizsolution23-wq/blood-knowledge-base/labels/good%20first%20issue) or [`help wanted`](https://github.com/rjbizsolution23-wq/blood-knowledge-base/labels/help%20wanted) |

## Local Development & Verification Workflow

```sh
# 1. Fork & clone your fork
git clone https://github.com/<your-username>/blood-knowledge-base.git
cd blood-knowledge-base

# 2. Create a topic branch
git checkout -b feat/my-blood-contribution

# 3. Install test deps
python -m pip install pytest mcp

# 4. Run checks (matches GitHub Actions CI exactly)
python scripts/search_kb.py --verify --ci
python brain_cli.py build
python -m pytest tests/test_blood_brain.py -v
```

If you also want the upstream shallow clones locally for cross-checking:
```sh
python scripts/bootstrap_repos.py
python scripts/search_kb.py --verify
```

If you add or edit `.blood` code and have `blood` installed (WSL2 Ubuntu / Linux / macOS):
```sh
cd blood_playground
blood check .
blood lint .
blood test --engine vm
```

## Pull Request Process

1. Keep PRs focused and small (one lab, one doc update, or one Brain feature per PR).
2. Complete the checklist in [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md).
3. Ensure CI (`CI`) passes on Python `3.11` and `3.12`.
4. We review PRs promptly and credit contributors in release notes and the Community Showcase!

## Code of Conduct

All participants are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
