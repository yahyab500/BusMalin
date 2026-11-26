import pytest

from app.algorithms.tour import is_valid_tour, tour_length
from app.algorithms.nearest_neighbor import nearest_neighbor
from tests.helpers import line_matrix, random_points_matrix


def test_aucun_eleve():
    s = nearest_neighbor([[0]])
    assert s.order == [0, 0] and s.length == 0


def test_un_seul_eleve():
    s = nearest_neighbor([[0, 5], [5, 0]])
    assert s.order == [0, 1, 0] and s.length == 10


def test_choisit_toujours_le_plus_proche():
    # École en 0, élèves en 1, -2 et 5 sur une droite
    D = line_matrix([0, 1, -2, 5])
    s = nearest_neighbor(D)
    assert s.order == [0, 1, 2, 3, 0]
    assert s.length == 1 + 3 + 7 + 5  # = 16


def test_le_glouton_nest_pas_optimal():
    """Exemple à montrer à l'oral : le glouton fait 16 alors que l'optimum est 14."""
    D = line_matrix([0, 1, -2, 5])
    optimum = tour_length([0, 2, 1, 3, 0], D)  # aller à -2, puis remonter jusqu'à 5
    assert optimum == 14
    assert nearest_neighbor(D).length > optimum


def test_egalite_departagee_par_le_plus_petit_numero():
    D = line_matrix([0, 3, -3])  # les deux élèves sont à 3
    assert nearest_neighbor(D).order == [0, 1, 2, 0]


@pytest.mark.parametrize("seed", range(50))
def test_trajet_valide_et_longueur_coherente(seed):
    n = 2 + seed % 15
    D = random_points_matrix(n, seed)
    s = nearest_neighbor(D)
    assert is_valid_tour(s.order, n)
    assert s.length == pytest.approx(tour_length(s.order, D))
    assert s.exact is False


def test_etapes_pour_lanimation():
    D = random_points_matrix(5, seed=1)
    s = nearest_neighbor(D)
    assert len(s.steps) == 6                     # 5 élèves + retour à l'école
    assert s.steps[-1].order == s.order
    assert s.steps[-1].length == pytest.approx(s.length)
    assert nearest_neighbor(D, record_steps=False).steps == []


def test_deterministe():
    D = random_points_matrix(12, seed=7)
    assert nearest_neighbor(D).order == nearest_neighbor(D).order
