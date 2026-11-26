import pytest

from app.algorithms.brute_force import brute_force
from app.algorithms.nearest_neighbor import nearest_neighbor
from app.algorithms.simulated_annealing import simulated_annealing
from app.algorithms.tour import is_valid_tour, tour_length
from tests.helpers import random_points_matrix


def test_meme_graine_meme_resultat():
    D = random_points_matrix(12, seed=4)
    assert simulated_annealing(D, seed=1).order == simulated_annealing(D, seed=1).order


@pytest.mark.parametrize("seed", range(8))
def test_trouve_loptimum_sur_les_petits_scenarios(seed):
    D = random_points_matrix(8, seed=seed)
    s = simulated_annealing(D, record_steps=False)
    assert is_valid_tour(s.order, 8)
    assert s.length == pytest.approx(brute_force(D, record_steps=False).length)


def test_ameliore_le_plus_proche_voisin_sur_un_grand_scenario():
    D = random_points_matrix(30, seed=1)
    s = simulated_annealing(D, record_steps=False)
    assert s.length < nearest_neighbor(D).length
    assert s.length == pytest.approx(tour_length(s.order, D))
    assert s.explored == 3000 * 30


def test_les_etapes_sont_de_plus_en_plus_courtes():
    s = simulated_annealing(random_points_matrix(10, seed=2))
    lengths = [step.length for step in s.steps]
    assert lengths == sorted(lengths, reverse=True)


@pytest.mark.parametrize("D", [[[0]], [[0, 5], [5, 0]], [[0, 1, 2], [1, 0, 1], [2, 1, 0]]])
def test_petits_cas(D):
    assert is_valid_tour(simulated_annealing(D).order, len(D) - 1)


def test_refroidissement_invalide():
    with pytest.raises(ValueError, match="refroidissement"):
        simulated_annealing(random_points_matrix(5, seed=1), cooling=1.5)
