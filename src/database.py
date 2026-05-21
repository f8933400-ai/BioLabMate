"""SQLite persistence for BioLabMate experiment history."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from typing import Any

from src.utils import ensure_directory, get_user_data_dir


@dataclass(frozen=True)
class ExperimentRecord:
    experiment_name: str
    date: str
    operator: str
    experiment_type: str
    result_summary: str
    notes: str = ""
    input_data_json: str = "[]"
    result_data_json: str = "[]"
    chart_path: str | None = None
    attachment_path: str | None = None


class DatabaseManager:
    """Small SQLite wrapper for experiment history."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        data_dir = get_user_data_dir()
        self.db_path = Path(db_path) if db_path else data_dir / "biolabmate.sqlite3"
        ensure_directory(self.db_path.parent)
        self.initialize()

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with self.connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS experiments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    experiment_name TEXT NOT NULL,
                    date TEXT NOT NULL,
                    operator TEXT NOT NULL,
                    experiment_type TEXT NOT NULL,
                    result_summary TEXT NOT NULL,
                    notes TEXT,
                    input_data_json TEXT NOT NULL DEFAULT '[]',
                    result_data_json TEXT NOT NULL DEFAULT '[]',
                    chart_path TEXT,
                    attachment_path TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._migrate(connection)
            connection.commit()

    def _migrate(self, connection: sqlite3.Connection) -> None:
        columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(experiments)").fetchall()
        }
        migrations = {
            "input_data_json": "ALTER TABLE experiments ADD COLUMN input_data_json TEXT NOT NULL DEFAULT '[]'",
            "result_data_json": "ALTER TABLE experiments ADD COLUMN result_data_json TEXT NOT NULL DEFAULT '[]'",
            "chart_path": "ALTER TABLE experiments ADD COLUMN chart_path TEXT",
            "attachment_path": "ALTER TABLE experiments ADD COLUMN attachment_path TEXT",
        }
        for column_name, statement in migrations.items():
            if column_name not in columns:
                connection.execute(statement)

    def add_experiment(self, record: ExperimentRecord) -> int:
        with self.connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO experiments (
                    experiment_name, date, operator, experiment_type,
                    result_summary, notes, input_data_json, result_data_json,
                    chart_path, attachment_path, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record.experiment_name,
                    record.date,
                    record.operator,
                    record.experiment_type,
                    record.result_summary,
                    record.notes,
                    record.input_data_json,
                    record.result_data_json,
                    record.chart_path,
                    record.attachment_path,
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            connection.commit()
            return int(cursor.lastrowid)

    def list_experiments(self, experiment_type: str | None = None) -> list[sqlite3.Row]:
        query = "SELECT * FROM experiments"
        params: tuple[str, ...] = ()
        if experiment_type and experiment_type != "All":
            query += " WHERE experiment_type = ?"
            params = (experiment_type,)
        query += " ORDER BY date DESC, created_at DESC"
        with self.connect() as connection:
            return list(connection.execute(query, params))

    def get_experiment(self, experiment_id: int) -> sqlite3.Row | None:
        with self.connect() as connection:
            return connection.execute(
                "SELECT * FROM experiments WHERE id = ?",
                (experiment_id,),
            ).fetchone()

    def experiment_types(self) -> list[str]:
        with self.connect() as connection:
            rows = connection.execute(
                "SELECT DISTINCT experiment_type FROM experiments ORDER BY experiment_type"
            ).fetchall()
        return [str(row["experiment_type"]) for row in rows]


def to_json(data: Any) -> str:
    """Serialize record payloads for SQLite storage."""

    return json.dumps(data, ensure_ascii=False, default=str)


def from_json(payload: str | None, fallback: Any = None) -> Any:
    """Deserialize record payloads from SQLite storage."""

    if not payload:
        return fallback if fallback is not None else []
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        return fallback if fallback is not None else []
