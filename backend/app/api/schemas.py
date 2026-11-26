"""Formats des requêtes reçues par l'API.

Pydantic vérifie automatiquement les types : si l'interface envoie un texte à la
place d'une liste de nombres, FastAPI répond 422 avec une explication, sans que
nos services soient appelés.
"""

from pydantic import BaseModel, Field


class SolveRequest(BaseModel):
    scenario_id: str = Field(examples=["niveau1"])
    algorithm: str = Field(examples=["two_opt"])
    fair: bool = False                       # mode Équitable : sens de parcours le plus juste


class EvaluateRequest(BaseModel):
    scenario_id: str = Field(examples=["niveau1"])
    order: list[int] = Field(examples=[[0, 1, 3, 4, 2, 5, 0]], max_length=200)


class ScoreRequest(EvaluateRequest):
    pseudo: str = Field(examples=["Yahya"], max_length=40)
