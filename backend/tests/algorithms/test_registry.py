import pytest

from app.algorithms.registry import SOLVERS, can_solve, solve
from app.algorithms.tour import is_valid_tour
from tests.helpers import random_points_matrix


def test_algorithme_inconnu():
    with pytest.raises(ValueError, match="Algorithme inconnu"):
        solve("dijkstra_magique", [[0]])


@pytest.mark.parametrize("name", sorted(SOLVERS))
def test_chaque_algorithme_renvoie_un_trajet_valide(name):
    D = random_points_matrix(7, seed=11)
    s = solve(name, D)
    assert s.algorithm == name
    assert is_valid_tour(s.order, 7)


def test_limite_de_la_force_brute():
    assert can_solve("force_brute", 9)
    assert not can_solve("force_brute", 10)
    assert can_solve("plus_proche_voisin", 1000)
