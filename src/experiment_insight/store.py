import sqlite3
from collections.abc import Iterable
from contextlib import closing
from pathlib import Path


class ExperimentStore:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def initialize(self) -> None:
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    """
                    CREATE TABLE IF NOT EXISTS experiment_events (
                        experiment TEXT NOT NULL,
                        participant_id TEXT NOT NULL,
                        variant TEXT NOT NULL,
                        converted INTEGER NOT NULL CHECK (converted IN (0, 1)),
                        PRIMARY KEY (experiment, participant_id)
                    )
                    """
                )

    def replace_events(
        self, experiment: str, events: Iterable[tuple[str, str, int]]
    ) -> int:
        rows = list(events)
        with closing(self._connect()) as connection:
            with connection:
                connection.execute(
                    "DELETE FROM experiment_events WHERE experiment = ?", (experiment,)
                )
                connection.executemany(
                    """
                    INSERT INTO experiment_events
                        (experiment, participant_id, variant, converted)
                    VALUES (?, ?, ?, ?)
                    """,
                    [
                        (experiment, participant_id, variant, converted)
                        for participant_id, variant, converted in rows
                    ],
                )
        return len(rows)

    def summarize(self, experiment: str) -> dict[str, tuple[int, int]]:
        with closing(self._connect()) as connection:
            rows = connection.execute(
                """
                SELECT variant, COUNT(*) AS participants, SUM(converted) AS conversions
                FROM experiment_events
                WHERE experiment = ?
                GROUP BY variant
                ORDER BY variant
                """,
                (experiment,),
            ).fetchall()
        return {
            row["variant"]: (row["participants"], row["conversions"] or 0)
            for row in rows
        }
