<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Blood Mastery Curriculum (6-Week / 12-Module Roadmap)

A structured, hands-on engineering roadmap to go from zero to mastering **Blood (`anomalyco/blood`)** — whether writing `.blood` directly or orchestrating AI coding agents with Blood's built-in skill.

> **Windows Tip:** Windows x86-64 native Blood is **experimental** in `0.x`. For the fastest learning loop, install Blood inside **WSL2 (Ubuntu 24.04)** with Clang 16+ and `wasm-ld`, or use macOS 15+ Apple Silicon / Linux x86-64.

---

## Week 1 — Foundations & Agent-Native Workflow

### Module 1: Environment Setup, CLI & The Inner Loop
- **Learn:** Install Blood (or inspect `repos/blood/tools/install/install.sh`). Master the cache model (`~/.cache/blood`), `blood new`, `blood load`, `blood test`, `blood check`, `blood lint`, `blood guide`, `blood map --sig`, and `blood show --docs`.
- **Read:** `README.md`, `agent_skills/blood/SKILL.md`, `repos/blood/skills/blood/examples/hello.blood`.
- **Hands-on Lab:** Create a project (`blood new greeter`), inspect generated `package.blood`, add a sibling `*_tests.blood` file, and observe how `blood test` runs only reachable tests.
- **Pass Criteria:** Can explain the difference between inner loop (`blood test`) and finish gate (`blood check && blood lint`).

### Module 2: Syntax, Namespaces, Types & Control Flow
- **Learn:** Dotted `namespace` (zero imports), `pub`/`priv` visibility, structs with defaults and `..p`, Rule P / Rule P′ enums (`.Some(x)`, `.Ok(x)`), `if is`, `let ... else`, stateful `loop (...) { ... continue(...) }`, `str` interpolation (`$x`, `${expr}`), `@overflow(wrap)`, and explicit `.to_u64()` conversions.
- **Read:** `02_LANGUAGE_REFERENCE_AND_SYNTAX.md` (§1–§2), `repos/blood/skills/blood/examples/tour.blood` and `ints.blood`.
- **Hands-on Lab:** Port a small CSV-line parser and score aggregator (compare against `repos/blood/skills/blood/examples/top3.blood`) with zero `as`, zero `let mut`, and zero `/* */` comments.
- **Pass Criteria:** Clean `blood check` + `blood lint` + passing tests.

---

## Week 2 — Zero-RC Ownership & Memory Mastery

### Module 3: The 16 Ownership Rules & Zero-Lifetime Thinking
- **Learn:** Read / `mut` / `move` modes, 24B `buf<T>`, 23B inline SSO `str`, NLL last-use loans, disjoint struct fields, interprocedural mutation summaries (Rule 5), Polonius-style branch return (Rule 11), `view str` annotations, and `provide { std.mem.Arena }`.
- **Read:** `repos/blood/docs/features/ownership-spec.md`, `examples/01_ownership_and_modes.blood`.
- **Hands-on Lab:** Reproduce and fix 6 intentional checker refusals: `cannot_mutate_immutable_borrow`, `use_after_move`, `live_view`, `move_from_index`, `view_escapes`, and `region_escape_return`.
- **Pass Criteria:** Can predict which expressions compile vs. fail without running the checker, and avoid every silent clone (`get_view`, `retain`, `std.mem.take`, `Vec.replace`).

### Module 4: Linear Types, `defer`/`errdefer` & Zero-Allocation Hot Paths
- **Learn:** `linear struct`/`linear enum`, `?Discard` generics (`Vec.new_linear`, `drain_with`), `defer` vs `errdefer` LIFO unwinding, `@budget(max_heap_allocs: 0)`, `std.bytes.Bytes`, and `std.SecureMap` vs unseeded `std.Map`.
- **Read:** `repos/blood/skills/blood/examples/defer.blood` and `bytes.blood`, `agent_skills/blood/references/traps.md`.
- **Hands-on Lab:** Build a streaming line processor reusing a single `std.bytes.Bytes` buffer inside a loop with a `@budget(max_heap_allocs: 0)` test wrapper.
- **Pass Criteria:** Zero heap allocations inside the hot loop, zero `linear_not_consumed` errors, and no `str.clear()` purity taint.

---

## Week 3 — Typed Effects, Services & Zero-Mock Architecture

### Module 5: `service`, `layer`, `bundle`, `needs`, `fails` & `provide`
- **Learn:** Separating effect interfaces from implementations, middleware wrapping layers with trailing `..`, stateful layers with LIFO cleanup, checked failures (`fails { E }`, `?`, `??`, `try`/`catch`), and `caps` in `package.blood`.
- **Read:** `repos/blood/docs/guide/effects.md`, `repos/blood/skills/blood/examples/memfs.blood`, `examples/02_services_and_testing.blood`.
- **Hands-on Lab:** Build a config-and-journal library declaring `needs { std.sys.Fs, std.sys.Clock }`. Write a logging wrapper layer using `..`, and test it 100% offline with `provide { std.sys.MemFs, std.sys.Clock.Test }`.
- **Pass Criteria:** Zero real disk writes or sleeps during `blood test`; all error paths explicitly covered without `SilentCatch`.

### Module 6: Idiomatic CLIs (`@derive(cli.Command)`), JSON & Diagnostics
- **Learn:** `@derive(cli.Command)`, `std.path.OsPath`, `cli.RawOperand`, `@derive(std.Json)`, zero-copy `std.json.Cursor`, and decoding `blood --json check` / `blood --json lint`.
- **Read:** `repos/blood/skills/blood/examples/cli/main.blood`, `repos/blood/apps/bjq/` and `apps/bcsv/`.
- **Hands-on Lab:** Build a CLI tool that reads JSON/CSV, filters records, and prints structured output with clean exit codes (`0`/`1`/`2`).
- **Pass Criteria:** Uses `std.json.Cursor` (zero-copy DOM-free scan) and passes `--dev` and `--release` builds.

---

## Week 4 — Verification & Formal Methods (`std.Tape` & `pkg/verify`)

### Module 7: Property-Based Testing, Shrinking & Replay Tokens
- **Learn:** Runner-native `(seed: u64, mut random: std.Tape)` tests, `verify.property`, `verify.compare` (differential testing vs. oracle), `--fuzz`, `--seeds`, `--trace`, and `bt1_` replay tokens.
- **Read:** `repos/blood/pkg/verify/README.md`, `examples/03_property_and_model_checking.blood`.
- **Hands-on Lab:** Plant a subtle off-by-one bug in a ring buffer or pagination encoder, catch it with `std.Tape` shrinking, verify the minimal counterexample via `--replay`, and lock it as a regression test.
- **Pass Criteria:** Mastered differential testing (`fast` vs. reference oracle) and `verify.breaks` mutation gates.

### Module 8: Explicit-State Model Checking, Liveness & Linearizability
- **Learn:** `Model<S, A>`, `Spec.explore` (exact & symmetry-`Folded`), `Spec.liveness` (Tarjan SCCs under weak/strong fairness), `Spec.conform`/`refine`/`refine_out`, `Spec.linearizable` (Wing–Gong + Lowe's memo), `ReachTracker`, `SwarmMask`, and `@derive(verify.Statechart)` Mermaid output.
- **Read:** `repos/blood/pkg/verify/model_tests.blood` and `liveness_tests.blood`.
- **Hands-on Lab:** Model a bounded retry queue or mutex protocol with 3 invariants and 1 liveness property; export its Mermaid `stateDiagram-v2` chart; verify a planted deadlock is caught by `verify.breaks`.
- **Pass Criteria:** Returns `Proved { stats: .Graph { ... } }` on the clean model and `Violated` with shortest witness on the mutant.

---

## Week 5 — Concurrency, Databases, Networking & Native/Web Targets

### Module 9: Structured Concurrency & Deterministic Simulation
- **Learn:** `scope`, `scope(max_concurrency = N)`, `all`, `race`, `race_ok`, `with_timeout`, linear `Task<T, E>`, `CancelToken`, `Atomic<T>`, `Mutex<T>`, `Shared<T>`, `Channel<T>`/`Sink<T>`, `par_map`, `par_for_chunks_mut`, and `Tasks.Deterministic` on `--engine vm`.
- **Read:** `repos/blood/docs/guide/concurrency.md`, `repos/blood/skills/blood/examples/concurrency.blood`, `examples/04_structured_concurrency.blood`.
- **Hands-on Lab:** Build a replicated hedged-read client (inspired by `repos/blood/examples/easyracer/`) tested deterministically with `Tasks.Deterministic` + `SimClock` on `blood test --engine vm` and run natively on `PoolTasks`.
- **Pass Criteria:** Zero leaked tasks, zero `worker_violation` errors, deterministic reproduction of timeout and cancellation paths.

### Module 10: SQL (`bsqlite`/`sql`), HTTP (`@derive(http.Api)`) & Native/WASM Builds
- **Learn:** `@derive(sql.Row)`, `sql.sqlite.Memory`, `@derive(http.Api)` with `http.Call.Loopback`, `pkg/ui` scoped builders (`ui.app.run`), and freestanding `--target wasm32-unknown-unknown --opt z` builds.
- **Read:** `repos/blood/bench/everyday/todobackend/`, `repos/blood/pkg/ui/examples/checklist.blood`, `repos/blood/bench/wasm/README.md`.
- **Hands-on Lab:** Build a tiny JSON REST API backed by `bsqlite`, tested purely in-memory via `sql.sqlite.Memory` + `http.Call.Loopback` (no open sockets!). Also compile a pure data function to `.wasm` and inspect its gzipped size.
- **Pass Criteria:** Zero network sockets in unit tests; standalone `.wasm` module with 0 host imports.

---

## Week 6 — Agentic Mastery, Compiler Internals & Capstones

### Module 11: Agent-Orchestrated Engineering With `skills/blood/SKILL.md`
- **Learn:** Feeding `agent_skills/blood/SKILL.md` + `AGENTS.md` to coding agents, enforcing `blood test` inner loops and `blood check && blood lint` finish gates, leveraging `blood --json` output, and auditing agent-generated code for `caps`, `allow_ffi`, unaudited crypto/TLS, and silent clones.
- **Hands-on Lab:** Give an AI coding agent a spec for a CLI utility using `blood_knowledge_base/agent_skills/blood/SKILL.md` and watch it iterate through `blood test` → `blood check` → `blood lint` → `blood build`. Audit every line of `package.blood` (`caps`, `ffi`) and check for `std.SecureMap` on untrusted keys.

### Module 12: Exploring Blood's Self-Hosting Compiler & Benchmarks
- **Learn:** Trace a simple expression through `compiler/syntax/` → `resolve/` → `check/` → `own/` → `bir/` → `llvm/` → `store_v2/`, and read `blood-benchmarks` JSON receipts (`instructions:u`, ABBA interleaving, A/A noise checks).
- **Read:** `03_COMPILER_ARCHITECTURE_AND_TOOLING.md`, `repos/blood/compiler/README.md`, `repos/blood-benchmarks/METHODOLOGY.md`.
- **Hands-on Lab:** Use `blood show --expanded`, `blood test --trace`, and `blood profile` on your own app to find and eliminate an allocation hotspot.

---

## 3 Graduated Capstone Projects

| Capstone | Scope | Verification Bar |
| --- | --- | --- |
| **1. `blogfmt` (Pure CLI Tool)** | Structured log/JSON filter using `@derive(cli.Command)`, `std.json.Cursor`, `std.bytes.Bytes`, and `std.SecureMap`. | `@budget(max_heap_allocs: 0)` hot loop, `std.Tape` fuzz run (`--fuzz 30s`), clean `blood check && blood lint`. |
| **2. `walqueue` (Verified Embedded Queue)** | Durable write-ahead log queue over `std.sys.Fs` + `bsqlite`, with `pkg/verify` state-machine spec (safety + liveness + linearizability). | 100% offline tests under `MemFs` + `Clock.Test`; `Proved` exact model + `verify.breaks` catches 2 planted bugs + Mermaid statechart exported. |
| **3. `edgecalc-wasm` (Dual Native + Wasm Engine)** | High-throughput CSV/JSON/Regex analytics core exposed both as a native `http.Api` server (loopback-tested; TLS behind Caddy/nginx) and as a freestanding `wasm32-unknown-unknown` `--cdylib` (`--opt z`). | Zero host imports in `.wasm`, pinned SHA-256 parity between native and Wasm outputs, zero `unsafe`, audited `caps`. |

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
