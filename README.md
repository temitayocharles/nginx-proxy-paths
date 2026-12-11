# NGINX proxy path lab

A tiny parcel status service works behind an intentionally misconfigured NGINX proxy. The proxy starts and serves the static notice, but its API requests go to the wrong upstream path and the app sees no forwarded host or scheme.

**Finish:** preserve the upstream `/api/` path and query string, forward the original host and scheme, and keep the existing API and static response cache policies distinct.

Start with [RUNBOOK.md](RUNBOOK.md). You need Docker with Compose, Python 3, and curl. Everything runs on your computer with fictional data and a loopback-only port. No cloud account, credentials, or shared infrastructure is needed. This is a practice setup, not production configuration.

`app/` is the frozen service contract. `nginx/default.conf` is the configuration to diagnose. `scripts/verify.py` is the repeatable acceptance check. The starting version is supposed to fail that check.

MIT licensed. See [LICENSE](LICENSE).
