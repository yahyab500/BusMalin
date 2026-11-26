import json
from pathlib import Path

import pytest

from app.algorithms.tour import is_valid_tour
from app.cli import main
from app.algorithms.registry import SOLVERS, solve

SCENARIOS = Path(__file__).resolve().parents[3] / "data" / "scenarios"


def test_solveur_inconnu():
    with pytest.raises(ValueError, match="Algorithme inconnu"):
        solve("dijkstra_magique", [[0]])


@pytest.mark.parametrize("name", sorted(SOLVERS))
@pytest.mark.parametrize("level", ["niveau1", "niveau2"])
def test_tous_les_solveurs_sur_les_scenarios_dexemple(name, level):
    data = json.loads((SCENARIOS / f"{level}_distances.json").read_text(encoding="utf-8"))
    D = data["matrix"]
    s = solve(name, D)
    assert is_valid_tour(s.order, len(D) - 1)
    assert s.algorithm == name


def test_demo_sexecute(capsys):
    assert main(["demo"]) == 0
    assert "Force brute" in capsys.readouterr().out
