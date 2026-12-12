# Security policy

Please **do not open a public issue** for a security problem. Report it
privately through GitHub's
[private vulnerability reporting](https://github.com/ShravanPaladugula/wisp/security/advisories/new)
with enough detail to reproduce it. We'll acknowledge it as soon as we can.

## Deployment notes

- Wisp is built to run as a kiosk on a trusted local network. The API has
  **no authentication**: don't expose port 8000 to the internet.
- Keep secrets in `.env`, which is gitignored. Never commit it.
- `scripts/snyk_scan.sh` scans dependencies and code; `GET /api/health`
  reports the most recent scan.
