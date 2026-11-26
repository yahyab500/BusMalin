"""Couche SERVICES : les cas d'utilisation (résoudre, comparer).

Enchaîne les couches du dessous : le repository fournit la matrice de
distances, l'algorithme renvoie une Solution. C'est ce service que la ligne de
commande utilise, et que l'API appellera.
"""

from __future__ import annotations

from app.algorithms import registry
from app.algorithms.tour import n_students
from app.domain.models import Solution
from app.repositories.scenario_repository import ScenarioRepository


class SolverService:
    def __init__(self, repository: ScenarioRepository | None = None):
        # Passé en paramètre pour que les tests puissent fournir un faux repository.
        self.repository = repository or ScenarioRepository()

    def label(self, algorithm: str) -> str:
        """Nom lisible d'un algorithme, par exemple « Force brute »."""
        return registry.LABELS.get(algorithm, algorithm)

    def solve(self, scenario_id: str, algorithm: str, **options) -> Solution:
        return registry.solve(algorithm, self.repository.get_matrix(scenario_id), **options)

    def compare(self, scenario_id: str, **options) -> dict[str, Solution]:
        """Lance tous les algorithmes applicables (la force brute est ignorée au-delà de 9 élèves)."""
        D = self.repository.get_matrix(scenario_id)
        return {
            name: registry.solve(name, D, **options)
            for name in registry.SOLVERS
            if registry.can_solve(name, n_students(D))
        }
