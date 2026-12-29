<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Blood Compiler Architecture, Tooling, Packages & Benchmarks

Grounded directly in cloned `anomalyco/blood` (`df48e3cd`) and `anomalyco/blood-benchmarks` (`0e90979c`).

---

## 1. Self-Hosting Compiler Pipeline (`compiler/`)

Blood's compiler is **written in Blood itself** (using native host bindings where required; Rust/Go are confined strictly to benchmark twins, and Python is forbidden in `anomalyco/blood` and enforced by `blood-dev kaizen --strict`).

| Stage | Directories | Responsibilities |
| --- | --- | --- |
| **Front end** | `syntax/`, `ingest/`, `resolve/`, `rewrite/` | Lexing, parsing, AST, namespace resolution, mechanical migration rewriter (`blood rewrite`). |
| **Types, derives & CTFE** | `check/`, `derive/`, `eval/`, `comptime/` | Type checking, trait/service resolution, `@derive` expansion & `const` evaluation on the **BIR VM**. |
| **Ownership, CFG & BIR** | `cfg/`, `own/`, `prove/`, `bir/`, `ir/` | 16-rule zero-lifetime ownership/origin analysis, bounds prover, contracts, Blood Intermediate Representation (BIR). |
| **Codegen, linking & backends** | `codegen/`, `emit/`, `llvm/`, `asm/`, `link/`, `dev/`, `dev_arm64/`, `dev_x64/` | LLVM IR lowering (`-O3` default in release since `v0.0.15`; `--lto=thin` ThinLTO), freestanding/WASI Wasm32, direct dev backends. |
| **Store & query engine** | `store_v2/`, `query/`, `codec/` | Definition-addressed incremental store, transitive cone digests, test verdict cache (`Pure` vs `HostEffectful`). |
| **Driver & tooling** | `drive/`, `drive_core/`, `diag/`, `print/`, `lint/`, `find/`, `lsp/`, `runner/` | CLI, compact/JSON diagnostics, linter + `--fix`, symbol map/show, LSP server, VM/native test runner. |

### Store-Backed Incremental Architecture & Cache (`v0.0.23`+)
- Since `v0.0.23`, Blood stores incremental state **outside** the project checkout:
  - **Linux/macOS:** `~/.cache/blood` (`$XDG_CACHE_HOME/blood`)
  - **Windows:** `%LOCALAPPDATA%\blood\cache`
  - **Override:** `BLOOD_CACHE_DIR` (absolute, outside checkout) or per-command `--db DIR` / `$BLOOD_DB`.
- **Layout:** `v1/ws/<key>/f<format>/` holds a workspace's store (definitions, summaries, verdict cache, compiled objects).
- **Auto-pruning:** Trims to 85% once over 10 GiB (`BLOOD_CACHE_MAX_GB`). Run `blood cache prune [--max-gb N] [--dry-run]` for manual cleanup.
- **How this differs from Salsa/Cargo:** Rather than treating crates as monolithic compilation units, Blood indexes individual definitions and their interprocedural type/effect/ownership summaries in `store_v2/`, keying test verdicts on compiler image + target + `BLOOD_*` settings + **transitive cone digest**.
- **Two test execution engines:**
  - **BIR VM (`--engine vm`):** Deterministic cooperative fibers (`Tasks.Deterministic`, `SimClock`), `std.Tape` replay, `--trace` (last 256 events + local values on trap).
  - **Native (`--engine native`):** Full LLVM-compiled execution for OS threads (`PoolTasks`), real host I/O, and speed.

---

## 2. Supported Build Targets (`--target`)

From `repos/blood/docs/targets.md`:

| Short Name | Canonical LLVM Triple | Outputs (`--emit`) | Status |
| --- | --- | --- | --- |
| `macos-arm64` | `aarch64-apple-darwin` | `exe`, `cdylib`, `staticlib`, `dylib`, `ir` | CI-tested (macOS 15+); release binary |
| `linux-x64` | `x86_64-unknown-linux-gnu` | `exe`, `cdylib`, `staticlib`, `dylib`, `ir` | CI-tested (Ubuntu 24.04); release binary |
| `linux-arm64` | `aarch64-unknown-linux-gnu` | `exe`, `cdylib`, `staticlib`, `dylib`, `ir` | Release CI (cross-built, QEMU-smoked) |
| `windows-x64` | `x86_64-pc-windows-msvc` | `exe`, `cdylib`, `dylib`, `ir` | **Experimental**; CI-tested (`windows.yml`) |
| `windows-arm64` | `aarch64-pc-windows-msvc` | `exe`, `cdylib`, `dylib`, `ir` | **Experimental**, cross-compile only |
| `wasm32-unknown` (`wasm32`) | `wasm32-unknown-unknown` | `exe`, `cdylib`, `ir` | CI-tested (`ui-preview`); needs `wasm-ld` |
| `wasm32-wasi` (`wasi`/`wasip1`) | `wasm32-wasip1` | `exe`, `cdylib`, `ir` | Cross-compile (no syscalls linked) |
| `android-arm64` | `aarch64-unknown-linux-android28` | `exe`, `cdylib`, `dylib`, `ir` | Cross-compile (NDK API 28+) |
| `ios-arm64` / `ios-sim-arm64` / `maccatalyst-arm64` / `tvos-*` / `visionos-*` / `watchos-*` | Apple app triples | `staticlib`, `ir` | Cross-compile on macOS (Xcode SDK) |
| *(triple only)* | `{x86_64,aarch64}-unknown-linux-musl` | `exe`, `staticlib`, `ir` | Cross-compile (`musl-dev` / `BLOOD_MUSL_SYSROOT`) |

- Note: `--emit dylib` supports hot-reload paired with an `--export-rt` host built by the same Blood version. `--emit cdylib`/`staticlib` + `--emit-header PATH` generates C headers.

---

## 3. Complete `blood` CLI Reference

| Category | Command | Key Flags / Notes |
| --- | --- | --- |
| **Create & Learn** | `blood new [PATH]` | `--name PKG`, `--lib`, `--workspace` |
| | `blood guide [topic\|list]` | Offline guides: `packages`, `ffi`, `effects`, `bytes`, `concurrency`, `testing`, `ui`, `perf`, `style`, `naming`, `upgrading`, `std`, `traps` |
| | `blood map [PATH\|GLOB...]` | `--sig`, `--docs`, `--all`, `--deps`, `--outline`, `--kind fn\|type\|trait\|impl\|test` |
| | `blood show SYM...` | `--sig`, `--docs`, `--callers`, `--expanded` (see `@derive` expansion!) |
| **Load & Check** | `blood load DIR` | `--stage-only` skips checking |
| | `blood check [PATH\|SYM...]` | Incremental type + effect + ownership verdict |
| | `blood lint [NAME\|FILE...]` | `--fix [--dry-run]`, `--dead [--entry NAME]`, `--json` |
| | `blood rewrite` | `--to VER \| --pass NAME \| RULES.blood` (Linux/macOS mechanical sweeps) |
| **Test & Verify** | `blood test [TARGET...]` | `-k TEXT`, `--all-reaching`, `--list`, `--dev\|--release`, `--guard[=underflow]`, `--seed N`, `--seeds N\|START:COUNT`, `--fuzz N\|Ns`, `--replay TOKEN`, `--trials N`, `--shrink-probes N`, `--engine vm\|native`, `--trace`, `--timeout SEC`, `--show-output`, `--update`, `--slowest N`, `--failed`, `--last` |
| **Build & Measure** | `blood build [ENTRY]` | `-o OUT`, `--dev\|--release`, `--opt z\|...`, `--lto=thin`, `--pgo`, `--asan\|--tsan\|--ubsan`, `--symbols`, `--emit exe\|dylib\|cdylib\|staticlib\|ir`, `--emit-header PATH`, `--target TRIPLE`, `--std-store DIR` |
| | `blood run [ENTRY\|FILE]` | `--dev\|--release`, `--symbols`, `--target TRIPLE`, `-- ARGS...` |
| | `blood bench` | `-k SUBSTR`, `--compare REF`, `--save`, `--twin` |
| | `blood profile ENTRY` | `--alloc`, `--heap-live`, `--compare TAG\|PATH`, `--against CMD` |
| **Ecosystem** | `blood pkg <subcmd>` | `add`, `remove`, `update`, `lock`, `fetch`, `why`, `info` |
| | `blood cache prune` | `--max-gb N`, `--dry-run` |
| | `blood toolchain <subcmd>` | `install <ver>`, `list`, `default <ver>`, `use <ver>` |
| | `blood update` | `--check`, `--offline` |
| | `blood daemon <subcmd>` | `start`, `stop`, `status`, `serve [--stdio]` (`BLOOD_DAEMON=1`) |
| | `blood lsp` | Language Server Protocol (VS Code, Zed, Neovim, Sublime Text) |

**Global flags:** `--db`, `--store-branch` (not `test`), `--json`, `--color`/`--no-color`, `--format=tty|compact|json`, `--frozen`, `--read-only-store`, `--self-profile[-json]`, `--self-profile-trace`, `--all-errors`.

---

## 4. Batteries-Included Inventory (`std/`, `pkg/`, `apps/`)

### Standard Library Highlights (`std/`)
- **Core & Memory:** `core`, `copy`, `mem`, `arena`, `cell`, `slot_map`, `soa`, `worklist`, `heap`, `btree`, `vec`, `map`, `slice`, `tuple`, `option`, `result`, `ord`, `iter`, `sort`
- **Text, Bytes & Data:** `text`, `bytes`, `unicode`, `utf16`, `enc`, `mime`, `parse`, `json`, `url`, `uuid`, `path`, `cli`, `compress` (deflate, gzip, zstd)
- **Math & SIMD:** `num`, `bits`, `bit`, `bigint`, `algebra`, `math`, `rand`, `simd`, `cpu`
- **Systems & Concurrency:** `os`, `sys` (`Fs`, `MemFs`, `Clock`, `Env`, `Stdio`, `Process`, `Net`, `Unix`, `Dns`, `Poll`, `Signals`, `Tty`, `Random`, `TlsRoots`, `Host`), `ffi`, `tasks`, `sync`, `sim`, `ws`, `time`
- **Observability, Testing & Unaudited Crypto:** `log`, `perf`, `hot`, `meta`, `draw`, `gen`, `tape`, `test`, `asserts`, `bind`, `patch`, `hash` (BLAKE3 — **unaudited**), `crypto` (**unaudited**)

### First-Party Packages (`pkg/` — 90+ Packages)

| Domain | Packages |
| --- | --- |
| **Data formats** | `arrow` (early), `cbor` (early), `config`, `csv`, `gguf` (early), `html` (early), `md`, `mermaid`, `msgpack` (early), `parquet` (early), `pdf`, `proto`, `proto.gen`, `semver` (early), `toml`, `xml`, `yaml` (early) |
| **Compression & archives** | `brotli`, `lz4` (early), `snappy` (early), `tar`, `xz` (early), `zip` |
| **Databases** | `bsqlite`, `bsqlite.cabi`, `kv`, `pg`, `redis` (early), `sql`, `sql.sqlite`, `sql.pg` |
| **Networking** | `grpc`, `http` (HTTP/1.1, HTTP/2, OpenAPI, SSE, WS), `http.h3` (early), `http.tls`, `jsonrpc` (early), `jwt` (early), `mcp` (early), `mcp.stdio` (early), `quic` (early), `tls`, `tls.io` |
| **Text & search** | `ansi`, `diff`, `fuzzy`, `grammar`, `regex`, `syntax`, `tree_sitter` |
| **Collections & numbers** | `bitmap` (early), `blas` (early), `blas.cblas`, `cache` (early), `decimal` (early), `graph` (early), `kmeans`, `math`, `math.tex`, `pool`, `ratelimit` (early), `rational` (early), `schedule`, `sketch` (early), `trie` (early), `uint` (early) |
| **Cryptography (unaudited)** | `bls` (early), `kzg` (early), `merkle` (early), `secp256k1` (early) |
| **UI & terminals** | `ui`, `ui.app`, `ui.desktop`, `ui.terminal`, `ui.android`, `ui.web`, `ui.authority`, `ui.doc`, `ui.handoff`, `ui.render_plan`, `ui.tokens`, `tui`, `terminal`, `vt`, `pty` |
| **Graphics, audio & time** | `audio`, `audio.sfx`, `color`, `ffv1` (early), `flac` (early), `gpu`, `image`, `image.cabi`, `materials`, `motion`, `noise`, `shader`, `svg`, `time`, `timeline` |
| **Systems & verification** | `abi`, `binfmt`, `blood_core`, `git` (early), `git.config` (early), `jni` (early), `log`, `lua` (early), `metrics` (early), `objc`, `otel` (early), `otel.grpc`, `otel.http`, `verify`, `walk`, `watch`, `watch.cabi` |

### First-Party CLI Apps (`apps/` — 25 Tools)
`bawk2`, `bbat`, `bbench`, `bcsv`, `bdev`, `bdiff`, `bdu`, `bfd`, `bfzf`, `bgrep`, `bhash`, `bjq`, `blood-loc`, `blood-sd`, `blood-tools`, `bmd`, `bpm`, `bproto`, `bsed`, `bsort`, `bsqlite`, `bterm`, `btoml`, `bwc`.

---

## 5. Benchmark Atlas (From Cloned `blood-benchmarks` `v0.0.17` & `bench/wasm`)

> [!IMPORTANT]
> Per `blood-benchmarks/README.md`, `v0.0.17` receipts were captured on a **shared 8-vCPU cloud VM** (`AMD EPYC 9554P 64-Core`, Linux x86_64) and are tagged **`exploratory`** (not bare-metal publishable). `> 1.00×` = Blood faster; `< 1.00×` = Blood slower. Zero `unsafe` across 113 `.blood` files.

### Selected Headline Suites (`v0.0.17`)

| Suite | Workload | Blood | Rival | Relative | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| `image`† | 4K photo PNG decode | 272.1 ms | 882.2 ms (`libpng 1.6.43`) | **3.24×** | qualified faster |
| `json` | `gsoc-2018.json` stream (`Pull` vs `simdjson OD`) | 17.57 ms | 25.14 ms | **1.43×** | qualified faster |
| `zlib` | Silesia-12 decompress (`libdeflate x86-64-v3`) | 945.8 ms | 1,204 ms | **1.27×** | dir. faster (expl.) |
| `json` | `twitter.json` DOM (`Doc` vs `yyjson`) | 30.55 ms | 31.54 ms | 1.03× | inconclusive |
| `lz4` | Silesia-12 block decompress (`liblz4 1.10.0`) | 1,116 ms | 1,046 ms | **0.94×** | inconclusive |
| `clbg-kernels` | 5-kernel geomean vs `clang-23 -O3` | 5 kernels | 1.00× base | **0.98×** | provisional |

### Honest Losses & Compile-Scale Caveats (`v0.0.17`)

| Workload | Blood | Rival | Relative | Key Caveat |
| --- | ---: | ---: | ---: | --- |
| `compile-scale` leaf check (1.045M LOC) | **77.84 ms** | 541.2 ms (`cargo check --workspace`) | **6.95×** | Batch Cargo, not `rust-analyzer`; linear 50-pkg monomorphic chain |
| `compile-scale` mid check (1.045M LOC) | **80.53 ms** | 7,568 ms (`cargo check --workspace`) | **93.99×** | Same caveat |
| `compile-scale` warm no-op test | **46.71 ms** | 14,182 ms (`cargo test --workspace`) | **303.60×** | Cargo ran 50 doctests (no `--lib`) |
| `compile-scale` **leaf dev build** | 9,480 ms | **742.9 ms** (`cargo build`) | **0.08×** | **12.8× slower** (Go: 1,458 ms) |
| `compile-scale` **mid dev build** | 11,258 ms | **7,374 ms** (`cargo build`) | **0.65×** | 1.5× slower (Go: 2,431 ms) |
| `compile-scale` **cold release build** | 62,462 ms | **41,805 ms** (`cargo build --release`) | **0.67×** | 1.5× slower |
| `compile-scale` **leaf single test** | 1,056 ms | **667.3 ms** (`cargo test -p pkg_49 --lib`) | **0.63×** | 1.6× slower |
| `json` typed `twitter.json` | 48.35 ms | **34.84 ms** (`yyjson extract`) | **0.72×** | 342.6M vs 323.4M insns |
| `spectral-norm` (CLBG) | 394.5 ms | **329.4 ms** (`clang-23 -O3`) | **0.83×** | dir. slower |
| `nbody` (CLBG) | 198.6 ms | **185.5 ms** (`clang-23 -O3`) | **0.93×** | 0 vs 3 FMA |

*(Self-build `bootstrap_closure`, 1.58M non-blank / 1.69M total LOC: cold `blood load .` 83.3s, `body_edit_check` median **143.0 ms**, `body_edit_build_dev` 24.9s.)*

### Freestanding WebAssembly Size Duel (`repos/blood/bench/wasm/README.md`)
Measured 2026-12-22 — Blood `0.0.18` vs Rust `1.100.1`, 6 workloads (`csv_parse`, `csv_count`, `regex_teddy`, `json_ndjson`, `blake3_4mb`, `sha256_4mb`), SIMD128, zero host imports, pinned checksum parity:

| Build Profile | Blood Raw | Rust Raw | Blood Gzip | Rust Gzip | Delta (Gzip) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Speed (default `-O3`) | **228,558 B** | 255,238 B | **70,195 B** | 95,585 B | **-26.6%** |
| Size (`--opt z` / `opt-level="z"`) | **154,361 B** | 200,803 B | **56,040 B** | 74,777 B | **-25.1%** |
| Size + `wasm-opt -Oz` | **140,377 B** | 175,300 B | **52,093 B** | 71,464 B | **-27.1%** |

*(Note: `regex_teddy` is explicitly flagged `excluded_from_wins: true` in the harness because `pkg/regex` uses a `v128` SIMD prefilter while Rust's `aho-corasick` runs scalar on Wasm.)*

---

## 6. Security & Production Readiness Audit Matrix

From `repos/blood/.github/SECURITY.md`:

| Area | Status | Guidance |
| --- | --- | --- |
| **Ownership Checker** | Early pre-alpha (**known gaps**) | Still accepts some unsafe programs; treat safe-code crashes/corruption as compiler bugs. |
| **Cryptography** (`std.crypto`, `std.hash` BLAKE3, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`) | **Unaudited** | Do NOT use in production. `arm64` and `--dev` lack dynamic constant-time tests; Argon2 is outside checks. |
| **TLS** (`pkg/tls`, `pkg/tls/io`, `pkg/http/tls`) | **Unaudited** | Terminate TLS upstream (Caddy, nginx, HAProxy, Cloudflare) or link an audited native library. |
| **Hash maps** (`std.Map`, `std.Set`, `std.OrderedMap`) | Deterministic unseeded hash | Not HashDoS-safe; use **`std.SecureMap<K, V>`** (SipHash-1-3) for untrusted keys. |
| **Package permissions (`caps` / `ffi`)** | Capability-gated for external deps | `allow_ffi: true` is **trusted native code (not a sandbox)**. Downloaded packages cannot use `std.Unsafe` directly. |
| **Build cache (`.blood/`)** | Untrusted input hazard | Never reuse a `.blood/` directory from an untrusted repo; delete and let Blood rebuild. |
| **Windows x86-64 / ARM64** | **Experimental (`0.x`)** | CI self-hosts x86-64; UI/full test suites not re-run since store rewrite. WSL2 recommended for daily dev. |
| **Telemetry** | Zero phoning home | Sends no usage data. Optional local command log `~/.blood/calls.jsonl` is **off** unless `BLOOD_CALLS` is set. |

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
