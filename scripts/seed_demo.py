#!/usr/bin/env python3
"""Builds data/demo.db with fictional sample data so the dashboard can be previewed.
Never touches data/jobs.db.   Run: python3 scripts/seed_demo.py && python3 dashboard/server.py --demo
"""
import json
import os
import random
import sqlite3
from datetime import datetime, timedelta

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths  # noqa: E402
ROOT = paths.CODE_DIR
DB = paths.DEMO_DB
random.seed(7)
now = datetime.utcnow()
ts = lambda d=0, h=0: (now - timedelta(days=d, hours=h)).strftime("%Y-%m-%d %H:%M:%S")
J = json.dumps

for f in (DB, DB + "-wal", DB + "-shm"):
    if os.path.exists(f):
        os.remove(f)
con = sqlite3.connect(DB)
con.executescript(open(os.path.join(ROOT, "scripts", "schema.sql")).read())
import db as jobsdb  # noqa: E402  (same migrations the server runs: runs, notifications, scheduler tables)
jobsdb.migrate(con)

sources = [
    ("LinkedIn Jobs", "linkedin", "https://www.linkedin.com/jobs", "browser", 85, 88),
    ("Remotive", "aggregator", "https://remotive.com", "remotive", 80, 72),
    ("We Work Remotely", "aggregator", "https://weworkremotely.com", "rss", 80, 61),
    ("Northwind AI Careers", "career_page", "https://boards.greenhouse.io/northwindai", "greenhouse", 95, 90),
    ("Helios Cloud Careers", "career_page", "https://jobs.lever.co/helioscloud", "lever", 92, 84),
    ("Relocate Tech Jobs", "telegram", "https://t.me/s/relocatetechjobs", "telegram_web", 64, 70),
    ("Lisbon Tech Jobs", "telegram", "https://t.me/s/lisbontechjobs", "telegram_web", 70, 66),
    ("Local Jobs Portal", "portal", "https://jobs.example", "browser", 78, 58),
    ("EU Remote Board", "portal", "https://euremote.example", "browser", 40, 22),
]
for n, t, u, m, rel, rv in sources:
    con.execute("INSERT INTO sources(name,type,url,fetch_method,reliability,relevance,active,last_checked_at,jobs_found,jobs_relevant) "
                "VALUES (?,?,?,?,?,?,?,?,?,?)", (n, t, u, m, rel, rv, 0 if rv < 30 else 1, ts(0, random.randint(1, 20)),
                                                 random.randint(20, 160), random.randint(3, 30)))

V = [  # company, title, arrangement, prio, location, status, score, verdict, decision, source_id, days_ago
    ("Northwind AI", "Senior Technical Program Manager, LLM Platform", "remote", 1, "Remote, EMEA", "interview", 91, "apply", "approved", 4, 19),
    ("Helios Cloud", "AI Delivery Manager", "remote", 1, "Remote, Europe", "applied", 88, "apply", "approved", 5, 14),
    ("Lumen Pay", "Engineering Program Manager, Payments", "onsite", 2, "Amsterdam (relocation)", "applied", 84, "apply", "approved", 1, 12),
    ("Quanta Labs", "GenAI Delivery Manager", "remote", 1, "Remote, Global", "ready", 86, "apply", "approved", 2, 6),
    ("Vertex Systems", "Technical Project Manager", "hybrid", 3, "Lisbon, Portugal", "tailored", 79, "apply", "approved", 7, 5),
    ("Orbital Data", "Program Manager, Data Platform", "remote", 1, "Remote, EMEA", "evaluated", 82, "apply", "pending", 1, 2),
    ("Kestrel Health", "Software Delivery Manager", "onsite", 2, "Berlin (visa support)", "evaluated", 77, "apply", "pending", 3, 1),
    ("Polaris Robotics", "Technical Program Manager, AI", "remote", 1, "Remote, Europe", "evaluated", 73, "investigate", "pending", 6, 1),
    ("Atlas Commerce", "Project Manager, Platform Migration", "hybrid", 3, "Lisbon, Portugal", "evaluated", 68, "investigate", "pending", 8, 0),
    ("Cirrus Mobility", "Senior Program Manager", "remote", 1, "Remote, US time zones", "evaluated", 64, "investigate", "pending", 2, 0),
    ("Nimbus Security", "Delivery Manager", "onsite", 9, "Toronto", "skipped", 48, "skip", "pending", 3, 3),
    ("Ember Games", "Producer / Project Manager", "remote", 1, "Remote", "skipped", 41, "skip", "rejected", 1, 9),
    ("Solace Finance", "Technical Program Manager", "remote", 1, "Remote, EMEA", "rejected", 81, "apply", "approved", 1, 24),
    ("Granite AI", "AI Program Manager", "remote", 1, "Remote, Europe", "discovered", None, None, None, 4, 0),
    ("Fjord Logistics", "Technical Project Manager", "onsite", 2, "Oslo (relocation)", "discovered", None, None, None, 6, 0),
    ("Meridian Bank", "IT Program Manager", "hybrid", 3, "Lisbon, Portugal", "discovered", None, None, None, 7, 0),
]
matrix = [
    {"requirement": "6+ yrs program/project management in software", "must_have": True, "status": "met", "evidence": "E0", "note": "8+ years across three software companies"},
    {"requirement": "Cross-team delivery at scale", "must_have": True, "status": "met", "evidence": "E1", "note": "50+ feature teams at a large tech company"},
    {"requirement": "AI / ML product delivery", "must_have": True, "status": "transferable", "evidence": "E3", "note": "LLM-based quality assessments; ranking-model requirements"},
    {"requirement": "Agile / SDLC governance", "must_have": True, "status": "met", "evidence": "E19", "note": "Jira workflows, governance frameworks"},
    {"requirement": "Stakeholder & risk management", "must_have": True, "status": "met", "evidence": "E18", "note": ""},
    {"requirement": "Experience with RAG / agent platforms", "must_have": False, "status": "ask", "evidence": None, "note": "CV silent beyond Copilot agents (E5)"},
    {"requirement": "Budget ownership", "must_have": False, "status": "gap", "evidence": None, "note": "Confirmed no P&L ownership"},
    {"requirement": "PMP or SAFe certification", "must_have": False, "status": "ask", "evidence": None, "note": "Certifications unknown"},
]
gap_pool = ["Budget / P&L ownership", "PMP certification", "Direct people management", "Healthcare domain", "Hands-on ML engineering", "German language"]
for i, (co, ti, arr, pr, loc, st, sc, vd, dec, sid, d) in enumerate(V, 1):
    con.execute("INSERT INTO vacancies(company,title,url,source_id,source_name,discovered_at,published_at,location,work_arrangement,"
                "location_priority,employment_type,compensation,sponsorship_relocation,description,status,dedupe_key) "
                "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (co, ti, f"https://example.com/jobs/{i}", sid, sources[sid - 1][0], ts(d, 3), ts(d + 1), loc, arr, pr, "Full-time",
                 random.choice([None, "€85–105k", "$130–160k", "€70–90k"]),
                 "Relocation package + visa" if pr == 2 else None,
                 f"{co} is hiring a {ti} to lead cross-functional delivery across engineering, product and data teams...",
                 st, f"demo{i}"))
    if sc is not None:
        con.execute("INSERT INTO evaluations(vacancy_id,eligibility,fit_score,verdict,top_reasons,strengths,gaps,risks,matrix,open_questions,user_decision,created_at) "
                    "VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (i, "eligible" if pr != 9 else "blocked", sc, vd,
                     J(["Scale: 50+ teams at a large tech company maps to multi-team program", "AI delivery via LLM quality loops (E3, E5)",
                        "Remote-friendly, EMEA hours" if pr == 1 else "Relocation support offered"]),
                     J(["Cross-team program leadership", "Data-driven reporting", "Microservices migration delivery"]),
                     J(random.sample(gap_pool, 2)), J(["Title seniority may need confirmation"]),
                     J(matrix), J(["Have you delivered RAG or agent-based products?", "Do you hold any PM certifications?"]) if st == "evaluated" else J([]),
                     dec, ts(d, 1)))
    if st in ("applied", "interview", "rejected", "ready", "tailored"):
        for k, name in (("cv", "cv-v1.md"), ("cover_letter", "cover-letter-v1.md")):
            con.execute("INSERT INTO documents(vacancy_id,kind,path,change_summary) VALUES (?,?,?,?)",
                        (i, k, f"output/{co.lower().replace(' ', '-')}/{name}", "Reordered AI delivery evidence to top; summary aligned to role"))
    if st in ("applied", "interview", "rejected", "ready"):
        applied = st != "ready"
        con.execute("INSERT INTO applications(vacancy_id,channel,applied_at,confirmation,status,next_action,next_action_due,owner,screening_answers) "
                    "VALUES (?,?,?,?,?,?,?,?,?)",
                    (i, "ats", ts(d - 2) if applied else None, "ATS confirmation email" if applied else None,
                     {"applied": "in_review", "interview": "interview", "rejected": "rejected", "ready": "awaiting_approval"}[st],
                     {"applied": "Follow up if no reply", "interview": "Prepare for hiring-manager round", "rejected": None, "ready": "Review & submit"}[st],
                     ts(-3) if st == "applied" else None, "together" if st == "ready" else "agent",
                     J([{"q": "Expected salary?", "a": "ASK"}, {"q": "Notice period?", "a": "Available immediately (contract ended Jul 2026)"},
                        {"q": "Require visa sponsorship?", "a": "ASK"}, {"q": "Willing to work EMEA hours?", "a": "Yes"}]) if st == "ready" else None))

# communications, interviews, feedback
con.execute("INSERT INTO communications(vacancy_id,direction,external_id,from_addr,subject,snippet,classification,importance,received_at,alerted) VALUES "
            "(1,'inbound','m1','talent@northwind.example','Interview: Senior TPM, LLM Platform','We would love to schedule a call with the hiring manager...','interview_invite','urgent',?,1)", (ts(1, 2),))
con.execute("INSERT INTO communications(vacancy_id,direction,external_id,from_addr,subject,snippet,classification,importance,received_at) VALUES "
            "(2,'inbound','m2','jobs@helios.example','Thanks for applying','We have received your application for AI Delivery Manager.','acknowledgement','low',?)", (ts(11),))
con.execute("INSERT INTO communications(vacancy_id,direction,external_id,from_addr,subject,snippet,classification,importance,received_at) VALUES "
            "(3,'inbound','m3','hr@lumenpay.example','Short assessment','Please complete a 45-minute case study by Friday.','assessment','high',?)", (ts(0, 5),))
con.execute("INSERT INTO communications(vacancy_id,direction,external_id,from_addr,subject,snippet,classification,importance,received_at) VALUES "
            "(13,'inbound','m4','careers@solace.example','Update on your application','We decided to move forward with candidates with PMP certification.','rejection','normal',?)", (ts(15),))
con.execute("INSERT INTO interviews(vacancy_id,stage,scheduled_at,interviewers,format,outcome) VALUES (1,'screening',?,'Recruiter','Video','passed')", (ts(8),))
con.execute("INSERT INTO interviews(vacancy_id,stage,scheduled_at,interviewers,format,outcome) VALUES (1,'hiring_manager',?,'Director of Platform','Video, 45 min','pending')", (ts(-2),))
con.execute("INSERT INTO feedback(vacancy_id,source,feedback,lesson) VALUES (13,'employer','Moved forward with PMP-certified candidates','Certification appears as a filter for fintech TPM roles')")
con.execute("INSERT INTO feedback(vacancy_id,source,feedback,lesson) VALUES (12,'self','Game producer role is off-target','Exclude producer titles')")

tasks = [
    ("together", "approve_apply", "Approve: Program Manager, Data Platform @ Orbital Data (82)", 6, 1, None),
    ("together", "approve_apply", "Approve: Software Delivery Manager @ Kestrel Health (77)", 7, 2, None),
    ("together", "question", "Have you delivered RAG or agent-based products?", 8, 1, None),
    ("together", "submit", "Review & submit: GenAI Delivery Manager @ Quanta Labs", 4, 1, ts(-1)),
    ("together", "screening", "Confirm salary expectation for Quanta Labs", 4, 1, ts(-1)),
    ("together", "mock", "Mock interview: Northwind AI hiring-manager round", 1, 1, ts(-1)),
    ("together", "follow_up", "Follow up: Helios Cloud (no reply in 9 days)", 2, 2, ts(-1)),
    ("together", "strategy", "Consider adding 'Delivery Lead' to target roles", None, 3, None),
    ("agent", "prep", "Build prep pack: Northwind AI hiring manager", 1, 1, None),
    ("agent", "tailor", "Tailor CV: Technical Project Manager @ Vertex Systems", 5, 2, None),
    ("agent", "scout", "Evaluate 3 newly discovered roles", None, 2, None),
    ("agent", "other", "Re-score Telegram sources", None, 3, None),
]
for pile, kind, title, vid, prio, due in tasks:
    con.execute("INSERT INTO tasks(pile,kind,title,vacancy_id,priority,due_at,status) VALUES (?,?,?,?,?,?,?)",
                (pile, kind, title, vid, prio, due, "in_progress" if pile == "agent" and prio == 1 else "open"))

evs = [("inbox-monitor", "Interview invite detected → Telegram alert sent", 1, 1, 2), ("job-scout", "Scout run: 7 new, 12 duplicates, 31 off-target", None, 0, 3),
       ("fit-analyzer", "Evaluated 5 roles: 2 apply, 3 investigate", None, 0, 2), ("cv-tailor", "CV v1 + cover letter ready", 5, 0, 6),
       ("application-agent", "Form filled, stopped before submit", 4, 0, 8), ("tracking-reporting", "Daily report generated", None, 0, 9),
       ("source-scout", "Registry refresh: +3 sources, 1 deactivated", None, 1, 5), ("inbox-monitor", "Assessment request from Lumen Pay", 3, 0, 5),
       ("you", "Decision: approved", 4, 2, 1)]
for a, m, v, d, h in evs:
    con.execute("INSERT INTO events(agent,type,message,vacancy_id,created_at) VALUES (?,?,?,?,?)", (a, "demo", m, v, ts(d, h)))
for d in range(13, -1, -1):
    for _ in range(random.randint(0, 4)):
        con.execute("INSERT INTO vacancies(company,title,status,discovered_at,dedupe_key,source_name,location_priority,work_arrangement) VALUES (?,?,?,?,?,?,?,?)",
                    ("Archived Co", "Project Manager", "closed", ts(d, random.randint(0, 20)), f"arch{d}{random.random()}",
                     random.choice(["Remotive", "LinkedIn Jobs", "Relocate Tech Jobs"]), random.choice([1, 1, 2, 3, 9]), "remote"))

con.execute("INSERT INTO reports(period,body_md,metrics,recommendations) VALUES ('weekly','Weekly report',?,?)",
            (J({"response_rate": 50}), J([
                {"title": "Lean into AI delivery roles", "detail": "AI/GenAI titles score 9 pts higher on average and produced the only interview.", "change": "Move AI Delivery Manager to top of target_roles"},
                {"title": "Confirm certifications", "detail": "1 of 2 rejections cited PMP. Clarify whether you hold any certification.", "change": "Answer the open certification question"},
                {"title": "Pause low-yield board", "detail": "EU Remote Board: 22% relevance, 0 applications in 3 weeks.", "change": "Set source inactive"},
            ])))
con.commit()
print(f"Demo DB ready: {DB}")
