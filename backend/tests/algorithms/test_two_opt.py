import pytest

from app.algorithms.brute_force import brute_force
from app.algorithms.nearest_neighbor import nearest_neighbor
from app.algorithms.tour import is_valid_tour, tour_length
from app.algorithms.two_opt import reverse_segment, two_opt
from tests.helpers import line_matrix, random_points_matrix


def test_inverser_une_portion():
    assert reverse_segment([0, 1, 2, 3, 4, 0], 1, 3) == [0, 3, 2, 1, 4, 0]


def test_supprime_le_croisement_du_glouton():
    """Sur la droite [0, 1, -2, 5], le glouton fait 16 ; le 2-opt retrouve l'optimum 14."""
    D = line_matrix([0, 1, -2, 5])
    assert nearest_neighbor(D).length == 16
    assert two_opt(D).length == 14


@pytest.mark.parametrize("seed", range(10))
def test_jamais_plus_long_que_le_trajet_de_depart(seed):
    D = random_points_matrix(9, seed=seed)
    s = two_opt(D)
    assert is_valid_tour(s.order, 9)
    assert s.length <= nearest_neighbor(D).length + 1e-9
    assert s.length >= brute_force(D, record_steps=False).length - 1e-9
    assert s.length == pytest.approx(tour_length(s.order, D))


def test_part_du_trajet_fourni():
    D = random_points_matrix(6, seed=3)
    start = [0, 6, 5, 4, 3, 2, 1, 0]
    s = two_opt(D, initial_order=start)
    assert s.length <= tour_length(start, D) + 1e-9
    assert s.steps[0].order == start


def test_matrice_non_symetrique():
    D = [[0, 1, 9, 9], [9, 0, 1, 9], [9, 9, 0, 1], [1, 9, 9, 0]]
    s = two_opt(D, initial_order=[0, 3, 2, 1, 0])
    assert s.length == tour_length(s.order, D) <= tour_length([0, 3, 2, 1, 0], D)


@pytest.mark.parametrize("D", [[[0]], [[0, 5], [5, 0]]])
def test_petits_cas(D):
    assert is_valid_tour(two_opt(D).order, len(D) - 1)
