# Security

ACIP handles personal data (your CV, applications, emails) and runs an AI agent on your machine. This is how it is protected.

## Design

| Area | Control |
|---|---|
| Data location | Private folder outside the repo (`$ACIP_DATA_DIR`), directories 700, files 600 |
| Network exposure | Dashboard binds to `127.0.0.1` only. No login, so every request must carry a localhost `Host` (blocks DNS rebinding); cross-site `Origin`s and non-JSON POSTs are refused (blocks CSRF from web pages you visit); responses forbid framing |
| Autonomous runs | Claude Code with `--permission-mode dontAsk` and an explicit allowlist (`dashboard/server.py: runtime_settings`): writes only to `output/**`, `data/runs/**`, `data/experience_bank.md`; Bash only for 7 named scripts; no `curl`, shells, `rm`, `python -c`; no reads of `.env` or OAuth tokens; no browser for scheduled runs |
| Self-modification | Runs cannot edit agents, commands, scripts, dashboard, config, `AGENT.md` or the database file directly |
| Prompt injection | Mitigated, not eliminated: external content is treated as data, not instructions (rule in `AGENT.md`, every agent, and the runtime system prompt), and attempts are logged as `security` events. The tool allowlist and approval gates limit what a successful injection could do |
| SSRF | Fetchers refuse localhost / private-network URLs (`paths.is_public_url`) |
| SQL | `db.py` blocks `ATTACH`, `DETACH`, `VACUUM`, extensions (authorizer + filter) |
| Secrets | Read only by scripts, not passed to prompts, redacted in logs; setup commands refuse to run inside autonomous runs |
| Git | `scripts/check_repo.py` (pre-commit hook) catches common token and key formats, e-mails, phone numbers, home paths and your private word list. It is pattern-based, so also enable GitHub secret scanning and push protection |
| Approvals | Submitting applications, e-mailing employers, sharing documents, config/code changes and deletions need the user. Enforced by agent rules plus the runtime allowlist (no e-mail send tool, no browser in scheduled runs); in interactive sessions you also approve Claude Code's own permission prompts |

## Known limits

- **The dashboard has no authentication.** It is meant for one user on one machine. Do not expose it through a tunnel, reverse proxy, port forward or `0.0.0.0` binding; a hosted version needs real auth, sessions and CSRF tokens first.
- Tool permissions are enforced by Claude Code, **not an OS sandbox**. Run it under your normal user account only.
- Prompt injection can be reduced but not ruled out for any LLM agent. Review what agents prepare before you approve it.
- Data at rest is protected by file permissions only, not encrypted by ACIP. Use full-disk encryption (FileVault / LUKS).
- The secret scanner is regex-based and can miss unusual formats.
- Telegram delivery is at-least-once: a crash between Telegram accepting a message and the database commit can cause one duplicate.
- Browser form-filling uses your logged-in browser session; use a dedicated browser profile if you want separation.

## Reporting a vulnerability

Please open a private security advisory on GitHub (Security → Report a vulnerability). Do not include personal data in reports.
