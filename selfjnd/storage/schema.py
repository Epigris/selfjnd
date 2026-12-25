"""SQLite tables."""

SCHEMA_VERSION = 1

SCHEMA = """
CREATE TABLE elements (            -- screens, colors, users and sessions
    id INTEGER PRIMARY KEY,
    kind TEXT NOT NULL,
    parent_id INTEGER REFERENCES elements(id) ON DELETE CASCADE,
    name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX elements_by_parent ON elements(parent_id);

CREATE TABLE parameters (          -- level B and C parameters
    element_id INTEGER NOT NULL REFERENCES elements(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    prior TEXT NOT NULL,           -- JSON, see model/priors.py
    PRIMARY KEY (element_id, name)
);

CREATE TABLE sessions (
    element_id INTEGER PRIMARY KEY REFERENCES elements(id) ON DELETE CASCADE,
    settings TEXT NOT NULL,        -- JSON, see model/settings.py
    is_propagated INTEGER NOT NULL
);

CREATE TABLE trials (
    session_id INTEGER NOT NULL REFERENCES elements(id) ON DELETE CASCADE,
    n INTEGER NOT NULL,
    status TEXT NOT NULL,          -- 'abandoned' until the answer is given
    quadrant TEXT NOT NULL,
    answer TEXT,
    is_correct INTEGER,
    red INTEGER NOT NULL,          -- probe code sent to the screen, without noise
    green INTEGER NOT NULL,
    blue INTEGER NOT NULL,
    demanded_x REAL NOT NULL,      -- x'^dem in the nominal MB_ind diagram
    demanded_y REAL NOT NULL,
    shown_at REAL NOT NULL,        -- t_on, Unix time in seconds
    answered_at REAL,              -- t_rep
    psi_log TEXT NOT NULL,         -- JSON, "Journal de la procédure Psi"
    online_ess REAL,
    online_acceptance REAL,        -- NULL when no rejuvenation occurred
    PRIMARY KEY (session_id, n)
);

CREATE TABLE posteriors (          -- result of the last offline propagation
    session_id INTEGER PRIMARY KEY REFERENCES elements(id) ON DELETE CASCADE,
    computed_at TEXT NOT NULL,
    n_trials INTEGER NOT NULL,
    summary TEXT NOT NULL,         -- JSON
    sample TEXT NOT NULL,          -- JSON
    diagnostics BLOB NOT NULL      -- compressed numpy arrays
);

CREATE TABLE preferences (
    name TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""

# Tables copied when an element is duplicated, with the column of its id.
OWNED_TABLES = {
    "parameters": "element_id",
    "sessions": "element_id",
    "trials": "session_id",
    "posteriors": "session_id",
}
