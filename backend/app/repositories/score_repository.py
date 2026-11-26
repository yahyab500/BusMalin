"""Couche REPOSITORIES : le classement, enregistré dans une base SQLite.

SQLite est une base de données contenue dans un seul fichier (data/busmalin.db) :
pas de serveur à installer, et le module sqlite3 est fourni avec Python. C'est
suffisant pour un classement ; on passerait à PostgreSQL si des milliers de
joueurs jouaient en même temps.

Les requêtes utilisent des paramètres « ? » et jamais de texte collé dans le SQL :
c'est ce qui protège contre les injections SQL (un pseudo comme
« x'); DROP TABLE scores; -- » est enregistré tel quel, sans danger).
"""

from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.domain.models import Score

# Le chemin peut être changé avec la variable d'environnement BUSMALIN_DB (utile en production)
DEFAULT_DB = Path(os.environ.get("BUSMALIN_DB", Path(__file__).resolve().parents[3] / "data" / "busmalin.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS scores (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    pseudo        TEXT    NOT NULL,
    scenario_id   TEXT    NOT NULL,
    score         INTEGER NOT NULL,
    stars         INTEGER NOT NULL,
    player_length REAL    NOT NULL,
    ai_length     REAL    NOT NULL,
    created_at    TEXT    NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_scores_scenario ON scores (scenario_id, score DESC);
"""

COLUMNS = "id, pseudo, scenario_id, score, stars, player_length, ai_length, created_at"


class ScoreRepository:
    def __init__(self, db_path: Path | str = DEFAULT_DB):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as db:
            db.executescript(SCHEMA)

    def add(self, score: Score) -> Score:
        """Enregistre une partie et la renvoie avec son id et sa date."""
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with self._connect() as db:
            cursor = db.execute(
                "INSERT INTO scores (pseudo, scenario_id, score, stars, player_length, ai_length, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (score.pseudo, score.scenario_id, score.score, score.stars,
                 score.player_length, score.ai_length, created_at),
            )
            new_id = cursor.lastrowid
        return Score(**{**score.to_dict(), "id": new_id, "created_at": created_at})

    def top(self, scenario_id: str, limit: int = 10) -> list[Score]:
        """Meilleures parties d'un niveau : plus haut score d'abord, puis la plus ancienne."""
        with self._connect() as db:
            rows = db.execute(
                f"SELECT {COLUMNS} FROM scores WHERE scenario_id = ? ORDER BY score DESC, id ASC LIMIT ?",
                (scenario_id, limit),
            ).fetchall()
        return [self._to_score(row) for row in rows]

    def rank(self, score: Score) -> int:
        """Place de cette partie dans le classement de son niveau (1 = première)."""
        with self._connect() as db:
            (better,) = db.execute(
                "SELECT COUNT(*) FROM scores WHERE scenario_id = ? AND (score > ? OR (score = ? AND id < ?))",
                (score.scenario_id, score.score, score.score, score.id),
            ).fetchone()
        return better + 1

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        """Ouvre la base, valide les changements (commit) à la fin, puis ferme toujours le fichier."""
        db = sqlite3.connect(self.db_path)
        try:
            with db:
                yield db
        finally:
            db.close()

    @staticmethod
    def _to_score(row: tuple) -> Score:
        id_, pseudo, scenario_id, score, stars, player_length, ai_length, created_at = row
        return Score(pseudo, scenario_id, score, stars, player_length, ai_length, created_at, id_)
