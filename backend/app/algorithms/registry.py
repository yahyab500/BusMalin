"""Registre des algorithmes TSP : un nom → une fonction.

La couche services utilise ce registre pour lancer un algorithme à partir de
son nom (celui envoyé par l'interface). Pour ajouter un algorithme : une
ligne dans SOLVERS et une dans LABELS.

Règle : toute fonction ajoutée prend la matrice de distances en premier
argument et renvoie une Solution (app/domain/models.py).
"""

from __future__ import annotations

from typing import Callable

from app.domain.models import Matrix, Solution

from .brute_force import MAX_STUDENTS, brute_force
from .nearest_neighbor import nearest_neighbor
from .simulated_annealing import simulated_annealing
from .two_opt import two_opt

# Ordre d'affichage : du plus simple au plus garanti
SOLVERS: dict[str, Callable[..., Solution]] = {
    "plus_proche_voisin": nearest_neighbor,
    "two_opt": two_opt,
    "recuit_simule": simulated_annealing,
    "force_brute": brute_force,
}

LABELS = {
    "plus_proche_voisin": "Plus proche voisin",
    "two_opt": "2-opt",
    "recuit_simule": "Recuit simulé",
    "force_brute": "Force brute",
}

# Nombre maximal d'élèves accepté par un algorithme (absent = pas de limite)
MAX_STUDENTS_BY_ALGORITHM = {
    "force_brute": MAX_STUDENTS,
}


def can_solve(algorithm: str, n_students: int) -> bool:
    """Vrai si l'algorithme accepte un scénario de n_students élèves en temps raisonnable."""
    limit = MAX_STUDENTS_BY_ALGORITHM.get(algorithm)
    return limit is None or n_students <= limit


def solve(algorithm: str, D: Matrix, **options) -> Solution:
    """Lance l'algorithme ``algorithm`` sur la matrice ``D``."""
    try:
        solver = SOLVERS[algorithm]
    except KeyError:
        known = ", ".join(sorted(SOLVERS))
        raise ValueError(f"Algorithme inconnu : {algorithm!r}. Algorithmes disponibles : {known}.") from None
    return solver(D, **options)
