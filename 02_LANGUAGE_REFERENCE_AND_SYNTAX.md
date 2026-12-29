<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Blood Language Reference & Syntax (`v0.0.25` Verified)

Every keyword, signature, rule, and example in this document is verified directly against the cloned upstream repository `anomalyco/blood` (`skills/blood/SKILL.md`, `skills/blood/references/language.md`, `docs/features/ownership-spec.md`, `docs/guide/effects.md`, `docs/guide/concurrency.md`, `pkg/verify/README.md`).

> **Canonical File Extension:** `.blood` · **Manifests:** `package.blood`, `workspace.blood`

---

## 1. Quick Translation Table (Write This, Not That)

| Write (Idiomatic Blood `v0.0.25`) | Avoid (Invalid / Legacy) | Notes |
| --- | --- | --- |
| `namespace app.cart` | `import ...` / `use ...` | Dotted namespace; no imports! Use qualified paths (`@prelude` items resolve bare). |
| `// line` / `/// doc` | `/* block */` | Block comments are refused (`syntax_error`). |
| `pub fn` / `priv fn` | bare new items | Under planned `pub`-only rule, bare items flip to package-private. |
| `let i: u64 = 0`; `i += 1` | `let mut i = 0` | `let` is mutable by default until borrowed; `let mut` is rejected (`old_syntax`). |
| `@derive(Copy)` / `linear struct` | `copy struct` | Bitwise-copy types derive `Copy`; `linear` enforces exact-once consumption. |
| `f(mut x)`, `f(move x)` | `f(x)` for `mut`/`move` | Call-site modes are explicit; receiver `mut` on dot calls (`v.push(x)`) is automatic. |
| `fn f(x: T) -> U needs { S } fails { E }` | `needs`/`fails` before `-> U` | Return type comes first; `tests` infer `fails`. |
| `.Some(x)`, `.None`, `.Ok(x)`, `.Err(e)` | `Option.Some { value: x }` | Rule P′: sole named field takes position 0. Bare `Some(x)`/`None` refused in expressions. |
| `if x is .Some(v)` / `let .Some(v) = x else { return }` | 2-arm `match` returning `bool` | Pattern predicate with payload binding. |
| `loop (i: u64 = 0, acc: u64 = 0) { ... continue(i + 1, acc) }` | `recur(..)` | Stateful tail loop (no guaranteed general TCO!). |
| `provide { std.mem.Arena } { .. }` | `region { .. }` | Scoped arena allocation; slices cannot escape the block. |
| `xs.filter { x => x.ok }`, `A -> B` | `xs.filter(\|x\| x.ok)`, `\|A\| -> B` | Canonical brace closures & arrow types (`v0.0.17`+). |
| `retry() { refresh() }` | `retry { refresh() }` | Zero-arg trailing closure needs `()` or `{ => ... }`. |
| `x.to_u64()` | `x as u64` | No `as` cast; integer `to_*()` truncates/extends unchecked without trapping. |
| `"hi $name (${u.age + 1})"` | `"hi " + name`, `"$u.age"` | No `+` on `str`. Escape literal dollar as `$$`. |
| `'\n'`, `','`, `x + 1`, `[]`, `Map.new()` | `10u8`, `1u64`, `Vec.new<T>()` | Omit suffixes/generics when type flows from slot. No `b'x'` syntax. |
| `v.get_view(i)` / `v.get_cloned(i)` | `v.get(i)?` when absence is normal | `v[i]` borrows (traps OOB); `v.get(i)` clones and fails `NotFound`. |
| `std.sys.Stdio.write_out(s)?` | `std.os.print(s)` | `std.os.print` needs FFI (`std.os.Libc`); `Stdio` is inside `Host`. |
| `pub fn main() -> u8` | `std.os.exit(1)` | Returned `u8` is the exit status. `std.os.args()[0]` is first arg (not exe name). |

---

## 2. Files, Namespaces, Types & Visibility

```blood
namespace shop.cart

/// A line item in the cart.
pub struct Line {
    pub sku: str
    pub qty: u64 = 1     // default field value
}

@derive(Copy, std.Eq)
pub enum Status {
    Open
    Paid { at: u64 }     // Rule P': construct as .Paid(ts) or Status.Paid(ts)
}

const MAX_LINES: u64 = 100

/// Companion method: first param matches the type, callable as `line.total()`.
pub fn Line.total(l: Line) -> u64 { l.qty * 3 }
```

- **No imports:** Every definition lives in its dotted `namespace`.
- **`@prelude` types (bare):** `Vec`, `Box`, `Option`, `Result`, `Map`, `Set`, `Ordering`, `NotFound`, `Eq`, `Copy`, `Storable`, `Portable`, `Shareable`, `Shared`, `Mutex`, `Atomic`.
- **Visibility:** Use `pub` for exported items/fields and `priv` for hidden items/fields. Note that `priv fn Type.method(...)` is visible **only inside its own file**; sibling files in the same package+namespace share free `priv fn helper(...)` directly.
- **No `usize`:** Blood uses explicit `u8`/`u16`/`u32`/`u64` and `i8`/`i16`/`i32`/`i64` (plus `f16`/`f32`/`f64`). Unsigned comparisons (`==`, `<`, etc.) and unsigned shift counts implicitly zero-extend narrower unsigned operands.
- **Arithmetic is checked by default** in both `--dev` and `--release`. Use `@overflow(wrap)` on functions requiring wrapping math (div/rem still trap on `/0` and `MIN / -1`).
- **Refinement types & runtime contracts:**
  - `type Percent = u64 where self <= 100` (proves statically on literals/guards; `Percent(n)` traps, `Percent.check(n)` returns `Option`).
  - `requires cond` and `ensures { r => cond }` are **runtime** entry/exit contracts on free functions (blaming caller vs. callee; skipped on `fail`). Not general static proofs, though they feed bounds-check elimination and LLVM.

---

## 3. Memory Model, Zero-RC Buffers & The 16 Ownership Rules

On 64-bit hosts:
- `buf<T>` is a 24-byte `{ ptr, len, cap }` value (single owner, **zero hidden refcounts or CoW**).
- `Vec<T>` wraps one `buf<T>`; `Box<T>` is an 8-byte unique heap pointer; `Map<K, V>` holds 5 buffers plus a growth counter.
- `str` is 24 bytes with **inline SSO up to 23 bytes**.
- Only `Shared<T>`, `Channel<T>`/`Sink<T>`, and `std.sys.Waker` use atomic reference counting.
- Recursive enums have headerless, uniquely owned heap cells with stackless `.clone()`.

### Parameter Modes

| Signature | Call Site | Meaning |
| --- | --- | --- |
| `x: T` | `f(x)` | Read-only borrow (default). Writing = `cannot_mutate_immutable_borrow`; moving = `moved_read_param`. |
| `mut x: T` | `f(mut x)` | Exclusive mutable borrow (`v.push(x)` auto-inserts receiver `mut`). |
| `move x: T` | `f(move x)` | Transfers ownership into callee (sinks like `Vec.push`/`Map.insert` consume by `move`). |

### The 16 Ownership Rules (from `docs/features/ownership-spec.md`)

Rules **1–14 and 16 are implemented**; Rule **15 (stored capturing closures)** is design-only today:

1. **Explicit argument access:** Signature declares read / `mut` / `move`.
2. **Moved values are gone:** Reading after `move s` is `use_after_move` until reassigned.
3. **NLL-style last-use loans:** A loan ends at the holder's last use.
4. **Disjoint struct fields:** A live view of `g.name` does not block writing `g.score`.
5. **Interprocedural mutation summaries:** Calling `advance(mut g)` (which only mutates `g.score`) keeps a view of `g.name` alive! *(Rust refuses this!)*
6. **Element places:** `rows[i].n = 5` mutates in place; `let r = rows[i]` is a view (writing `r.n` mutates local copy, leaving `rows` alone).
7. **Two-phase arg-0 `mut`:** `v.push(v.len())` evaluates arguments left-to-right before locking `v`. Aliasing two arguments with `mut` fails `call_aliases`/`aliased_call_arguments`.
8. **Temporarily empty `mut` places:** You can move `p.a` out and refill it without `mem::replace`; exiting empty is `mut_place_empty`.
9. **Moved struct is gone whole:** Reassign whole `p`, not one field.
10. **Never move from index:** `keep(v[0].clone())` or `std.mem.take`/`Vec.replace`/`Vec.take` (`move v[0]` is `move_from_index`).
11. **Inferred view origins:** Returned views stay tied to their source (`-> view str from { a, b }` sets an explicit ceiling). Branch-returning-view / branch-mutating-source works natively *(Polonius-class pattern Rust rejects!)*.
12. **Arena confinement:** Slices from `provide { std.mem.Arena }` cannot escape (`region_escape_return`).
13. **View fields:** Struct fields may hold `view T`, keeping the lender live through moves/clones of the holder.
14. **View collections:** `Vec<view str>` holds views; `Vec<str>` holds owned strings only.
15. **Stored capturing closures (NOT YET BUILT):** Capturing closures pass directly into `T -> R` parameters; only non-capturing, infallible, needs-free functions/closures store as `fn(T) -> R`.
16. **Block-scope escape check:** A view of a local cannot outlive its owning block (`view_escapes`).

### Linear Types (`linear struct` / `linear enum`) & `?Discard`
- Must be consumed **exactly once** (`linear_not_consumed`, `linear_copy`). Construction/destructuring is sealed to the declaring package+namespace+realm.
- Examples: `std.os.Fd`, `std.os.DirFd`, `std.ReadMap`, `std.tasks.Task<T, E>`, `std.sync.Shared<T>`, `std.sync.Mutex<T>`, `std.sync.Channel<T>`, `kv.KvDb`.
- Plain `<T>` on `fn`/`impl`/`trait` implies `Discard`. Use `<T: ?Discard>` for linear-generic functions (`Vec.new_linear<T>()`, `push_linear`, `pop_linear`, `drain_with`).

---

## 4. Typed Effects, Services, Layers & Checked Failures

### Declaring Services, Layers & Bundles
```blood
pub service Greeter default Greeter.Plain {
    fn greet(name: str) -> str
}

pub layer Greeter.Plain: Greeter {
    fn greet(name: str) -> str { "hi $name" }
}

pub bundle Quiet = { std.sys.Clock.Fixed, Greeter.Plain }
```

- **Topological wiring & LIFO teardown:** Inside one `provide { ... }`, Blood sorts distinct-service dependencies in any order and drops stateful layers LIFO.
- **Middleware stacking:** Same-service wrappers (`layer S.Wrap: S needs { S } { fn op(...) { ... } .. }`) stack left-to-right above the base; trailing `..` forwards omitted non-`priv` ops.
- **Built-in test layers (zero mocks):**
  - `std.sys.MemFs` (in-memory filesystem with virtual FDs)
  - `std.sys.Clock.Fixed`, `std.sys.Clock.Test` (controllable clock)
  - `std.sys.Env.Test` (isolated env vars)
  - `std.sys.Stdio.{Capture, Null, BrokenPipe, Full}`
  - `std.sys.Process.Test`
  - `std.sim.NetEnv` / `std.sim.SimNet` (in-memory sockets)
  - `std.tasks.Tasks.Deterministic` / `std.tasks.SimClock` (seeded cooperative fibers on BIR VM)
- **Host bundle:** `provide { std.sys.Host }` charges capabilities lazily per stateless member used (`Fs`, `Clock`, `Process`, `Net`, `Unix`, `Dns`, `Poll`, `Signals`, `Env`, `Stdio`, `Tty`, `Random`, `TlsRoots` — excludes `std.os.Libc` and `std.tasks.*`).

### Failures, `?`, `??`, `try`/`catch`, `defer`/`errdefer`
- Error types must satisfy `Discard` (`fails { TooBig }` or `fails { std.sys.IoError }`).
- `fail .BadInput` infers the enum type from the function's `fails` row.
- `?` propagates failures (or `.None`/`.Err(e)` when returning `Option`/`Result`). `??` supplies a default.
- `try f()` without `catch` converts a single-error call into `Result<T, E>`.
- `defer` runs LIFO on all structured exits (fallthrough, `return`, `?`, `fail`, `break`, `continue`), **not** on runtime traps. `errdefer` runs only on failure and cannot fail.

---

## 5. Closures, `@derive` & Traits

### Brace Closures (`v0.0.17`+)
```blood
v.sort_by { a, b => b.n.cmp(a.n) }
v.sort_by { (a: Row, b: Row) -> Ordering => b.n.cmp(a.n) }
retry() { refresh() }
schedule({ => refresh() })
```
- Inside `if`, `while`, `match`, `for` headers, parenthesize trailing closures: `if (xs.any { x => x > 0 }) { ... }`.
- Second-class closures (`T -> R`) can capture and be called/forwarded, but cannot be stored or returned. First-class function pointers (`fn(A) -> B`) have zero captures, `needs`, or `fails`.

### Structural Traits & `@derive`
- **Built-in derives:** `@derive(Copy, Eq, Ord, Hash, Show, Default, std.Json, std.SoA, std.Draw, sql.Row, http.Api, bind.Pack, cli.Command, abi.C, abi.Metal, verify.Statechart)`.
- **Forbidden derives/impls:** Do **not** write `@derive(Clone)` or `impl std.Clone` — `std.Clone`, `std.Copy`, `std.Discard`, `std.Storable`, `std.Portable`, and `std.Shareable` are decided structurally from a type's parts.
- **Operator traits:** Only `std.Eq` (`==`, `!=`) and `std.Ord` (`< <= > >=`). Arithmetic operators are non-overloadable built-ins. No trait objects (`dyn Trait` is `unsupported_type` — use `enum`, `<T: Trait>`, or `service` + `layer`).

---

## 6. Structured Concurrency (`std.tasks` & `std.sync`)

- Lexical task groups:
  - `let (a, b) = all { expr1, expr2 }` — joins heterogeneous arms; failure cancels siblings.
  - `race { a, b }` — first result (value or failure) wins; cancels & joins siblings.
  - `race_ok { a, b }` — first success wins; returns first source-order error if all fail.
  - `scope { ... }` / `scope(max_concurrency = N) { ... }` — bounds forked linear `Task<T, E>` handles (`Task.join(move t)`, `Task.join_ok(move t)`, `Task.cancel(move t)`).
  - `with_timeout(d) { ... }` — cancels, joins, fails `std.tasks.Timeout`.
- Parallel CPU work: `par_map`, `par_for`, `par_map_dynamic` (work-stealing), `par_for_chunks_mut`.
- Sync primitives: `Atomic<T>`, inline linear `Mutex<T>`, atomic-RC linear `Shared<T>` (`x.share()` inside `fork`), linear MPMC `Channel<T>` / `Sink<T>`, `WaitFlag`, `CancelToken`/`CancelSource`.
- Providers: `std.tasks.PoolTasks` (OS threads; inline `width() == 1` on `wasm32`) and `std.tasks.Tasks.Deterministic` (virtual-time cooperative fibers on `blood test --engine vm`).

---

## 7. Built-In Verification (`std.Tape` & `pkg/verify`)

1. **Runner-native property tests:**
   ```blood
   test "all rows fit on the pages" (seed: u64, mut random: std.Tape) {
       let rows = random.pick(1000)
       assert (rows / 25) * 25 >= rows
   }
   ```
   Runs seeds `0..7` by default, shrinks failures via ShortLex, and prints a reproducible `bt1_` `--replay` token (`--fuzz 30s`, `--seeds 0:64`, `--trace`).
2. **`pkg/verify` formal & simulation engines:**
   - **Exhaustive BFS model checking:** `spec.explore(...)` (`Exact` or symmetry-`Folded` via `Symmetric<S>`).
   - **Temporal liveness:** `spec.liveness(...)` — `Eventually` (`<>P`), `AlwaysEventually` (`[]<>P`), `EventuallyAlways` (`<>[]P`), `LeadsTo` (`P ~> Q`) under `Weak`/`Strong` fairness via iterative Tarjan SCCs.
   - **Conformance & refinement:** `spec.conform(...)`, `spec.refine(...)`, `spec.refine_out(...)` (exact-only).
   - **Linearizability:** `spec.linearizable(...)` — Wing–Gong search with Lowe's memo over coupled key components.
   - **Differential & PBT:** `verify.property`, `verify.compare` (fast vs. oracle).
   - **Reachability & Swarm testing:** Antithesis-style `ReachTracker` (`always`, `sometimes`, `reachable`, `maximize`, `minimize`) + Groce 64-bit `SwarmMask`.
   - **Mutation gates:** `verify.breaks` / `verify.assert_all_break` to verify planted bugs are caught.
   - **Visualization:** `@derive(verify.Statechart)` renders Mermaid `stateDiagram-v2` diagrams.

---

## 8. High-Impact Gotchas & Silent-Clone Traps

- **HashDoS warning:** `std.Map`, `std.Set`, and `std.OrderedMap` are **unseeded**! Use `std.SecureMap<K, V>` (SipHash-1-3) for untrusted keys.
- **Silent clones:** `Vec.get(i)`, `Vec.slice(a, b)`, `Vec.filter(...)`, `Map.get(k)`, `Map.keys()`, and `OrderedMap.get(k)` clone! Prefer `get_view`, `v.view_of()[a..b]`, `retain`, `keys_view`, `for_each`, `into_entries`, and `std.mem.{take,replace,swap}`.
- **Keep `: view str` on slices:** `let tail: view str = s[a..b]` guarantees zero-alloc borrow; dropping `: view str` can allocate an owned `str` for slices `> 23` bytes.
- **`str.clear()` taints `Pure` tests:** Calling `str.clear()` demotes tests to uncacheable `HostEffectful`; use a fresh `""` or `std.bytes.Bytes.clear`.
- **No guaranteed TCO:** Always use stateful `loop (...) { ... continue(...) }` for unbounded loops.
- **Non-blocking socket partial sends:** Use `std.sys.Net.send_from(fd, tx, from)` instead of `Net.send`.
- **Zero-match test exit:** `blood test` exits `2` when zero tests match.
- **`callee_facts` cascade:** Fix the first compiler error first; `callee_facts` echoes it down the call graph.
- **`dbg(expr)`:** Prints to stderr with `file:line` in dev builds; **stripped with warning in release** and **banned (`dbg_in_external`) in external dependencies**.

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
