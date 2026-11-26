"""Outils communs à tous les algorithmes TSP : longueur et validité d'un trajet.

Socle minimal écrit par Yahya ; Sdaq (responsable du socle commun) peut
l'enrichir en gardant ces signatures, utilisées par tous les algorithmes.

Conventions : l'indice 0 est l'école, les indices 1..N sont les élèves ; un
trajet commence et finit par l'école : [0, 3, 1, 2, 0].
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from app.domain.models import SCHOOL, Matrix


def n_students(D: Matrix) -> int:
    """Nombre d'élèves représentés dans la matrice (sans compter l'école)."""
    return len(D) - 1


def validate_matrix(D: Matrix) -> None:
    """Vérifie que la matrice est utilisable par un algorithme, sinon lève ValueError."""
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


def is_symmetric(D: Matrix) -> bool:
    """Vrai si D[i][j] == D[j][i] partout : c'est le cas sur la grille (on peut rouler dans les deux sens)."""
    return all(D[i][j] == D[j][i] for i in range(len(D)) for j in range(i + 1, len(D)))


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
