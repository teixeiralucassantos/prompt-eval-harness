"""Persistencia de execucoes de avaliacao, para permitir comparar uma
execucao atual contra uma execucao anterior salva (deteccao de regressao
entre commits/versoes de prompt).
"""
from __future__ import annotations

import json
import sqlite3

from .runner import CaseResult, EvalRunReport
from .scorers import ScoreResult

_SCHEMA = """
CREATE TABLE IF NOT EXISTS case_results (
    run_id TEXT NOT NULL,
    case_id TEXT NOT NULL,
    input TEXT NOT NULL,
    output TEXT NOT NULL,
    scorer_name TEXT NOT NULL,
    passed INTEGER NOT NULL,
    score REAL NOT NULL,
    details TEXT NOT NULL
);
"""


class RunNotFoundError(KeyError):
    pass


class EvalRunRepository:
    def __init__(self, db_path: str = ":memory:"):
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def save_run(self, report: EvalRunReport) -> None:
        self._conn.executemany(
            """INSERT INTO case_results
               (run_id, case_id, input, output, scorer_name, passed, score, details)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            [
                (report.run_id, r.case_id, r.input, r.output, r.score.scorer_name,
                 int(r.score.passed), r.score.score, r.score.details)
                for r in report.results
            ],
        )
        self._conn.commit()

    def load_run(self, run_id: str) -> EvalRunReport:
        rows = self._conn.execute(
            "SELECT * FROM case_results WHERE run_id = ?", (run_id,)
        ).fetchall()
        if not rows:
            raise RunNotFoundError(run_id)
        results = [
            CaseResult(
                case_id=row["case_id"],
                input=row["input"],
                output=row["output"],
                score=ScoreResult(row["scorer_name"], bool(row["passed"]), row["score"], row["details"]),
            )
            for row in rows
        ]
        return EvalRunReport(run_id=run_id, results=results)

    def list_run_ids(self) -> list[str]:
        rows = self._conn.execute("SELECT DISTINCT run_id FROM case_results").fetchall()
        return [row["run_id"] for row in rows]
