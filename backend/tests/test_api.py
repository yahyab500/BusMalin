import pytest
from fastapi.testclient import TestClient

from app.api.main import create_app
from app.repositories.score_repository import ScoreRepository
from app.services.game_service import GameService
from app.services.solver_service import SolverService


@pytest.fixture
def client(tmp_path):
    solver = SolverService()
    game = GameService(solver, ScoreRepository(tmp_path / "test.db"))
    return TestClient(create_app(solver=solver, game=game, frontend_dist=None))


def test_sante(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_niveaux(client):
    levels = client.get("/api/levels").json()
    assert [lv["id"] for lv in levels][:2] == ["niveau1", "niveau2"]
    level = client.get("/api/levels/niveau1").json()
    assert level["scenario"]["size"] == 10 and len(level["distances"]["paths"]) == 6


def test_niveau_introuvable(client):
    response = client.get("/api/levels/niveau99")
    assert response.status_code == 404 and "introuvable" in response.json()["detail"]


def test_solutions_en_direct(client):
    solutions = client.get("/api/levels/niveau1/solutions").json()
    assert set(solutions) == {"plus_proche_voisin", "two_opt", "recuit_simule", "force_brute"}
    assert solutions["force_brute"]["length"] == 36 and solutions["force_brute"]["label"] == "Force brute"
    assert "steps" not in solutions["force_brute"] and "max" in solutions["force_brute"]["fairness"]


def test_solutions_mode_equitable(client):
    normal = client.get("/api/levels/niveau2/solutions").json()
    fair = client.get("/api/levels/niveau2/solutions?fair=true").json()
    for name in normal:
        assert fair[name]["length"] == normal[name]["length"]
        assert fair[name]["fairness"]["mean"] <= normal[name]["fairness"]["mean"]


def test_grand_niveau_sans_force_brute(client):
    assert "force_brute" not in client.get("/api/levels/niveau4/solutions").json()


def test_resoudre_avec_un_algorithme(client):
    response = client.post("/api/solve", json={"scenario_id": "niveau1", "algorithm": "two_opt"})
    assert response.status_code == 200
    body = response.json()
    assert body["algorithm"] == "two_opt" and body["steps"] and body["order"][0] == 0


def test_algorithme_inconnu(client):
    response = client.post("/api/solve", json={"scenario_id": "niveau1", "algorithm": "magie"})
    assert response.status_code == 400 and "Algorithme inconnu" in response.json()["detail"]


def test_force_brute_refusee_au_dela_de_9_eleves(client):
    response = client.post("/api/solve", json={"scenario_id": "niveau3", "algorithm": "force_brute"})
    assert response.status_code == 400 and "Force brute refusée" in response.json()["detail"]


def test_evaluer_un_trajet(client):
    best = client.get("/api/levels/niveau1/solutions").json()["force_brute"]["order"]
    result = client.post("/api/evaluate", json={"scenario_id": "niveau1", "order": best}).json()
    assert result["score"] == 100 and result["stars"] == 3


def test_trajet_invalide(client):
    response = client.post("/api/evaluate", json={"scenario_id": "niveau1", "order": [0, 1, 0]})
    assert response.status_code == 400


def test_format_invalide(client):
    response = client.post("/api/evaluate", json={"scenario_id": "niveau1", "order": "0,1,0"})
    assert response.status_code == 422


def test_score_puis_classement(client):
    order = [0, 1, 2, 3, 4, 5, 0]
    saved = client.post("/api/scores", json={"scenario_id": "niveau1", "pseudo": "Yahya", "order": order})
    assert saved.status_code == 201 and saved.json()["rank"] == 1
    board = client.get("/api/leaderboard", params={"scenario_id": "niveau1"}).json()
    assert board[0]["pseudo"] == "Yahya" and board[0]["score"] == saved.json()["score"]["score"]


def test_pseudo_refuse(client):
    response = client.post("/api/scores", json={"scenario_id": "niveau1", "pseudo": "<b>", "order": [0, 1, 2, 3, 4, 5, 0]})
    assert response.status_code == 400


def test_comparaison_bfs_astar(client):
    body = client.get("/api/levels/niveau2/pathfinding").json()
    assert body["same_distances"] and body["astar_explored"] < body["bfs_explored"]


def test_liste_des_algorithmes(client):
    assert client.get("/api/algorithms").json()[3] == {"name": "force_brute", "label": "Force brute", "max_students": 9}
