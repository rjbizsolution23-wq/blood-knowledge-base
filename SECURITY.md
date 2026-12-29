<!-- RJ-BRAND-HEADER -->
<p align="center">
  <img src="assets/rj_business_solutions_logo.jpg" alt="RJ Business Solutions Logo" width="92" />
</p>
<p align="center"><strong>RJ Business Solutions</strong> &bull; <em>Empowering Generational Wealth</em> &bull; Architected by <strong>Rick Jefferson</strong></p>

---

# Security Policy

## Reporting a Vulnerability in This Repository

If you discover a security issue in `blood-knowledge-base` (e.g., unsafe SQL/path handling in `brain_engine.py`, `mcp_brain_server.py`, or `install_global.py`, or an accidentally committed credential), please **do not** open a public issue.

Email **[rickjefferson@rickjeffersonsolutions.com](mailto:rickjefferson@rickjeffersonsolutions.com)** with:
- A concise description of the issue
- Steps or a minimal repro
- Suggested impact / severity

We will acknowledge receipt and coordinate a fix promptly.

## Security Boundaries of Blood (`anomalyco/blood` `0.x`)

This repository documents an **early pre-alpha programming language**. Always keep these upstream caveats in mind:
- **Ownership checker gaps:** Pre-alpha Blood can still accept some unsafe programs. Report Blood compiler/runtime vulnerabilities privately to [anomalyco/blood Security Advisories](https://github.com/anomalyco/blood/security/advisories/new).
- **Unaudited crypto & TLS:** `std.crypto`, BLAKE3 in `std.hash`, `pkg/bls`, `pkg/jwt`, `pkg/kzg`, `pkg/merkle`, `pkg/secp256k1`, `pkg/tls`, `pkg/tls/io`, and `pkg/http/tls` are **unaudited — do not use them in production**. Terminate TLS upstream (Caddy, nginx, HAProxy, Cloudflare).
- **HashDoS warning:** `std.Map`, `std.Set`, and `std.OrderedMap` are unseeded. Always use **`std.SecureMap<K, V>`** for untrusted keys.
- **Native FFI:** `allow_ffi: true` grants full process privileges (not a sandbox).
- **Untrusted caches:** Never reuse a `.blood/` cache folder from an untrusted repository.

---

<!-- RJ-BRAND-FOOTER -->
<p align="center">
  <img src="assets/rj_logo.svg" alt="RJ Business Solutions Emblem" width="44" /><br />
  <strong>RJ Business Solutions</strong> &mdash; <em>Empowering Generational Wealth</em><br />
  Founder &amp; Architect: <strong>Rick Jefferson</strong> &bull; <a href="mailto:rickjefferson@rickjeffersonsolutions.com">rickjefferson@rickjeffersonsolutions.com</a> &bull; <a href="https://rickjefferson.com">rickjefferson.com</a><br />
  Mansfield DFW HQ: 99 Regency Pkwy., Suite 305, Mansfield, TX 76063 &bull; (817) 587-4783<br />
  Brand Palette: Deep Navy <code>#071426</code> &bull; Metallic Gold <code>#C5A059</code> &bull; Cyan Accent <code>#4FD1E0</code>
</p>
