"""Registre des solveurs TSP : un nom → une fonction.

L'API (route /solve) et le notebook d'évaluation utilisent ce registre pour
appeler un algorithme par son nom. Chaque membre ajoute ici son solveur
(par exemple "two_opt" et "recuit_simule" pour Sdaq). Toute fonction ajoutée doit
prendre la matrice de distances en premier argument et renvoyer une Solution.
"""

from __future__ import annotations

from typing import Callable

from app.domain.models import Solution

from .tour import MatrixLike
from .brute_force import brute_force
from .nearest_neighbor import nearest_neighbor

SOLVERS: dict[str, Callable[..., Solution]] = {
    "plus_proche_voisin": nearest_neighbor,
    "force_brute": brute_force,
}

LABELS = {
    "plus_proche_voisin": "Plus proche voisin",
    "force_brute": "Force brute",
}


def solve(algorithm: str, D: MatrixLike, **options) -> Solution:
    """Lance l'algorithme ``algorithm`` sur la matrice ``D``."""
    try:
        solver = SOLVERS[algorithm]
    except KeyError:
        known = ", ".join(sorted(SOLVERS))
        raise ValueError(f"Algorithme inconnu : {algorithm!r}. Algorithmes disponibles : {known}.") from None
    return solver(D, **options)
