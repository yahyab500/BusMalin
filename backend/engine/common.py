"""Socle commun à tous les solveurs TSP.

Version minimale écrite par Yahya pour pouvoir tester ses premiers algorithmes.
Sdaq est responsable du socle commun : il peut l'enrichir, à condition de garder
ces signatures (elles sont utilisées par tous les solveurs et par l'API).

Conventions (voir docs/CONTRAT_DONNEES.md) :
- l'indice 0 est l'école, les indices 1..N sont les élèves ;
- un trajet (``order``) commence et finit par l'école : [0, 3, 1, 2, 0].
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass, field
from typing import Sequence

SCHOOL = 0

Matrix = Sequence[Sequence[float]]


@dataclass
class Step:
    """Une étape d'un algorithme, utilisée par l'interface pour l'animation."""

    order: list[int]
    length: float
    note: str = ""


@dataclass
class Solution:
    """Résultat renvoyé par n'importe quel solveur."""

    algorithm: str
    order: list[int]
    length: float
    exact: bool = False          # True si la solution est garantie optimale
    explored: int = 0            # nombre de trajets ou de choix évalués
    time_ms: float = 0.0
    steps: list[Step] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def n_students(D: Matrix) -> int:
    """Nombre d'élèves représentés dans la matrice (sans compter l'école)."""
    return len(D) - 1


def validate_matrix(D: Matrix) -> None:
    """Vérifie que la matrice est utilisable par un solveur, sinon lève ValueError."""
    size = len(D)
    if size == 0:
        raise ValueError("La matrice de distances est vide : il faut au moins l'école.")
    for i, row in enumerate(D):
        if len(row) != size:
            raise ValueError(f"La matrice doit être carrée : la ligne {i} a {len(row)} valeurs au lieu de {size}.")
        for j, value in enumerate(row):
            if value is None or math.isnan(value):
                raise ValueError(f"Distance manquante entre les points {i} et {j}.")
            if math.isinf(value):
                raise ValueError(f"Le point {j} est inaccessible depuis le point {i} : régénérez le scénario.")
            if value < 0:
                raise ValueError(f"Distance négative entre les points {i} et {j}.")
        if row[i] != 0:
            raise ValueError(f"La distance d'un point à lui-même doit être 0 (point {i}).")


def tour_length(order: Sequence[int], D: Matrix) -> float:
    """Longueur totale d'un trajet : somme des distances entre points consécutifs."""
    return sum(D[a][b] for a, b in zip(order, order[1:]))


def is_valid_tour(order: Sequence[int], n: int) -> bool:
    """Vrai si le trajet part de l'école, passe une seule fois par chacun des n élèves et revient."""
    if len(order) != n + 2:
        return False
    if order[0] != SCHOOL or order[-1] != SCHOOL:
        return False
    return sorted(order[1:-1]) == list(range(1, n + 1))
