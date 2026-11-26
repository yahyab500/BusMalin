import math

import pytest

from app.algorithms.tour import is_valid_tour, tour_length, validate_matrix
from app.domain.models import Solution

# Carré de côté 1 : école en (0,0), élèves en (1,0), (1,1), (0,1)
SQUARE = [
    [0, 1, 2, 1],
    [1, 0, 1, 2],
    [2, 1, 0, 1],
    [1, 2, 1, 0],
]


def test_tour_length_carre():
    assert tour_length([0, 1, 2, 3, 0], SQUARE) == 4
    assert tour_length([0, 2, 1, 3, 0], SQUARE) == 6


def test_is_valid_tour():
    assert is_valid_tour([0, 1, 2, 3, 0], 3)
    assert is_valid_tour([0, 0], 0)
    assert not is_valid_tour([1, 2, 3, 0], 3)        # ne part pas de l'école
    assert not is_valid_tour([0, 1, 2, 3], 3)        # ne revient pas
    assert not is_valid_tour([0, 1, 1, 3, 0], 3)     # élève 2 oublié, élève 1 deux fois
    assert not is_valid_tour([0, 1, 2, 0], 3)        # trop court


def test_validate_matrix_accepte_une_matrice_correcte():
    validate_matrix(SQUARE)


@pytest.mark.parametrize(
    "matrix, message",
    [
        ([], "vide"),
        ([[0, 1], [1]], "carrée"),
        ([[0, math.inf], [math.inf, 0]], "inaccessible"),
        ([[0, -1], [-1, 0]], "négative"),
        ([[1, 1], [1, 0]], "lui-même"),
    ],
)
def test_validate_matrix_refuse_les_matrices_invalides(matrix, message):
    with pytest.raises(ValueError, match=message):
        validate_matrix(matrix)


def test_solution_to_dict():
    s = Solution(algorithm="test", order=[0, 1, 0], length=2)
    d = s.to_dict()
    assert d["order"] == [0, 1, 0] and d["steps"] == [] and d["exact"] is False
