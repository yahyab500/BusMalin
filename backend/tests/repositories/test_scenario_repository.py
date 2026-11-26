import json

import pytest

from app.domain.models import Position, Solution
from app.repositories.scenario_repository import ScenarioNotFoundError, ScenarioRepository

SCENARIO = {
    "id": "test-mini",
    "level": 1,
    "size": 3,
    "obstacles": [[1, 1]],
    "school": {"x": 0, "y": 0},
    "students": [{"id": 1, "name": "Élève 1", "x": 2, "y": 2}],
    "seed": 7,
}


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "mini.json").write_text(json.dumps(SCENARIO), encoding="utf-8")
    (tmp_path / "mini_distances.json").write_text(json.dumps({"matrix": [[0, 4], [4, 0]], "paths": []}), encoding="utf-8")
    return ScenarioRepository(tmp_path)


def test_liste_les_scenarios_sans_les_fichiers_annexes(repo):
    assert repo.list_ids() == ["mini"]


def test_lit_un_scenario(repo):
    s = repo.get_scenario("mini")
    assert s.id == "test-mini"
    assert s.school == Position(0, 0)
    assert s.points == [Position(0, 0), Position(2, 2)]
    assert s.obstacles == [Position(1, 1)]


def test_aller_retour_json(repo):
    assert repo.get_scenario("mini").to_dict() == SCENARIO


def test_lit_les_distances(repo):
    assert repo.get_distances("mini").matrix == [[0, 4], [4, 0]]


def test_scenario_introuvable(repo):
    with pytest.raises(ScenarioNotFoundError):
        repo.get_scenario("niveau99")


def test_enregistre_les_solutions(repo):
    path = repo.save_solutions("mini", {"x": Solution(algorithm="x", order=[0, 1, 0], length=8)})
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["scenario_id"] == "test-mini"
    assert saved["solutions"]["x"]["length"] == 8
    assert "steps" not in saved["solutions"]["x"]


def test_les_scenarios_dexemple_du_projet_sont_lisibles():
    repo = ScenarioRepository()
    assert {"niveau1", "niveau2"} <= set(repo.list_ids())
    for scenario_id in repo.list_ids():
        scenario = repo.get_scenario(scenario_id)
        assert len(repo.get_distances(scenario_id).matrix) == len(scenario.students) + 1
