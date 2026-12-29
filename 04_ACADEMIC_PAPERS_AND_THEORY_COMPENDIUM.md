<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Academic Papers & Computer Science Theory Compendium for Blood

Blood (`anomalyco/blood`) did not invent its ideas in a vacuum — it synthesizes **five decades of programming languages, systems, and verification research** into a single cohesive language designed for fast agentic loops. Every citation below is a real, verified publication (**zero invented ArXiv IDs or DOIs**).

---

## Pillar 1: Mutable Value Semantics, Second-Class References & Linear Types

Blood achieves memory safety with **zero garbage collection, zero hidden reference counts, and zero Rust-style lifetime annotations** through single-owner 24-byte buffers, explicit call-site modes (read / `mut` / `move`), inferred view origins, and optional `linear` types (`?Discard`).

### Verified Core Papers

1. **Racordon, D., Shabalin, D., Zheng, D., Abrahams, D., & Saeta, B. (2022).** *"Implementation Strategies for Mutable Value Semantics."*
   - **Venue:** *Journal of Object Technology* (JOT), Vol. 21, No. 2, pp. 2:1–11.
   - **DOI:** `10.5381/jot.2022.21.2.a2`
   - **Connection to Blood:** Formalizes how single-ownership, second-class references at function boundaries, and part-wise in-place mutation enable local reasoning and native performance without arbitrary aliasing. *(Important difference: the paper highlights CoW for dynamic containers, whereas Blood deliberately rejects hidden CoW/refcounts in favor of explicit `.clone()` and zero-RC 24B `buf<T>`!)*
2. **Osvald, L., Essertel, G., Wu, X., Alayón, L. I. G., & Rompf, T. (2016).** *"Gentrification Gone Too Far? Affordable 2nd-Class Values for Fun and (Co-)Effect."*
   - **Venue:** *Proceedings of the ACM SIGPLAN International Conference on Object-Oriented Programming, Systems, Languages, and Applications* (OOPSLA 2016).
   - **Connection to Blood:** Directly illuminates Blood's **second-class brace closures** (`T -> R`), which can capture local borrows and be passed down the stack or forwarded to other second-class slots without escaping into heap fields or return values (`second_class_closure`).
3. **Wadler, P. (1990).** *"Linear Types Can Change the World!"*
   - **Venue:** *IFIP TC 2 Working Conference on Programming Concepts and Methods* (1990).
   - **Connection to Blood:** Theoretical foundation for Blood's `linear struct` / `linear enum` (`std.os.Fd`, `std.tasks.Task<T, E>`, `std.sync.Shared<T>`, `std.sync.Mutex<T>`, `std.sync.Channel<T>`) and `<T: ?Discard>` exact-once resource discipline.

---

## Pillar 2: Algebraic Effects, Row Typing & Effects as Capabilities

Blood declares side effects (`needs { std.sys.Fs }`) and typed failures (`fails { std.sys.IoError }`) in function signatures and resolves implementations statically via `service`, `layer`, `bundle`, and `provide { ... }`.

### Verified Core Papers

4. **Plotkin, G., & Pretnar, M. (2009 / 2013).** *"Handlers of Algebraic Effects."*
   - **Venue:** *European Symposium on Programming* (ESOP 2009); expanded in *Logical Methods in Computer Science* (LMCS 2013).
   - **Connection to Blood:** Established the mathematical foundation separating *effect signatures* (operations a program performs) from *effect handlers* (interpretations supplied by the caller). Blood's `service` / `layer` / `provide` separation adapts this paradigm statically at compile time without runtime delimited-continuation overhead for ordinary service calls.
5. **Leijen, D. (2017).** *"Type Directed Compilation of Row-Typed Algebraic Effects."*
   - **Venue:** *ACM SIGPLAN Symposium on Principles of Programming Languages* (POPL 2017) — **Koka**.
   - **Connection to Blood:** Introduced practical extensible effect rows and evidence-passing compilation. Blood's `needs { ... }` and `fails { ... }` rows follow the same philosophy of making side effects explicit and statically tracked inside function signatures.
6. **Brachthäuser, J. I., Schuster, P., & Ostermann, K. (2020).** *"Effects as Capabilities: Effect Handlers and Lightweight Effect Polymorphism."*
   - **Venue:** *OOPSLA 2020* (`Proc. ACM Program. Lang.`) — **Effekt**.
   - **Connection to Blood:** Reframes effect types as **capabilities required from the caller's context**, eliminating heavy effect-polymorphism boilerplate. This is the closest conceptual twin to Blood's `needs { Service }` + `provide { Layer }` + `caps: [...]` package authority model.

---

## Pillar 3: Demand-Driven Incremental & Definition-Addressed Compilation

Blood's headline inner-loop speed (~0.2s single-line check across 3.6M LOC, `77.84 ms` on the synthetic 1.045M LOC `compile-scale` leaf check, `143.0 ms` on its own 1.58M LOC self-build closure) relies on `compiler/store_v2/` and `compiler/query/` caching per-definition summaries and transitive cone digests.

### Verified Core Papers & Systems

7. **Hammer, M. A., Khoo, Y. P., Hicks, M., & Foster, J. S. (2014).** *"Adapton: Composable, Demand-Driven Incremental Computation."*
   - **Venue:** *ACM SIGPLAN Conference on Programming Language Design and Implementation* (PLDI 2014).
   - **Connection to Blood:** Formalizes Demanded Computation Graphs (DCG) — recomputing only the subgraph affected by changed inputs when observed by a query (`blood check`, `blood test`).
8. **Mokhov, A., Mitchell, N., & Peyton Jones, S. (2018).** *"Build Systems à la Carte."*
   - **Venue:** *ICFP 2018* (`Proc. ACM Program. Lang.`).
   - **Connection to Blood:** Classifies build/query engines along **scheduling** (restarting vs. suspending) and **rebuilder** (early-cutoff verifying traces vs. dirty-bit) axes. Blood's `store_v2` uses content digests and early cutoff on transitive cones so body-only edits that don't change public signatures or ownership summaries avoid invalidating callers!
9. **Related Engineering Systems:**
   - **Salsa / `rustc` Red-Green Incremental Query System:** Query-based memoization used by `rust-analyzer` and `rustc` (Blood pushes this further by storing definitions outside crate boundaries in a user-level persistent store).
   - **Unison Language (Content-Addressed Codebase):** Identifies definitions by cryptographic hash rather than file path — conceptually aligned with Blood's hash-addressed store and test-verdict cache (though Blood keeps canonical `.blood` files on disk for Git/agents).

---

## Pillar 4: Property-Based Testing & Internal Test-Case Reduction

Blood builds property-based testing directly into the language test runner (`test "name" (seed: u64, mut random: std.Tape)`) and into `pkg/verify` (`verify.property`, `verify.compare`) with deterministic `bt1_` replay tokens and ShortLex shrinking.

### Verified Core Papers

10. **Claessen, K., & Hughes, J. (2000).** *"QuickCheck: A Lightweight Tool for Random Testing of Haskell Programs."*
    - **Venue:** *ACM SIGPLAN International Conference on Functional Programming* (ICFP 2000).
    - **Connection to Blood:** Invented automated property-based testing with generators and shrinking. Blood turns the generator-and-shrinker pattern into a first-class compiler/runner primitive.
11. **MacIver, D. R., & Donaldson, A. F. (2020).** *"Test-Case Reduction via Test-Case Generation: Insights from the Hypothesis Reducer."*
    - **Venue:** *European Conference on Object-Oriented Programming* (ECOOP 2020).
    - **Connection to Blood:** **This is the exact architecture of `std.Tape` + `std.tape.ShrinkCursor`!** Rather than writing per-type external shrinkers, Blood records a flat tape of random byte/integer draws and shrinks the *underlying tape* using ShortLex order — automatically shrinking *any* user-defined `@derive(std.Draw)` type, nested struct, or concurrent interleaving!

---

## Pillar 5: Explicit-State Model Checking, Linearizability & Deterministic Simulation

`pkg/verify` ships an extraordinary formal-methods toolkit inside pure Blood (`caps: []`).

### Verified Core Papers

12. **Holzmann, G. J. (1997).** *"The Model Checker SPIN."*
    - **Venue:** *IEEE Transactions on Software Engineering*, Vol. 23, No. 5 (May 1997).
    - **Connection to Blood:** Foundation of explicit-state BFS/DFS state-space exploration, deadlock detection, and temporal liveness checking (`<>P`, `[]<>P`, `<>[]P`, `P ~> Q` under weak/strong fairness via Tarjan SCCs) — directly implemented in `pkg/verify/space.blood` and `pkg/verify/liveness.blood`.
13. **Wing, J. M., & Gong, C. (1993).** *"Testing and Verifying Concurrent Objects."*
    - **Venue:** *Journal of Parallel and Distributed Computing* (JPDC), Vol. 17, No. 1–2 (1993).
    - *(With Lowe's memoization refinement in Gavin Lowe, 2017, "Testing for Linearizability".)*
    - **Connection to Blood:** Directly named in `pkg/verify/README.md`: `Spec.linearizable` implements **Wing–Gong search with Lowe's memo** over coupled key components, handling indeterminate calls (`return_t: .None`).
14. **Zhou, J., et al. (2021).** *"FoundationDB: A Distributed Unbundled Transactional Key Value Store."*
    - **Venue:** *ACM SIGMOD International Conference on Management of Data* (SIGMOD 2021).
    - **Connection to Blood:** Popularized **Deterministic Simulation Testing (DST)** — swapping OS clocks, networks, disks, and task schedulers for seeded deterministic simulators so months of distributed failures reproduce from a single integer seed. Blood builds DST into the **language itself** via `std.sys.MemFs`, `std.sys.Clock.Test`, `std.sim.SimNet`, `std.tasks.Tasks.Deterministic`, `std.tasks.SimClock`, and `bt1_` replay tokens.
15. **Groce, A., Zhang, C., Eide, E., Chen, Y., & Regehr, J. (2012).** *"Swarm Testing."*
    - **Venue:** *ACM SIGSOFT International Symposium on Software Testing and Analysis* (ISSTA 2012).
    - **Connection to Blood:** Directly implemented as `verify.SwarmMask` (64-bit feature/fault mask in `pkg/verify/reach.blood`) alongside Antithesis-style `ReachTracker` (`always`, `sometimes`, `reachable`, `maximize`, `minimize`).

---

## Pillar 6: Structured Concurrency

16. **Smith, N. J. (2018).** *"Notes on structured concurrency, or: Go statement considered harmful."*
    - **Publication:** Technical essay / Trio design note (2018).
    - **Connection to Blood:** Explains why unbounded fire-and-forget `spawn`/`go` breaks resource cleanup, error propagation, and cancellation. Blood's `scope { ... }`, `all { ... }`, `race { ... }`, `race_ok { ... }`, `with_timeout(d) { ... }`, and linear `Task<T, E>` enforce strict lexical lifetimes for every concurrent task.

---

## Pillar 7: Agent-Native Language Design & Eval-Gated DX

Blood introduces a distinct **2026 systems-engineering synthesis** beyond classic PL papers:
1. **Eval-Gated Language Evolution:** Grammar rules, error messages, and formatting are evaluated against autonomous coding agents' measured pass rates and token cost (`AGENTS.md`: *"Eval-gated DX"*).
2. **Version-Locked Local Skills (`AGENTS.md` + `skills/blood/SKILL.md`):** Language documentation ships inside the compiler repo and CLI (`blood guide`, `blood map --sig`, `blood show --docs`), tested in CI by `skill_drift_tests.blood` and `check-examples` so docs never drift from code.
3. **One Canonical Idiom:** Eliminating redundant syntax (`let mut`, `|x|`, `as`, `/* */`, multiple mock libraries) compresses the agent search space and cuts hallucination rates.
4. **Effect Signatures as Audit Boundaries:** `needs { ... }` + `package.blood` `caps: [...]` let both humans and automated harnesses immediately see whether a third-party or agent-written module can touch disk, network, process, or FFI.

---

## Appendix: Disambiguation — `anomalyco/blood` vs. `jkindrix/blood`

Because both repositories share the name "Blood" and overlap on terms like "effects" and "memory safety", **always keep them strictly separate**:

| Dimension | **`anomalyco/blood`** (Anomaly / OpenCode, `blood-lang.org`) | **`jkindrix/blood`** (Justin Kindrix, PL research repo) |
| --- | --- | --- |
| **Covered by Video `7K14OLdGvu8`?** | **YES** | No |
| **Memory safety mechanism** | Compile-time ownership & inferred view origins (zero-RC, no lifetimes) | Generational references (Vale-inspired runtime generation checks) |
| **Effects mechanism** | Static `service` / `layer` / `needs` / `fails` / `provide` | Dynamic algebraic effects & handlers with resumptions (Koka-inspired) |
| **Dispatch** | Static traits + companion methods (`Type.method`) | Multiple dispatch (Julia-inspired) |
| **Code storage** | `.blood` files + out-of-tree incremental `store_v2` | Content-addressed definitions (Unison-inspired) |
| **Linearity** | `linear struct`/`enum` + `?Discard` | Linear/affine types |
| **Compiler** | Self-hosting Blood compiler -> LLVM / Wasm32 | Research compiler |
| **Verification** | Native `std.Tape` + `pkg/verify` (BFS, liveness, linearizability, DST) | Spec documents (`GRAMMAR.md`, `FORMAL_SEMANTICS.md`, `MEMORY_MODEL.md`) |

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
