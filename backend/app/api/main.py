"""Couche PRÉSENTATION : l'API web (FastAPI) utilisée par l'interface React.

Chaque route reçoit une requête HTTP, appelle UN service et renvoie du JSON :
aucune règle du jeu, aucun algorithme et aucun accès aux fichiers ici.

Lancer en développement (depuis backend/) :
    uvicorn app.api.main:app --reload
puis ouvrir http://localhost:8000/docs pour essayer chaque route dans le navigateur.

Si le front-end a été construit (frontend/dist), l'API le sert aussi : une seule
adresse pour tout le jeu, ce qui simplifie le déploiement.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.repositories.scenario_repository import ScenarioNotFoundError
from app.services.game_service import GameService
from app.services.level_service import LevelService
from app.services.solver_service import SolverService

from .schemas import EvaluateRequest, ScoreRequest, SolveRequest

FRONTEND_DIST = Path(__file__).resolve().parents[3] / "frontend" / "dist"


def solution_payload(solver: SolverService, scenario_id: str, solution, with_steps: bool = True) -> dict:
    """Solution en JSON, avec son libellé et le temps passé à bord par les élèves."""
    data = solution.to_dict()
    if not with_steps:
        data.pop("steps")
    data["label"] = solver.label(solution.algorithm)
    data["fairness"] = solver.fairness(scenario_id, solution.order)
    return data


def create_app(
    solver: SolverService | None = None,
    levels: LevelService | None = None,
    game: GameService | None = None,
    frontend_dist: Path | None = FRONTEND_DIST,
) -> FastAPI:
    """Fabrique l'application. Les tests passent leurs propres services (base de données temporaire)."""
    solver = solver or SolverService()
    levels = levels or LevelService(solver.repository)
    game = game or GameService(solver)

    app = FastAPI(title="BusMalin API", version="1.0.0",
                  description="Le jeu d'optimisation du ramassage scolaire (TSP).")

    # Erreurs connues → réponses claires pour l'interface
    @app.exception_handler(ScenarioNotFoundError)
    async def not_found(_: Request, exc: ScenarioNotFoundError):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(ValueError)
    async def bad_request(_: Request, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/levels")
    def list_levels():
        return levels.levels()

    @app.get("/api/levels/{scenario_id}")
    def get_level(scenario_id: str):
        return levels.level(scenario_id)

    @app.get("/api/levels/{scenario_id}/solutions")
    def level_solutions(scenario_id: str, fair: bool = False):
        """Tous les algorithmes applicables, lancés en direct sur ce niveau."""
        results = solver.compare(scenario_id, record_steps=False)
        if fair:
            results = {name: solver.make_fair(scenario_id, s) for name, s in results.items()}
        return {name: solution_payload(solver, scenario_id, s, with_steps=False) for name, s in results.items()}

    @app.get("/api/levels/{scenario_id}/pathfinding")
    def level_pathfinding(scenario_id: str):
        return levels.compare_pathfinding(scenario_id)

    @app.get("/api/algorithms")
    def list_algorithms():
        return solver.algorithms()

    @app.post("/api/solve")
    def solve(request: SolveRequest):
        solution = solver.solve(request.scenario_id, request.algorithm)
        if request.fair:
            solution = solver.make_fair(request.scenario_id, solution)
        return solution_payload(solver, request.scenario_id, solution)

    @app.post("/api/evaluate")
    def evaluate(request: EvaluateRequest):
        return game.evaluate(request.scenario_id, request.order)

    @app.post("/api/scores", status_code=201)
    def save_score(request: ScoreRequest):
        return game.save_score(request.scenario_id, request.pseudo, request.order)

    @app.get("/api/leaderboard")
    def leaderboard(scenario_id: str, limit: int = Query(10, ge=1, le=50)):
        return game.leaderboard(scenario_id, limit)

    # Le jeu lui-même (fichiers construits par « npm run build »), servi à la racine
    if frontend_dist and frontend_dist.is_dir():
        app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")

    return app


app = create_app()
