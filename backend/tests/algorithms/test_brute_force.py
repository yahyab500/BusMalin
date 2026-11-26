from itertools import permutations
from math import factorial

import pytest

from app.algorithms.tour import is_valid_tour, tour_length
from app.algorithms.brute_force import MAX_STUDENTS, brute_force
from app.algorithms.nearest_neighbor import nearest_neighbor
from tests.helpers import line_matrix, random_points_matrix


def reference_optimum(D):
    """Optimum calculé de la façon la plus naïve possible, pour vérifier brute_force."""
    n = len(D) - 1
    return min(tour_length([0, *p, 0], D) for p in permutations(range(1, n + 1)))


def test_aucun_eleve():
    s = brute_force([[0]])
    assert s.order == [0, 0] and s.length == 0 and s.exact


def test_carre():
    square = [[0, 1, 2, 1], [1, 0, 1, 2], [2, 1, 0, 1], [1, 2, 1, 0]]
    assert brute_force(square).length == 4


def test_trouve_loptimum_que_le_glouton_rate():
    D = line_matrix([0, 1, -2, 5])
    s = brute_force(D)
    assert s.length == 14
    assert nearest_neighbor(D).length == 16


@pytest.mark.parametrize("seed", range(30))
def test_jamais_battue_par_le_glouton(seed):
    n = 2 + seed % 7  # de 2 à 8 élèves
    D = random_points_matrix(n, seed)
    exact = brute_force(D)
    assert is_valid_tour(exact.order, n)
    assert exact.length == pytest.approx(tour_length(exact.order, D))
    assert exact.length == pytest.approx(reference_optimum(D))
    assert exact.length <= nearest_neighbor(D).length + 1e-9


@pytest.mark.parametrize("seed", range(10))
def test_symetrie_meme_resultat_deux_fois_moins_dessais(seed):
    n = 3 + seed % 5
    D = random_points_matrix(n, seed)
    normal = brute_force(D)
    sym = brute_force(D, exploit_symmetry=True)
    assert sym.length == pytest.approx(normal.length)
    assert normal.explored == factorial(n)
    assert sym.explored == factorial(n) // 2


def test_symetrie_refusee_si_matrice_asymetrique():
    D = [[0, 1, 2], [5, 0, 1], [2, 1, 0]]
    with pytest.raises(ValueError, match="symétrique"):
        brute_force(D, exploit_symmetry=True)


def test_refuse_trop_deleves():
    D = random_points_matrix(MAX_STUDENTS + 1, seed=0)
    with pytest.raises(ValueError, match="Force brute refusée"):
        brute_force(D)


def test_etapes_ameliorations_successives():
    s = brute_force(random_points_matrix(6, seed=3))
    lengths = [step.length for step in s.steps]
    assert lengths == sorted(lengths, reverse=True)   # chaque étape améliore la précédente
    assert s.steps[-1].order == s.order
