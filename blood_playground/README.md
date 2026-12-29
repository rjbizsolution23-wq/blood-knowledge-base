<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="../assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Blood Playground

Ready-to-run starter workspace containing 4 progressive lab test suites grounded in Blood `v0.0.25`.

## Quick Start (WSL2 Ubuntu / Linux / macOS)

```sh
export PATH="$HOME/.blood/bin:$PATH"
export BLOOD_DAEMON=1

blood load --stage-only .
blood test
blood test --engine vm --trace
blood test --fuzz 10s
blood check
blood lint
blood run
```

## Labs

| File | Covers |
| --- | --- |
| `main.blood` | Entry point, `std.sys.Stdio`, smoke test |
| `lab01_ownership_tests.blood` | Disjoint fields, Rule 5, Rule 11 Polonius return, in-place `retain` |
| `lab02_effects_tests.blood` | `service`, `layer`, `..` middleware, `needs`/`fails`, `MemFs`, `Clock.Test`, `Stdio.Capture` |
| `lab03_property_tests.blood` | `requires`, `@overflow(wrap)`, `std.Tape` property-based tests + shrinking |
| `lab04_concurrency_tests.blood` | `std.tasks`, `all`, `race_ok`, `Tasks.Deterministic` |

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="../assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
