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
