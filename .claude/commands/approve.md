---
description: Record my decision on a vacancy (approve / reject / maybe)
---
Args: $ARGUMENTS  (e.g. "12 approve" or "12 reject too junior")
Update the latest evaluation `user_decision` + `decided_at`, close the matching `approve_apply` task, log an event.
Approved → run /tailor for it. Rejected → status `skipped`, and store the reason in `feedback` (source `self`).
