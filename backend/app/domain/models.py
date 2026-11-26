"""Couche DOMAIN : les objets partagés par toutes les couches.

N'importe aucune autre couche. Le format JSON correspondant est décrit dans
docs/CONTRAT_DONNEES.md.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass, field

SCHOOL = 0  # l'indice 0 est toujours l'école ; les élèves ont les indices 1..N

Matrix = Sequence[Sequence[float]]  # D[i][j] = distance du point i au point j


@dataclass
class Step:
    """Une étape d'un algorithme, utilisée par l'interface pour l'animation."""

    order: list[int]
    length: float
    note: str = ""


@dataclass
class Solution:
    """Résultat renvoyé par n'importe quel algorithme TSP."""

    algorithm: str
    order: list[int]             # commence et finit par l'école, ex. [0, 3, 1, 2, 0]
    length: float
    exact: bool = False          # True si la solution est garantie optimale
    explored: int = 0            # nombre de trajets ou de choix évalués
    time_ms: float = 0.0
    steps: list[Step] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Score:
    """Une partie enregistrée dans le classement."""

    pseudo: str
    scenario_id: str
    score: int                   # 100 × distance de l'IA / distance du joueur (100 = aussi bien que l'IA)
    stars: int                   # 0 à 3 étoiles
    player_length: float
    ai_length: float
    created_at: str = ""         # date ISO, remplie par le repository
    id: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)
