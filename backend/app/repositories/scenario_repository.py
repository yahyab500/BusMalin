"""Couche REPOSITORIES : lire et écrire les données.

Un « repository » (dépôt de données) est le seul endroit du code qui sait OÙ
sont rangées les données. Ici, ce sont des fichiers JSON dans data/scenarios/ :

    niveau1.json            → le scénario (grille, école, élèves)
    niveau1_distances.json  → la matrice de distances et les chemins
    niveau1_solutions.json  → les solutions pré-calculées (pour le front-end v0)

Si demain les scénarios sont dans une base SQLite, seul ce fichier change :
les services et les algorithmes n'en savent rien.
"""

from __future__ import annotations

import json
from pathlib import Path

from app.domain.models import Distances, Scenario, Solution

DEFAULT_FOLDER = Path(__file__).resolve().parents[3] / "data" / "scenarios"


class ScenarioNotFoundError(LookupError):
    """Le scénario demandé n'existe pas."""


class ScenarioRepository:
    """Accès aux scénarios enregistrés en JSON."""

    def __init__(self, folder: Path = DEFAULT_FOLDER):
        self.folder = Path(folder)

    def list_ids(self) -> list[str]:
        """Identifiants des scénarios disponibles, par exemple ["niveau1", "niveau2"]."""
        return sorted(
            p.stem for p in self.folder.glob("*.json")
            if not p.stem.endswith(("_distances", "_solutions"))
        )

    def get_scenario(self, scenario_id: str) -> Scenario:
        return Scenario.from_dict(self._read(f"{scenario_id}.json"))

    def get_distances(self, scenario_id: str) -> Distances:
        data = self._read(f"{scenario_id}_distances.json")
        return Distances(matrix=data["matrix"], paths=data.get("paths", []))

    def save_solutions(self, scenario_id: str, solutions: dict[str, Solution]) -> Path:
        """Enregistre les solutions (sans les étapes d'animation) dans <id>_solutions.json."""
        content = {
            "scenario_id": self.get_scenario(scenario_id).id,
            "solutions": {
                name: {**{k: v for k, v in s.to_dict().items() if k != "steps"}, "time_ms": round(s.time_ms, 3)}
                for name, s in solutions.items()
            },
        }
        path = self.folder / f"{scenario_id}_solutions.json"
        path.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        return path

    def _read(self, filename: str) -> dict:
        path = self.folder / filename
        if not path.exists():
            raise ScenarioNotFoundError(f"Fichier introuvable : {path}")
        return json.loads(path.read_text(encoding="utf-8"))
