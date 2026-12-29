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
