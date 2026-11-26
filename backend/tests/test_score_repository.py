from app.domain.models import Score
from app.repositories.score_repository import ScoreRepository


def make(pseudo, score, scenario="niveau1"):
    return Score(pseudo=pseudo, scenario_id=scenario, score=score, stars=1, player_length=40, ai_length=36)


def test_enregistre_et_classe(tmp_path):
    repo = ScoreRepository(tmp_path / "test.db")
    first = repo.add(make("Ihssane", 90))
    repo.add(make("Sdaq", 100))
    repo.add(make("Yahya", 90))
    repo.add(make("Autre niveau", 100, scenario="niveau2"))

    assert first.id is not None and first.created_at
    assert [s.pseudo for s in repo.top("niveau1")] == ["Sdaq", "Ihssane", "Yahya"]   # à égalité : le premier arrivé
    assert repo.rank(first) == 2
    assert len(repo.top("niveau1", limit=1)) == 1


def test_les_donnees_restent_apres_reouverture(tmp_path):
    ScoreRepository(tmp_path / "test.db").add(make("Yahya", 80))
    assert ScoreRepository(tmp_path / "test.db").top("niveau1")[0].pseudo == "Yahya"


def test_pseudo_dangereux_enregistre_tel_quel(tmp_path):
    repo = ScoreRepository(tmp_path / "test.db")
    repo.add(make("x'); DROP TABLE scores; --", 50))
    assert repo.top("niveau1")[0].pseudo == "x'); DROP TABLE scores; --"
