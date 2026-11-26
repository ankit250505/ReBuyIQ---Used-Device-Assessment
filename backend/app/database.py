"""SQLite persistence for ReBuyIQ assessments."""

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


DEFAULT_DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        str(Path(__file__).resolve().parents[2] / "rebuyiq.db"),
    )
)


class AssessmentRepository:
    """Persist assessment inputs and inference results in SQLite."""

    def __init__(self, database_path: Optional[Path] = None) -> None:
        """Create a repository backed by ``database_path``."""

        self.database_path = database_path or DEFAULT_DATABASE_PATH
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS assessments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    device_type TEXT NOT NULL,
                    input_facts TEXT NOT NULL,
                    result TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )

    def create(
        self,
        device_type: str,
        input_facts: Dict[str, Any],
        result: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Save an assessment and return its complete stored representation."""

        created_at = datetime.now(timezone.utc)
        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO assessments
                    (device_type, input_facts, result, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (
                    device_type,
                    json.dumps(input_facts),
                    json.dumps(result),
                    created_at.isoformat(),
                ),
            )
            assessment_id = int(cursor.lastrowid)
        return {
            "assessment_id": assessment_id,
            "device_type": device_type,
            **result,
            "created_at": created_at,
        }

    def get(self, assessment_id: int) -> Optional[Dict[str, Any]]:
        """Return one assessment, or ``None`` when it does not exist."""

        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM assessments WHERE id = ?",
                (assessment_id,),
            ).fetchone()
        if row is None:
            return None
        return self._deserialize(row)

    def list(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Return the most recent assessments, capped at ``limit`` items."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT * FROM assessments
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [self._deserialize(row) for row in rows]

    @staticmethod
    def _deserialize(row: sqlite3.Row) -> Dict[str, Any]:
        result = json.loads(row["result"])
        return {
            "assessment_id": row["id"],
            "device_type": row["device_type"],
            **result,
            "created_at": datetime.fromisoformat(row["created_at"]),
        }