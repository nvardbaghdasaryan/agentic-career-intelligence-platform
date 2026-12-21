---
description: Process button clicks queued from the dashboard
---
1. `python3 scripts/db.py next-actions`
2. For each action, set status `running`, then route:
   | type | route |
   |---|---|
   | run_sources | source-scout |
   | run_scout | /scout flow |
   | autopilot | /autopilot flow (find → score → auto-tailor → Telegram; never applies) |
   | check_inbox | inbox-monitor |
   | evaluate | fit-analyzer (vacancy_id) |
   | tailor | cv-tailor (vacancy_id) |
   | prepare_application | application-agent section A (vacancy_id), stops before submit |
   | fill_answers | application-agent section B (vacancy_id): fill answers the user approved in the dashboard, never submit |
   | prep_interview | interview-prep (vacancy_id) |
   | report | tracking-reporting (payload.period) |
   | custom | payload.prompt, within AGENT.md rules (answers to agent questions: update data/experience_bank.md with their exact words, then fit-analyzer) |
3. `python3 scripts/db.py finish-action <id> done|failed "<one-line result>"`
4. Run tracking-reporting housekeeping. Summarize what ran.
Independent actions may run in parallel sub-agents.
