import sqlite3

from src.database import DatabaseManager, ExperimentRecord, from_json, to_json


def test_database_saves_traceable_json_payloads(tmp_path):
    db_path = tmp_path / "history.sqlite3"
    manager = DatabaseManager(db_path)
    record_id = manager.add_experiment(
        ExperimentRecord(
            experiment_name="Traceability",
            date="2026-05-21",
            operator="Student",
            experiment_type="CFU",
            result_summary="mean=5e7",
            notes="Simulated data.",
            input_data_json=to_json([{"sample_id": "S1", "colonies": 50}]),
            result_data_json=to_json([{"cfu_per_ml": 50_000_000}]),
            chart_path="/tmp/chart.png",
        )
    )

    row = manager.get_experiment(record_id)

    assert row is not None
    assert from_json(row["input_data_json"])[0]["sample_id"] == "S1"
    assert from_json(row["result_data_json"])[0]["cfu_per_ml"] == 50_000_000
    assert row["chart_path"] == "/tmp/chart.png"


def test_database_migrates_older_experiments_table(tmp_path):
    db_path = tmp_path / "legacy.sqlite3"
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE experiments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                experiment_name TEXT NOT NULL,
                date TEXT NOT NULL,
                operator TEXT NOT NULL,
                experiment_type TEXT NOT NULL,
                result_summary TEXT NOT NULL,
                notes TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO experiments (
                experiment_name, date, operator, experiment_type, result_summary, notes, created_at
            )
            VALUES ('Legacy', '2026-05-21', 'Student', 'Dilution', 'ok', 'old row', '2026-05-21T00:00:00')
            """
        )

    manager = DatabaseManager(db_path)
    row = manager.list_experiments()[0]

    assert row["input_data_json"] == "[]"
    assert row["result_data_json"] == "[]"
    assert row["chart_path"] is None
    assert row["attachment_path"] is None
