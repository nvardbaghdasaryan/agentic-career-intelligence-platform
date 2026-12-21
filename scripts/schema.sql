PRAGMA foreign_keys = ON;
PRAGMA journal_mode = WAL;

-- Source registry: portals, companies, career pages, Telegram channels
CREATE TABLE IF NOT EXISTS sources (
  id              INTEGER PRIMARY KEY,
  name            TEXT NOT NULL,
  type            TEXT NOT NULL CHECK (type IN ('portal','company','career_page','telegram','aggregator','linkedin')),
  url             TEXT NOT NULL UNIQUE,
  fetch_method    TEXT,              -- greenhouse | lever | ashby | rss | telegram_web | browser | api
  fetch_key       TEXT,              -- board token / channel handle / feed URL
  region_focus    TEXT,
  reliability     INTEGER CHECK (reliability BETWEEN 0 AND 100),
  relevance       INTEGER CHECK (relevance BETWEEN 0 AND 100),
  active          INTEGER NOT NULL DEFAULT 1,
  notes           TEXT,
  last_checked_at TEXT,
  jobs_found      INTEGER NOT NULL DEFAULT 0,
  jobs_relevant   INTEGER NOT NULL DEFAULT 0,
  created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

-- One row per opening
CREATE TABLE IF NOT EXISTS vacancies (
  id                    INTEGER PRIMARY KEY,
  company               TEXT NOT NULL,
  title                 TEXT NOT NULL,
  url                   TEXT UNIQUE,
  source_id             INTEGER REFERENCES sources(id),
  source_name           TEXT,
  discovered_at         TEXT NOT NULL DEFAULT (datetime('now')),
  published_at          TEXT,
  location              TEXT,
  work_arrangement      TEXT CHECK (work_arrangement IN ('remote','hybrid','onsite','unknown')),
  location_priority     INTEGER,      -- 1 remote, 2 relocation, 3 home country, 9 other
  employment_type       TEXT,
  compensation          TEXT,
  sponsorship_relocation TEXT,
  description           TEXT,
  status                TEXT NOT NULL DEFAULT 'discovered'
                        CHECK (status IN ('discovered','evaluated','approved','tailored','ready','applied',
                                          'interview','offer','rejected','closed','skipped')),
  dedupe_key            TEXT UNIQUE,  -- lower(company)|lower(title)|location
  updated_at            TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS evaluations (
  id              INTEGER PRIMARY KEY,
  vacancy_id      INTEGER NOT NULL REFERENCES vacancies(id) ON DELETE CASCADE,
  eligibility     TEXT,             -- eligible | conditional | blocked
  eligibility_notes TEXT,
  fit_score       INTEGER CHECK (fit_score BETWEEN 0 AND 100),
  verdict         TEXT CHECK (verdict IN ('apply','investigate','skip')),
  top_reasons     TEXT,             -- JSON array
  strengths       TEXT,             -- JSON array
  gaps            TEXT,             -- JSON array
  risks           TEXT,             -- JSON array
  matrix          TEXT,             -- JSON array of {requirement, status, evidence, note}
  open_questions  TEXT,             -- JSON array of questions for the user
  user_decision   TEXT NOT NULL DEFAULT 'pending' CHECK (user_decision IN ('pending','approved','rejected','maybe')),
  decided_at      TEXT,
  created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS documents (
  id            INTEGER PRIMARY KEY,
  vacancy_id    INTEGER NOT NULL REFERENCES vacancies(id) ON DELETE CASCADE,
  kind          TEXT NOT NULL CHECK (kind IN ('cv','cover_letter','fit_matrix','prep_pack','other')),
  version       INTEGER NOT NULL DEFAULT 1,
  path          TEXT NOT NULL,
  evidence_trail TEXT,              -- JSON: [{claim, evidence_id}]
  change_summary TEXT,
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS applications (
  id                 INTEGER PRIMARY KEY,
  vacancy_id         INTEGER NOT NULL UNIQUE REFERENCES vacancies(id) ON DELETE CASCADE,
  cv_document_id     INTEGER REFERENCES documents(id),
  cover_document_id  INTEGER REFERENCES documents(id),
  channel            TEXT,          -- ats | email | linkedin_easy_apply | referral | other
  apply_url          TEXT,          -- where the (filled) application form lives
  screening_answers  TEXT,          -- JSON, proposed then approved
  screening_approved INTEGER NOT NULL DEFAULT 0,
  applied_at         TEXT,
  confirmation       TEXT,          -- confirmation id / email subject / screenshot path
  status             TEXT NOT NULL DEFAULT 'preparing'
                     CHECK (status IN ('preparing','awaiting_approval','submitted','in_review','interview',
                                       'offer','rejected','withdrawn','ghosted')),
  deadline           TEXT,
  next_action        TEXT,
  next_action_due    TEXT,
  owner              TEXT NOT NULL DEFAULT 'agent' CHECK (owner IN ('agent','together')),
  updated_at         TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS communications (
  id              INTEGER PRIMARY KEY,
  vacancy_id      INTEGER REFERENCES vacancies(id) ON DELETE SET NULL,
  direction       TEXT NOT NULL CHECK (direction IN ('inbound','outbound')),
  channel         TEXT NOT NULL DEFAULT 'email',
  external_id     TEXT UNIQUE,      -- Gmail message id
  from_addr       TEXT,
  subject         TEXT,
  snippet         TEXT,
  classification  TEXT CHECK (classification IN ('interview_invite','rejection','info_request','offer',
                                                 'acknowledgement','assessment','other')),
  importance      TEXT NOT NULL DEFAULT 'normal' CHECK (importance IN ('low','normal','high','urgent')),
  received_at     TEXT,
  alerted         INTEGER NOT NULL DEFAULT 0,
  created_at      TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS interviews (
  id            INTEGER PRIMARY KEY,
  vacancy_id    INTEGER NOT NULL REFERENCES vacancies(id) ON DELETE CASCADE,
  stage         TEXT NOT NULL,      -- screening | hiring_manager | technical | panel | final | other
  scheduled_at  TEXT,
  interviewers  TEXT,
  format        TEXT,
  prep_doc_id   INTEGER REFERENCES documents(id),
  outcome       TEXT CHECK (outcome IN ('pending','passed','failed','cancelled')) DEFAULT 'pending',
  notes         TEXT,
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS feedback (
  id          INTEGER PRIMARY KEY,
  vacancy_id  INTEGER REFERENCES vacancies(id) ON DELETE SET NULL,
  source      TEXT,                 -- employer | self | agent_analysis
  feedback    TEXT,
  lesson      TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Two piles
CREATE TABLE IF NOT EXISTS tasks (
  id          INTEGER PRIMARY KEY,
  pile        TEXT NOT NULL CHECK (pile IN ('agent','together')),
  kind        TEXT NOT NULL,        -- approve_apply | question | screening | submit | follow_up | prep | mock | strategy | scout | tailor | other
  title       TEXT NOT NULL,
  detail      TEXT,
  vacancy_id  INTEGER REFERENCES vacancies(id) ON DELETE CASCADE,
  priority    INTEGER NOT NULL DEFAULT 2 CHECK (priority BETWEEN 1 AND 3),  -- 1 high
  status      TEXT NOT NULL DEFAULT 'open' CHECK (status IN ('open','in_progress','done','dismissed')),
  due_at      TEXT,
  answer      TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  done_at     TEXT
);

-- Dashboard button queue, processed by /actions
CREATE TABLE IF NOT EXISTS actions (
  id          INTEGER PRIMARY KEY,
  type        TEXT NOT NULL,        -- run_scout | run_sources | check_inbox | evaluate | tailor | prepare_application | prep_interview | report | custom
  vacancy_id  INTEGER REFERENCES vacancies(id) ON DELETE CASCADE,
  payload     TEXT,                 -- JSON
  status      TEXT NOT NULL DEFAULT 'queued' CHECK (status IN ('queued','running','done','failed')),
  result      TEXT,
  created_at  TEXT NOT NULL DEFAULT (datetime('now')),
  finished_at TEXT
);

CREATE TABLE IF NOT EXISTS events (
  id          INTEGER PRIMARY KEY,
  agent       TEXT NOT NULL,
  type        TEXT NOT NULL,
  message     TEXT NOT NULL,
  vacancy_id  INTEGER REFERENCES vacancies(id) ON DELETE SET NULL,
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS reports (
  id          INTEGER PRIMARY KEY,
  period      TEXT NOT NULL CHECK (period IN ('daily','weekly')),
  body_md     TEXT NOT NULL,
  metrics     TEXT,                 -- JSON
  recommendations TEXT,             -- JSON array of {title, detail, change}
  created_at  TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_vac_status ON vacancies(status);
CREATE INDEX IF NOT EXISTS idx_eval_vac ON evaluations(vacancy_id);
CREATE INDEX IF NOT EXISTS idx_tasks_open ON tasks(pile, status);
CREATE INDEX IF NOT EXISTS idx_actions_q ON actions(status);
CREATE INDEX IF NOT EXISTS idx_events_time ON events(created_at);

-- Latest evaluation per vacancy
CREATE VIEW IF NOT EXISTS v_pipeline AS
SELECT v.*, e.fit_score, e.verdict, e.user_decision, e.eligibility,
       a.status AS app_status, a.applied_at, a.next_action, a.next_action_due, a.owner
FROM vacancies v
LEFT JOIN evaluations e ON e.id = (SELECT id FROM evaluations WHERE vacancy_id = v.id ORDER BY id DESC LIMIT 1)
LEFT JOIN applications a ON a.vacancy_id = v.id;
