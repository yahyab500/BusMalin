import json

import pytest

from app.domain.models import Solution
from app.repositories.scenario_repository import ScenarioNotFoundError, ScenarioRepository


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "mini.json").write_text(json.dumps({"id": "test-mini", "size": 3}), encoding="utf-8")
    (tmp_path / "mini_distances.json").write_text(json.dumps({"matrix": [[0, 4], [4, 0]]}), encoding="utf-8")
    return ScenarioRepository(tmp_path)


def test_liste_les_scenarios_sans_les_fichiers_annexes(repo):
    assert repo.list_ids() == ["mini"]


def test_lit_le_scenario_et_la_matrice(repo):
    assert repo.get_scenario("mini")["id"] == "test-mini"
    assert repo.get_matrix("mini") == [[0, 4], [4, 0]]


def test_scenario_introuvable(repo):
    with pytest.raises(ScenarioNotFoundError):
        repo.get_scenario("niveau99")


def test_enregistre_les_solutions_sans_les_etapes(repo):
    path = repo.save_solutions("mini", {"x": Solution(algorithm="x", order=[0, 1, 0], length=8)})
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["scenario_id"] == "test-mini"
    assert saved["solutions"]["x"]["length"] == 8
    assert "steps" not in saved["solutions"]["x"]


@pytest.mark.parametrize("bad_id", ["../niveau1", "..\\niveau1", "niveau1/../../x", ""])
def test_identifiant_dangereux_refuse(repo, bad_id):
    with pytest.raises(ScenarioNotFoundError):
        repo.get_scenario(bad_id)
    assert not repo.exists(bad_id)
