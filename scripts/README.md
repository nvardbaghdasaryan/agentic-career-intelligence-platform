# Scripts

All stdlib Python 3.9+. No installs.

| Script | Purpose | Used by |
|---|---|---|
| `db.py` | Only entry point to `data/jobs.db` (query, exec, add-vacancy, add-source, add-task, event, status, actions, stats) | All agents |
| `schema.sql` | Database schema (10 tables + `v_pipeline` view) | `db.py init` |
| `fetch_jobs.py` | Pulls Greenhouse / Lever / Ashby / RSS / Remotive / RemoteOK / Telegram-web sources, filtered by target roles | job-scout |
| `gmail_fetch.py` | Read-only Gmail (OAuth `gmail.readonly`) | inbox-monitor |
| `notify.py` | Telegram bot alerts | inbox-monitor, tracking-reporting |
| `seed_demo.py` | Fictional demo data in `data/demo.db` | Dashboard preview only |
| `setup.py` | First-run wizard: profile, database, CV import, links, venv, service | New users |
| `userprofile.py` | Reads `user:` (name, timezone, home country) from the profile | Server, scripts |
| `paths.py` | Where code and private data live (`ACIP_DATA_DIR`) | Everything |
| `md_to_docx.py` | Markdown CV/cover letter → .docx (textutil → pandoc → built-in) | cv-tailor |
| `validate_docs.py` | Checks tailored documents before they count as done | cv-tailor, autopilot |
| `check_open.py` | Is a listing still open? | job-scout |
| `check_repo.py` | Secret + personal-data gate (pre-commit hook, `--history` before publishing) | You |
| `service.sh` | Background service: launchd (macOS) / systemd --user (Linux) | You |

## db.py cheatsheet
```bash
python3 scripts/db.py query "SELECT id, company, title, status FROM v_pipeline ORDER BY fit_score DESC"
python3 scripts/db.py exec "UPDATE applications SET next_action=? WHERE vacancy_id=?" '["Send follow-up", 12]'
echo '{"company":"X","title":"TPM","url":"https://…"}' | python3 scripts/db.py add-vacancy
python3 scripts/db.py add-task together question "Have you led RAG delivery?" --vacancy 12 --priority 1
python3 scripts/db.py event fit-analyzer evaluated "Scored 82, Apply" --vacancy 12
python3 scripts/db.py status 12 evaluated
```
JSON columns (`top_reasons`, `strengths`, `gaps`, `risks`, `matrix`, `open_questions`, `screening_answers`, `evidence_trail`, `payload`, `metrics`, `recommendations`) store JSON strings.
