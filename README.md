# ACIP · Agentic Career Intelligence Platform

A personal, multi-agent job-search system that runs on your own computer with [Claude Code](https://claude.com/claude-code).
It finds roles, scores them against your **real** experience, tailors your CV without inventing anything, and tracks every
application. **You stay in control:** it is built to stop for your approval before it applies, sends or submits anything.

> Status: v0.x, early access. macOS and Linux. Feedback welcome in Issues.

## Screenshots

<p align="center"><img src="docs/screenshots/overview.png" alt="Overview: KPIs, autopilot, activity and conversion funnel" width="100%"></p>

| Fit matrix | Approvals |
|---|---|
| <img src="docs/screenshots/fit-matrix.png" alt="Requirement-by-requirement fit matrix with evidence IDs"> | <img src="docs/screenshots/approvals.png" alt="Approval queue: agent asks before deciding"> |
| **Agent team** | **Two piles: agent vs. you** |
| <img src="docs/screenshots/agents.png" alt="Team orchestration: 8 agents and 2 approval gates"> | <img src="docs/screenshots/two-piles.png" alt="Tasks the agent does vs. tasks that need you"> |

<sub>Fictional demo data (`python3 scripts/seed_demo.py && python3 dashboard/server.py --demo --port 8766`).</sub>

## What it does

| Stage | Agent | Output |
|---|---|---|
| Find sources | `source-scout` | Registry of job boards, career pages, Telegram channels, scored for reliability |
| Find roles | `job-scout` | New open roles, filtered by your targets and locations, de-duplicated |
| Evaluate fit | `fit-analyzer` | Requirement-by-requirement matrix, 0–100 score, Apply / Investigate / Skip |
| Tailor | `cv-tailor` | CV + cover letter from your evidence only, 4 critical tests, before/after score |
| Apply | `application-agent` | Fills the form in your browser and **stops before submit** |
| Inbox | `inbox-monitor` | Reads replies (read-only), links them to roles, flags interviews |
| Interviews | `interview-prep` | Prep pack, STAR stories from your real experience, mock interviews |
| Report | `tracking-reporting` | Daily/weekly reports, funnel, follow-ups, strategy changes |

A local dashboard (http://127.0.0.1:8765) shows the pipeline, your approval queue and the agents at work.
An optional **autopilot** searches on a schedule, tailors strong matches and alerts you on Telegram.

```
 You ──► Dashboard ──► action queue ──► Claude Code (headless, least privilege)
                                             │
              ┌──────────── Orchestrator (AGENT.md) ────────────┐
              ▼          ▼          ▼          ▼          ▼          ▼
        source-scout job-scout fit-analyzer cv-tailor application inbox / prep / reports
              └──────────── jobs.db (SQLite, your machine) ──────┘
```

## Safety model

| Principle | How |
|---|---|
| **Human in the loop** | Applying, screening answers, submitting, emailing employers: always your click or your words |
| **Truth only** | Facts come only from your master CV and experience bank; unknown requirement → it asks you, never assumes |
| **Least privilege** | Autonomous runs get an explicit tool allowlist: write only to outputs, run only 7 named scripts, no shell, no access to `.env` |
| **Prompt-injection mitigation** | Job posts, pages and emails are treated as data, not instructions, and attempts are logged. This reduces the risk; no LLM defense is complete, which is why the allowlist and approval gates exist |
| **Local and private** | Personal data stays in a private folder outside the repo (mode 700). The dashboard listens on localhost only and rejects cross-site requests. A pre-commit hook catches common secret formats and your private word list (best effort) |
| **Reliability** | Atomic scheduler slots, execution lock, retry once, notification outbox (no duplicate alerts) |

See [SECURITY.md](SECURITY.md) for the details and known limits.

## Requirements

- macOS or Linux, Python 3.9+ (standard library only, no packages)
- [Claude Code](https://claude.com/claude-code) with a Claude subscription (the agents run on it)
- Optional: Telegram bot (alerts), Claude in Chrome (form filling), Gmail connector (inbox), `pandoc` (nicer Word export on Linux)

## Quick start (5 minutes)

```bash
git clone https://github.com/<you>/agentic-career-intelligence-platform.git
cd agentic-career-intelligence-platform
python3 scripts/setup.py
```

The wizard asks for your name, timezone, home country, target roles and CV, then creates your private data folder,
the database and the background service. Then:

| Step | Where | Do |
|---|---|---|
| 1 | Terminal, in the repo | `claude` → `/onboard` (turns your CV into evidence and asks about experience it doesn't show) |
| 2 | Claude Code | `/sources` → `/scout` |
| 3 | Dashboard | Review scores, approve roles, answer agent questions |
| 4 | Claude Code or dashboard | `/tailor <id>` → review → **you** submit |

Just looking? `python3 scripts/seed_demo.py && python3 dashboard/server.py --demo --port 8766` (fictional data).

## Commands

| Command | Does |
|---|---|
| `/onboard` | Convert your CV into the evidence format; capture hidden experience |
| `/sources [focus]` | Discover and score job sources |
| `/scout [focus]` | Pull new roles, dedupe, evaluate |
| `/evaluate <id or URL>` | Fit matrix, score, verdict, questions for you |
| `/approve <id> approve\|reject\|maybe` | Record your decision |
| `/tailor <id>` | Evidence-based CV + cover letter + critical tests |
| `/apply <id>` | Fill the form, stop before submit |
| `/inbox` | Classify employer replies |
| `/prep <id> [mock]` | Interview prep pack or mock interview |
| `/report [weekly]` | Reports and strategy recommendations |
| `/status` · `/actions` · `/autopilot` | Snapshot · run dashboard clicks · scheduled run |

## Where things live

| What | Where | In git |
|---|---|---|
| Code: agents, commands, dashboard, scripts | this repo | yes |
| Your data: DB, CV, evidence, profile, outputs, `.env`, logs | `$ACIP_DATA_DIR` (macOS `~/Library/Application Support/ACIP`, Linux `~/.local/share/acip`) | **never** |

`data/`, `output/`, `.env` and `config/profile.yaml` in the repo are local links to that folder (git-ignored).

## Operations

```bash
scripts/service.sh status | start | stop | restart | logs | install | uninstall   # launchd (macOS) / systemd --user (Linux)
python3 tests/test_reliability.py                                                # scheduler, locks, recovery, outbox, validation
python3 scripts/check_repo.py --all                                              # secret + personal-data scan
```

| Integration | Setup |
|---|---|
| Telegram alerts | @BotFather → `/newbot` → copy the token → `python3 scripts/notify.py --set-token` → message your bot → `python3 scripts/notify.py --setup` |
| Gmail (read-only) | Claude Gmail connector, or OAuth steps in `scripts/gmail_fetch.py` |
| Job sites | Log in to LinkedIn and portals in your browser yourself; agents never log in |

## Roadmap

- [x] Multi-agent pipeline, dashboard, autopilot, least-privilege runtime
- [x] macOS + Linux, setup wizard, de-personalized profile
- [ ] Windows support
- [ ] Hosted web app for non-technical users (accounts, cloud storage, Claude API)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Please respect job sites' terms of use; this project is for personal job searching.

## License

[MIT](LICENSE)
