"""Access to the local data. All SQL statements are in this file."""

import io
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np

from selfjnd.inference.posterior import Posterior
from selfjnd.inference.propagation import Answers
from selfjnd.model.parameters import (
    COLOR, KINDS, SCREEN, SESSION, USER, default_priors,
)
from selfjnd.model.priors import prior_from_dict, prior_to_dict
from selfjnd.model.settings import SessionSettings
from selfjnd.storage.names import duplicate_name, next_default_name
from selfjnd.storage.schema import OWNED_TABLES, SCHEMA, SCHEMA_VERSION

FILE_NAME = "selfjnd.sqlite3"
DEFAULT_PREFIXES = {SCREEN: "screen", COLOR: "color", USER: "user", SESSION: "session"}

# Every element below a given one, itself included.
SUBTREE = """
WITH RECURSIVE subtree(id) AS (
    SELECT ? UNION ALL
    SELECT elements.id FROM elements JOIN subtree ON elements.parent_id = subtree.id
)
"""

@dataclass(frozen=True)
class Element:
    id: int
    kind: str
    parent_id: int | None
    name: str
    created_at: str
    updated_at: str

@dataclass(frozen=True)
class Trial:
    n: int
    is_answered: bool
    is_correct: bool
    rgb: tuple

def _now():
    return datetime.now().astimezone().isoformat(timespec="seconds")

def _pack_arrays(arrays):
    buffer = io.BytesIO()
    np.savez_compressed(buffer, **arrays)
    return buffer.getvalue()

def _unpack_arrays(blob):
    with np.load(io.BytesIO(blob)) as archive:
        return {name: archive[name] for name in archive.files}

class Database:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self._db = sqlite3.connect(self.folder / FILE_NAME)
        self._db.row_factory = sqlite3.Row
        self._db.execute("PRAGMA foreign_keys = ON")
        self._create_tables()

    def _create_tables(self):
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        if version == 0:
            self._db.executescript(
                f"BEGIN; {SCHEMA} PRAGMA user_version = {SCHEMA_VERSION}; COMMIT;"
            )
        elif version != SCHEMA_VERSION:
            raise RuntimeError(f"Unsupported data version {version} in {self.folder}")

    def close(self):
        self._db.close()

    # Reading the tree

    def element(self, element_id):
        row = self._db.execute(
            "SELECT * FROM elements WHERE id = ?", (element_id,)
        ).fetchone()
        return Element(**row) if row else None

    def children(self, parent_id):
        """Elements directly below parent_id (None for the screens)."""
        rows = self._db.execute(
            "SELECT * FROM elements WHERE parent_id IS ? ORDER BY id", (parent_id,)
        )
        return [Element(**row) for row in rows]

    def ancestors(self, element_id):
        """The element and everything it depends on, from the screen down."""
        chain = []
        while element_id is not None:
            chain.insert(0, self.element(element_id))
            element_id = chain[0].parent_id
        return chain

    def count_descendants(self, element_id):
        """Number of elements of each kind strictly below an element."""
        rows = self._db.execute(
            SUBTREE + "SELECT kind, COUNT(*) FROM elements JOIN subtree USING (id) "
            "WHERE id != ? GROUP BY kind", (element_id, element_id),
        )
        found = dict(tuple(row) for row in rows)
        return {kind: found.get(kind, 0) for kind in KINDS}

    def used_names(self):
        return {row[0].lower() for row in self._db.execute("SELECT name FROM elements")}

    # Creating, changing and deleting elements

    def create(self, kind, parent_id):
        """New element with default parameters. Sessions need a posterior next."""
        name = next_default_name(DEFAULT_PREFIXES[kind], self.used_names())
        with self._db:
            element_id = self._insert_element(kind, parent_id, name)
            self._insert_priors(element_id, default_priors(kind))
            if kind == SESSION:
                self._db.execute(
                    "INSERT INTO sessions VALUES (?, ?, 0)",
                    (element_id, json.dumps(SessionSettings().to_dict())),
                )
        return element_id

    def _insert_element(self, kind, parent_id, name):
        now = _now()
        return self._db.execute(
            "INSERT INTO elements (kind, parent_id, name, created_at, updated_at) "
            "VALUES (?, ?, ?, ?, ?)", (kind, parent_id, name, now, now),
        ).lastrowid

    def _insert_priors(self, element_id, priors):
        self._db.executemany(
            "INSERT OR REPLACE INTO parameters VALUES (?, ?, ?)",
            [(element_id, name, json.dumps(prior_to_dict(prior)))
             for name, prior in priors.items()],
        )

    def change(self, element_id, name, changed_priors, invalidates_sessions):
        """Apply the modifications of the edit window in one transaction."""
        with self._db:
            self._db.execute(
                "UPDATE elements SET name = ?, updated_at = ? WHERE id = ?",
                (name, _now(), element_id),
            )
            self._insert_priors(element_id, changed_priors)
            if invalidates_sessions:
                self._db.execute(
                    SUBTREE + "UPDATE sessions SET is_propagated = 0 "
                    "WHERE element_id IN (SELECT id FROM subtree)", (element_id,),
                )

    def delete(self, element_id):
        """Delete an element and everything below it."""
        with self._db:
            self._db.execute("DELETE FROM elements WHERE id = ?", (element_id,))

    def duplicate(self, element_id):
        """Copy an element and everything below it, next to the original."""
        with self._db:
            return self._duplicate_under(element_id, self.element(element_id).parent_id)

    def _duplicate_under(self, element_id, parent_id):
        source = self.element(element_id)
        name = duplicate_name(source.name, self.used_names())
        copy_id = self._insert_element(source.kind, parent_id, name)
        for table, id_column in OWNED_TABLES.items():
            self._copy_rows(table, id_column, element_id, copy_id)
        for child in self.children(element_id):
            self._duplicate_under(child.id, copy_id)
        return copy_id

    def _copy_rows(self, table, id_column, source_id, copy_id):
        rows = self._db.execute(
            f"SELECT * FROM {table} WHERE {id_column} = ?", (source_id,)
        ).fetchall()
        for row in rows:
            values = {**dict(row), id_column: copy_id}
            marks = ", ".join("?" * len(values))
            self._db.execute(
                f"INSERT INTO {table} ({', '.join(values)}) VALUES ({marks})",
                tuple(values.values()),
            )

    # Parameters

    def priors(self, element_id):
        """Priors of the parameters owned by one element."""
        rows = self._db.execute(
            "SELECT name, prior FROM parameters WHERE element_id = ?", (element_id,)
        )
        return {row["name"]: prior_from_dict(json.loads(row["prior"])) for row in rows}

    def chain_priors(self, element_id):
        """Priors of an element and of everything it depends on."""
        priors = {}
        for element in self.ancestors(element_id):
            priors.update(self.priors(element.id))
        return priors

    # Sessions

    def session_settings(self, session_id):
        row = self._db.execute(
            "SELECT settings FROM sessions WHERE element_id = ?", (session_id,)
        ).fetchone()
        return SessionSettings.from_dict(json.loads(row["settings"]))

    def is_propagated(self, session_id):
        row = self._db.execute(
            "SELECT is_propagated FROM sessions WHERE element_id = ?", (session_id,)
        ).fetchone()
        return bool(row["is_propagated"])

    def trials(self, session_id):
        rows = self._db.execute(
            "SELECT * FROM trials WHERE session_id = ? ORDER BY n", (session_id,)
        )
        return [
            Trial(row["n"], row["status"] == "answered", bool(row["is_correct"]),
                  (row["red"], row["green"], row["blue"]))
            for row in rows
        ]

    def answers(self, session_id):
        """Answered trials only: abandoned ones are outside the likelihood."""
        answered = [trial for trial in self.trials(session_id) if trial.is_answered]
        return Answers(
            rgb=np.array([trial.rgb for trial in answered], dtype=int).reshape(-1, 3),
            correct=np.array([trial.is_correct for trial in answered], dtype=bool),
        )

    def record_shown_trial(self, session_id, n, quadrant, probe, shown_at):
        """Store a trial as soon as its plate appears.

        It stays 'abandoned' if no answer follows, even after a crash.
        """
        log = {name: getattr(probe, name) for name in (
            "theta", "kappa", "truncated", "is_random", "information",
            "predicted_correct", "max_information", "n_candidates",
        )}
        with self._db:
            self._db.execute(
                "INSERT INTO trials (session_id, n, status, quadrant, red, green, blue, "
                "demanded_x, demanded_y, shown_at, psi_log) "
                "VALUES (?, ?, 'abandoned', ?, ?, ?, ?, ?, ?, ?, ?)",
                (session_id, n, quadrant, *probe.rgb, *probe.demanded, shown_at,
                 json.dumps(log)),
            )

    def record_answer(self, session_id, n, answer, is_correct, answered_at):
        """Store an answer. The uncertainties of the session become outdated."""
        with self._db:
            self._db.execute(
                "UPDATE trials SET status = 'answered', answer = ?, is_correct = ?, "
                "answered_at = ? WHERE session_id = ? AND n = ?",
                (answer, int(is_correct), answered_at, session_id, n),
            )
            self._db.execute(
                "UPDATE sessions SET is_propagated = 0 WHERE element_id = ?",
                (session_id,),
            )

    def record_online_diagnostics(self, session_id, n, ess, acceptance):
        with self._db:
            self._db.execute(
                "UPDATE trials SET online_ess = ?, online_acceptance = ? "
                "WHERE session_id = ? AND n = ?", (ess, acceptance, session_id, n),
            )

    # Results of the offline propagation

    def save_posterior(self, session_id, posterior):
        """Replace the previous result in one transaction: all or nothing."""
        with self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO posteriors VALUES (?, ?, ?, ?, ?, ?)",
                (session_id, _now(), posterior.n_trials, json.dumps(posterior.summary),
                 json.dumps(posterior.sample), _pack_arrays(posterior.diagnostics)),
            )
            self._db.execute(
                "UPDATE sessions SET is_propagated = 1 WHERE element_id = ?",
                (session_id,),
            )

    def posterior(self, session_id):
        row = self._db.execute(
            "SELECT * FROM posteriors WHERE session_id = ?", (session_id,)
        ).fetchone()
        if row is None:
            return None
        return Posterior(row["n_trials"], json.loads(row["summary"]),
                         json.loads(row["sample"]), _unpack_arrays(row["diagnostics"]))

    # Preferences

    def preference(self, name, default):
        row = self._db.execute(
            "SELECT value FROM preferences WHERE name = ?", (name,)
        ).fetchone()
        return row["value"] if row else default

    def set_preference(self, name, value):
        with self._db:
            self._db.execute(
                "INSERT OR REPLACE INTO preferences VALUES (?, ?)", (name, value)
            )
