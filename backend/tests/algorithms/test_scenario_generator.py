import math

import pytest

from app.algorithms.pathfinding import distance_matrix
from app.algorithms.scenario_generator import generate_scenario


def test_meme_graine_meme_scenario():
    assert generate_scenario(6, 10, seed=5) == generate_scenario(6, 10, seed=5)
    assert generate_scenario(6, 10, seed=5) != generate_scenario(6, 10, seed=6)


@pytest.mark.parametrize("seed", range(20))
def test_toutes_les_maisons_sont_accessibles(seed):
    scenario = generate_scenario(8, 12, seed=seed, obstacle_ratio=0.3)
    D = distance_matrix(scenario)["matrix"]
    assert all(math.isfinite(d) for row in D for d in row)


def test_format_du_contrat_de_donnees():
    s = generate_scenario(4, 8, seed=1, scenario_id="test", level=3, label="Test")
    assert (s["id"], s["level"], s["label"], s["size"], s["seed"]) == ("test", 3, "Test", 8, 1)
    assert [e["id"] for e in s["students"]] == [1, 2, 3, 4]
    cells = [(s["school"]["x"], s["school"]["y"])] + [(e["x"], e["y"]) for e in s["students"]]
    assert len(set(cells)) == 5                                  # pas deux maisons au même endroit
    assert not set(cells) & {tuple(c) for c in s["obstacles"]}  # personne n'habite dans un immeuble


def test_grille_trop_petite():
    with pytest.raises(ValueError, match="trop petite"):
        generate_scenario(10, 3, seed=1)


@pytest.mark.parametrize("args", [(0, 10, 1), (3, 1, 1)])
def test_parametres_invalides(args):
    with pytest.raises(ValueError):
        generate_scenario(*args)
