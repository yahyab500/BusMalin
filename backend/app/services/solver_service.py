"""Couche SERVICES : les cas d'utilisation de l'application.

Un service répond à une demande de l'utilisateur (« résous ce scénario avec cet
algorithme », « compare tous les algorithmes ») en enchaînant les autres couches :

    1. demander les données au repository ;
    2. donner la matrice de distances à l'algorithme ;
    3. renvoyer la Solution.

C'est ce service que l'API (Ihssane) appellera dans la route /solve, et que la
ligne de commande utilise déjà. Le service ne lit aucun fichier lui-même et ne
contient aucun algorithme : il coordonne.
"""

from __future__ import annotations

from app.algorithms import registry
from app.domain.models import Distances, Solution
from app.repositories.scenario_repository import ScenarioRepository


class SolverService:
    def __init__(self, repository: ScenarioRepository | None = None):
        # Le repository est passé en paramètre : les tests peuvent en fournir un autre.
        self.repository = repository or ScenarioRepository()

    def available_algorithms(self) -> list[str]:
        return list(registry.SOLVERS)

    def distances(self, scenario_id: str) -> Distances:
        """Distances entre tous les points du scénario.

        Aujourd'hui : lues dans le fichier pré-calculé.
        Plus tard : calculées par l'A* d'Ihssane (app/algorithms/), par exemple
        ``compute_distances(self.repository.get_scenario(scenario_id))``.
        """
        return self.repository.get_distances(scenario_id)

    def solve(self, scenario_id: str, algorithm: str, **options) -> Solution:
        """Résout un scénario avec un algorithme donné."""
        D = self.distances(scenario_id).matrix
        return registry.solve(algorithm, D, **options)

    def compare(self, scenario_id: str, **options) -> dict[str, Solution]:
        """Lance tous les algorithmes applicables au scénario (la force brute est ignorée au-delà de 9 élèves)."""
        D = self.distances(scenario_id).matrix
        n = len(D) - 1
        return {
            name: registry.solve(name, D, **options)
            for name in registry.SOLVERS
            if registry.can_solve(name, n)
        }
