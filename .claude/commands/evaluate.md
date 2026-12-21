---
description: Evaluate a vacancy (id or URL) against the CV and experience bank
---
Target: $ARGUMENTS
If it's a URL not in the DB, store it first with `db.py add-vacancy`. Delegate to `fit-analyzer`.
Show the requirement matrix, score, verdict, and any "Ask" questions. Ask me the questions in chat; save my answers to `data/experience_bank.md` and re-score.
