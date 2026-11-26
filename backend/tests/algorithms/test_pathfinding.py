import json

import pytest

from app.algorithms.pathfinding import astar, bfs, distance_matrix, manhattan, neighbors
from app.repositories.scenario_repository import DATA_FOLDER

# Grille 5 × 5 avec un mur vertical en x = 2, ouvert seulement en bas (y = 4) :
#   . . # . .
#   . . # . .
#   . . # . .
#   . . # . .
#   . . . . .
WALL = {(2, 0), (2, 1), (2, 2), (2, 3)}


def test_voisins_dans_la_grille_et_hors_immeubles():
    assert sorted(neighbors((0, 0), 5, set())) == [(0, 1), (1, 0)]
    assert sorted(neighbors((1, 0), 5, WALL)) == [(0, 0), (1, 1)]


def test_heuristique_de_manhattan():
    assert manhattan((0, 0), (3, 4)) == 7


@pytest.mark.parametrize("search", [bfs, astar])
def test_contourne_le_mur(search):
    result = search((0, 0), (4, 0), 5, WALL)
    # Sans mur : 4 pas. Avec le mur, il faut descendre jusqu'en bas puis remonter : 4 + 4 + 4 = 12
    assert result.length == 12
    assert result.path[0] == (0, 0) and result.path[-1] == (4, 0)
    assert not set(result.path) & WALL
    for a, b in zip(result.path, result.path[1:]):
        assert manhattan(a, b) == 1          # on avance d'une case à la fois


@pytest.mark.parametrize("search", [bfs, astar])
def test_arrivee_inaccessible(search):
    closed = {(1, 0), (0, 1)}                # la case (0, 0) est enfermée
    result = search((0, 0), (3, 3), 4, closed)
    assert result.path is None and result.length == float("inf")


@pytest.mark.parametrize("search", [bfs, astar])
def test_depart_egal_arrivee(search):
    assert search((2, 2), (2, 2), 5, set()).length == 0


def test_astar_explore_moins_que_bfs_sur_une_grille_ouverte():
    start, goal = (0, 0), (9, 9)
    b, a = bfs(start, goal, 10, set()), astar(start, goal, 10, set())
    assert a.length == b.length == 18
    assert a.explored < b.explored


def test_matrice_identique_avec_bfs_et_astar_sur_les_scenarios_du_projet():
    scenario = json.loads((DATA_FOLDER / "niveau2.json").read_text(encoding="utf-8"))
    by_astar, by_bfs = distance_matrix(scenario, "astar"), distance_matrix(scenario, "bfs")
    assert by_astar["matrix"] == by_bfs["matrix"]
    assert by_astar["explored"] < by_bfs["explored"]


def test_matrice_symetrique_et_chemins_coherents():
    scenario = {
        "size": 5, "obstacles": [list(c) for c in WALL],
        "school": {"x": 0, "y": 0},
        "students": [{"id": 1, "name": "A", "x": 4, "y": 0}, {"id": 2, "name": "B", "x": 0, "y": 4}],
    }
    result = distance_matrix(scenario)
    D, paths = result["matrix"], result["paths"]
    assert D == [[0, 12, 4], [12, 0, 8], [4, 8, 0]]
    assert paths[0][1][0] == [0, 0] and paths[0][1][-1] == [4, 0]
    assert paths[1][0] == paths[0][1][::-1]
    assert all(len(paths[i][j]) - 1 == D[i][j] for i in range(3) for j in range(3) if i != j)
