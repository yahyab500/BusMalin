"""Couche SERVICES : les niveaux du jeu (liste, contenu, génération).

Pour dessiner un niveau, l'interface a besoin du scénario (grille, école,
maisons) ET des chemins entre les points, calculés à l'avance par A*.
"""

from __future__ import annotations

from app.algorithms.pathfinding import distance_matrix
from app.algorithms.scenario_generator import generate_scenario
from app.domain.levels import LEVELS
from app.repositories.scenario_repository import ScenarioRepository

DISTANCES_NOTE = "Plus courts chemins calculés par A* (heuristique de Manhattan)."


class LevelService:
    def __init__(self, repository: ScenarioRepository | None = None):
        self.repository = repository or ScenarioRepository()

    def levels(self) -> list[dict]:
        """Résumé de chaque niveau, du plus facile au plus difficile."""
        result = []
        for scenario_id in self.repository.list_ids():
            s = self.repository.get_scenario(scenario_id)
            result.append({
                "id": scenario_id,
                "level": s.get("level"),
                "label": s.get("label", scenario_id),
                "n_students": len(s["students"]),
                "size": s["size"],
            })
        return sorted(result, key=lambda lv: (lv["level"] is None, lv["level"] or 0, lv["id"]))

    def level(self, scenario_id: str) -> dict:
        """Tout ce qu'il faut pour afficher un niveau : {"id", "scenario", "distances"}."""
        return {
            "id": scenario_id,
            "scenario": self.repository.get_scenario(scenario_id),
            "distances": self.repository.get_distances(scenario_id),
        }

    def generate(self) -> list[dict]:
        """Crée les niveaux manquants de app/domain/levels.py et recalcule toutes les distances par A*."""
        report = []
        for lv in LEVELS:
            created = not self.repository.exists(lv["id"])
            if created:
                scenario = generate_scenario(lv["n_students"], lv["size"], lv["seed"],
                                             scenario_id=lv["id"], level=lv["level"], label=lv["label"])
            else:
                scenario = self.repository.get_scenario(lv["id"])
                scenario.setdefault("label", lv["label"])
            self.repository.save_scenario(lv["id"], scenario)
            result = distance_matrix(scenario, "astar")
            self.repository.save_distances(lv["id"], result["matrix"], result["paths"], DISTANCES_NOTE)
            report.append({"id": lv["id"], "created": created, "explored": result["explored"]})
        return report

    def compare_pathfinding(self, scenario_id: str) -> dict:
        """BFS et A* sur toutes les paires de points du niveau : mêmes distances, mais combien de cases explorées ?"""
        scenario = self.repository.get_scenario(scenario_id)
        by_bfs, by_astar = distance_matrix(scenario, "bfs"), distance_matrix(scenario, "astar")
        n = len(scenario["students"]) + 1
        return {
            "scenario_id": scenario_id,
            "pairs": n * (n - 1) // 2,
            "bfs_explored": by_bfs["explored"],
            "astar_explored": by_astar["explored"],
            "same_distances": by_bfs["matrix"] == by_astar["matrix"],
        }
