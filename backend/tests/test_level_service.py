import json
import shutil

import pytest

from app.domain.levels import LEVELS
from app.repositories.scenario_repository import DATA_FOLDER, ScenarioNotFoundError, ScenarioRepository
from app.services.level_service import LevelService


def test_liste_des_niveaux_du_projet():
    levels = LevelService().levels()
    assert [lv["id"] for lv in levels] == [lv["id"] for lv in LEVELS]
    assert levels[0] == {"id": "niveau1", "level": 1, "label": "Niveau 1 · Découverte", "n_students": 5, "size": 10}


def test_contenu_dun_niveau():
    data = LevelService().level("niveau1")
    n = len(data["scenario"]["students"]) + 1
    assert len(data["distances"]["matrix"]) == n and len(data["distances"]["paths"]) == n


def test_niveau_inconnu():
    with pytest.raises(ScenarioNotFoundError):
        LevelService().level("niveau99")


def test_generation_cree_les_niveaux_manquants(tmp_path):
    shutil.copy(DATA_FOLDER / "niveau1.json", tmp_path / "niveau1.json")
    service = LevelService(ScenarioRepository(tmp_path))

    report = service.generate()

    assert [r["created"] for r in report] == [False] + [True] * (len(LEVELS) - 1)
    assert [lv["id"] for lv in service.levels()] == [lv["id"] for lv in LEVELS]
    saved = json.loads((tmp_path / "niveau1_distances.json").read_text(encoding="utf-8"))
    assert saved["matrix"] == json.loads((DATA_FOLDER / "niveau1_distances.json").read_text(encoding="utf-8"))["matrix"]


def test_comparaison_bfs_astar():
    result = LevelService().compare_pathfinding("niveau2")
    assert result["same_distances"] and result["pairs"] == 36
    assert result["astar_explored"] < result["bfs_explored"]
