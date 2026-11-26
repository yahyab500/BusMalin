import pytest

from app.repositories.scenario_repository import ScenarioNotFoundError
from app.repositories.score_repository import ScoreRepository
from app.services.game_service import GameService, stars_for
from app.services.solver_service import SolverService


@pytest.fixture
def game(tmp_path):
    return GameService(SolverService(), ScoreRepository(tmp_path / "test.db"))


def test_etoiles():
    assert [stars_for(s) for s in (120, 100, 95, 90, 80, 75, 74)] == [3, 3, 2, 2, 1, 1, 0]


def test_trajet_optimal_100_points(game):
    best = SolverService().reference("niveau1")
    result = game.evaluate("niveau1", best.order)
    assert result["score"] == 100 and result["stars"] == 3 and result["ai_exact"]
    assert "plus court possible" in result["message"]


def test_trajet_moins_bon(game):
    result = game.evaluate("niveau1", [0, 1, 2, 3, 4, 5, 0])
    assert result["player_length"] > result["ai_length"] == 36
    assert result["score"] == round(100 * 36 / result["player_length"])
    assert result["difference"] == result["player_length"] - 36


@pytest.mark.parametrize("order", [[0, 1, 2, 0], [0, 1, 1, 2, 3, 4, 0], [1, 2, 3, 4, 5, 0, 1], [0, 1, 2, 3, 4, 9, 0]])
def test_trajet_invalide(game, order):
    with pytest.raises(ValueError, match="Trajet invalide"):
        game.evaluate("niveau1", order)


def test_enregistre_le_score_recalcule_par_le_serveur(game):
    best = SolverService().reference("niveau1").order
    saved = game.save_score("niveau1", "  Yahya   B ", best)
    assert saved["rank"] == 1
    assert saved["score"]["pseudo"] == "Yahya B" and saved["score"]["score"] == 100
    assert game.leaderboard("niveau1")[0]["pseudo"] == "Yahya B"


@pytest.mark.parametrize("pseudo", ["", "a", "x" * 21, "<script>", "Yahya!"])
def test_pseudo_invalide(game, pseudo):
    with pytest.raises(ValueError, match="Pseudo invalide"):
        game.save_score("niveau1", pseudo, [0, 1, 2, 3, 4, 5, 0])


def test_classement_dun_niveau_inconnu(game):
    with pytest.raises(ScenarioNotFoundError):
        game.leaderboard("niveau99")


def test_grand_niveau_reference_heuristique(game):
    result = game.evaluate("niveau4", [0, *range(1, 19), 0])
    assert not result["ai_exact"] and result["ai_algorithm"] != "force_brute"
