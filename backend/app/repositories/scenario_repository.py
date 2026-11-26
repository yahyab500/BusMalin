"""Couche REPOSITORIES : le seul endroit qui sait où sont rangées les données.

Fichiers de data/scenarios/ :
    niveau1.json            → le scénario (grille, école, élèves)
    niveau1_distances.json  → la matrice de distances et les chemins
    niveau1_solutions.json  → les solutions pré-calculées, lues par le front-end
"""

from __future__ import annotations

import json
from pathlib import Path

from app.domain.models import Matrix, Solution

DATA_FOLDER = Path(__file__).resolve().parents[3] / "data" / "scenarios"


class ScenarioNotFoundError(LookupError):
    """Le scénario demandé n'existe pas."""


class ScenarioRepository:
    def __init__(self, folder: Path = DATA_FOLDER):
        self.folder = Path(folder)

    def list_ids(self) -> list[str]:
        """Identifiants des scénarios, par exemple ["niveau1", "niveau2"]."""
        return sorted(
            p.stem for p in self.folder.glob("*.json")
            if not p.stem.endswith(("_distances", "_solutions"))
        )

    def get_scenario(self, scenario_id: str) -> dict:
        return self._read(f"{scenario_id}.json")

    def get_matrix(self, scenario_id: str) -> Matrix:
        return self._read(f"{scenario_id}_distances.json")["matrix"]

    def save_solutions(self, scenario_id: str, solutions: dict[str, Solution]) -> Path:
        """Écrit les solutions (sans les étapes d'animation) dans <id>_solutions.json."""
        content = {
            "scenario_id": self.get_scenario(scenario_id)["id"],
            "solutions": {
                name: {**{k: v for k, v in s.to_dict().items() if k != "steps"}, "time_ms": round(s.time_ms, 3)}
                for name, s in solutions.items()
            },
        }
        path = self.folder / f"{scenario_id}_solutions.json"
        path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        return path

    def _read(self, filename: str) -> dict:
        path = self.folder / filename
        if not path.exists():
            raise ScenarioNotFoundError(f"Fichier introuvable : {path}")
        return json.loads(path.read_text(encoding="utf-8"))
