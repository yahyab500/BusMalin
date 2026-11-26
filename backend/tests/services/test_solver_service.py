import pytest

from app.algorithms.tour import is_valid_tour
from app.domain.models import Distances
from app.services.solver_service import SolverService
from tests.helpers import random_points_matrix


class FakeRepository:
    """Faux repository : le service est testé sans aucun fichier."""

    def __init__(self, matrix):
        self.matrix = matrix

    def get_distances(self, scenario_id):
        return Distances(matrix=self.matrix)


def test_resout_avec_lalgorithme_demande():
    service = SolverService(FakeRepository(random_points_matrix(6, seed=2)))
    s = service.solve("demo", "plus_proche_voisin")
    assert s.algorithm == "plus_proche_voisin" and is_valid_tour(s.order, 6)


def test_compare_inclut_la_force_brute_pour_un_petit_scenario():
    service = SolverService(FakeRepository(random_points_matrix(6, seed=2)))
    results = service.compare("demo")
    assert set(results) == {"plus_proche_voisin", "force_brute"}
    assert results["force_brute"].length <= results["plus_proche_voisin"].length


def test_compare_ignore_la_force_brute_pour_un_grand_scenario():
    service = SolverService(FakeRepository(random_points_matrix(12, seed=2)))
    assert "force_brute" not in service.compare("demo")


@pytest.mark.parametrize("scenario_id", ["niveau1", "niveau2"])
def test_scenarios_dexemple_du_projet(scenario_id):
    """Test de bout en bout : vrais fichiers → repository → service → algorithmes."""
    results = SolverService().compare(scenario_id)
    optimum = results["force_brute"].length
    assert all(s.length >= optimum for s in results.values())
