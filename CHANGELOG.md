# Changelog

## 0.2.0 (unreleased)
- Renamed to ACIP (Agentic Career Intelligence Platform)
- Profile-driven user: name, timezone, home country (`user:` in profile.yaml); no hard-coded person or country
- Evidence banks: any `data/evidence/*.md`
- macOS + Linux: built-in .docx writer/reader, Linux clipboard, systemd --user service
- `scripts/setup.py` first-run wizard, `/onboard` command, CV and experience-bank templates
- `scripts/check_repo.py` secret + personal-data gate with pre-commit hook
- Fix: fresh databases now get the `runs.status / slot_key / attempt` columns
- `ACIP_DATA_DIR` (legacy `JFA_DATA_DIR` still read)

## 0.1.0
- Multi-agent pipeline, dashboard, autopilot scheduler, least-privilege runtime, reliability tests
