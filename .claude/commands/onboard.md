---
description: First-run onboarding - turn your raw CV into the evidence-based master CV and fill the profile
---
Goal: make `data/master_cv.md` an evidence-ID'd source that every agent can trust.

1. Read `data/master_cv.md`. If it still has the raw CV under `## Raw CV (to convert)`, convert it into the structure of
   `templates/master_cv.template.md`: keep official titles, companies and dates exactly; one bullet per achievement with IDs
   E1, E2, … in reverse-chronological order; E0 = profile summary. Never add, round or improve metrics. Keep the user's wording.
2. Add a `## Boundaries` section listing what the CV does NOT show (people management, budget, certifications, coding, domains).
3. Show the user the result as a short table (role · bullets · metrics found) and ask up to 5 questions about likely-hidden
   experience that matters for their `target_roles` in `config/profile.yaml`. Store each answer in `data/experience_bank.md`
   (format in that file), with their exact words and today's date.
4. Check `config/profile.yaml`: `user`, `target_roles`, `location_priority`, `thresholds`, `autopilot`. Suggest edits; change
   nothing without the user's yes.
5. Finish with next steps: `/sources` → `/scout` → review in the dashboard.
