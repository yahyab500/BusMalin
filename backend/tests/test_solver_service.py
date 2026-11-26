import pytest

from app.algorithms.registry import SOLVERS
from app.algorithms.tour import is_valid_tour
from app.services.solver_service import SolverService
from tests.helpers import random_points_matrix


class FakeRepository:
    """Faux repository : le service est testé sans aucun fichier."""

    def __init__(self, matrix):
        self.matrix = matrix

    def get_matrix(self, scenario_id):
        return self.matrix


def test_resout_avec_lalgorithme_demande():
    service = SolverService(FakeRepository(random_points_matrix(6, seed=2)))
    s = service.solve("demo", "plus_proche_voisin")
    assert s.algorithm == "plus_proche_voisin" and is_valid_tour(s.order, 6)


def test_compare_inclut_la_force_brute_pour_un_petit_scenario():
    service = SolverService(FakeRepository(random_points_matrix(6, seed=2)))
    results = service.compare("demo")
    assert set(results) == set(SOLVERS)
    assert all(results["force_brute"].length <= s.length for s in results.values())


def test_compare_ignore_la_force_brute_pour_un_grand_scenario():
    service = SolverService(FakeRepository(random_points_matrix(12, seed=2)))
    assert "force_brute" not in service.compare("demo")


@pytest.mark.parametrize("scenario_id", ["niveau1", "niveau2"])
def test_scenarios_dexemple_du_projet(scenario_id):
    """De bout en bout : vrais fichiers → repository → service → algorithmes."""
    results = SolverService().compare(scenario_id)
    optimum = results["force_brute"].length
    assert all(s.length >= optimum for s in results.values())


def test_liste_des_algorithmes_dans_lordre():
    names = [a["name"] for a in SolverService().algorithms()]
    assert names == ["plus_proche_voisin", "two_opt", "recuit_simule", "force_brute"]


def test_reference_exacte_ou_heuristique():
    service = SolverService()
    assert service.reference("niveau2").exact and service.reference("niveau2").length == 58
    big = service.reference("niveau4")
    assert not big.exact and big.length == min(s.length for s in service.compare("niveau4", record_steps=False).values())


def test_mode_equitable_meme_longueur_moins_de_temps_a_bord():
    service = SolverService()
    solution = service.solve("niveau1", "force_brute")
    reverse = type(solution)(**{**solution.to_dict(), "order": solution.order[::-1], "steps": []})
    fair = service.make_fair("niveau1", reverse)
    assert fair.length == reverse.length
    assert service.fairness("niveau1", fair.order)["mean"] <= service.fairness("niveau1", reverse.order)["mean"]
