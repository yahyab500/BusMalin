"""Couche SERVICES : les cas d'utilisation (résoudre, comparer).

Enchaîne les couches du dessous : le repository fournit la matrice de
distances, l'algorithme renvoie une Solution. C'est ce service que la ligne de
commande et l'API utilisent.
"""

from __future__ import annotations

from dataclasses import replace

from app.algorithms import registry
from app.algorithms.fairness import fairest_direction, fairness_report
from app.algorithms.tour import n_students
from app.domain.models import Solution
from app.repositories.scenario_repository import ScenarioRepository


class SolverService:
    def __init__(self, repository: ScenarioRepository | None = None):
        # Passé en paramètre pour que les tests puissent fournir un faux repository.
        self.repository = repository or ScenarioRepository()
        self._references: dict[str, Solution] = {}

    def algorithms(self) -> list[dict]:
        """Algorithmes disponibles, dans l'ordre d'affichage."""
        return [
            {"name": name, "label": self.label(name), "max_students": registry.MAX_STUDENTS_BY_ALGORITHM.get(name)}
            for name in registry.SOLVERS
        ]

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

    def reference(self, scenario_id: str) -> Solution:
        """Le meilleur trajet de l'IA, celui auquel on compare le joueur.

        Jusqu'à 9 élèves, c'est l'optimum de la force brute (exact = True) ;
        au-delà, c'est le plus court des trajets trouvés par les heuristiques.
        Le résultat est gardé en mémoire : on ne le recalcule pas à chaque partie.
        """
        if scenario_id not in self._references:
            results = self.compare(scenario_id, record_steps=False)
            self._references[scenario_id] = min(results.values(), key=lambda s: (s.length, not s.exact))
        return self._references[scenario_id]

    def fairness(self, scenario_id: str, order: list[int]) -> dict:
        """Temps à bord des élèves pour ce trajet (mode Équitable)."""
        return fairness_report(order, self.repository.get_matrix(scenario_id))

    def make_fair(self, scenario_id: str, solution: Solution) -> Solution:
        """Même tournée, parcourue dans le sens où les élèves restent le moins longtemps à bord."""
        order = fairest_direction(solution.order, self.repository.get_matrix(scenario_id))
        return replace(solution, order=order, steps=[])
