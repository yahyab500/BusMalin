"""Algorithme du plus proche voisin (glouton) — porteur : Yahya Boujabit.

Principe : depuis la position actuelle du bus, aller toujours chez l'élève non
encore récupéré le plus proche, puis revenir à l'école une fois tout le monde à bord.

Complexité : O(N²) — à chaque étape on regarde tous les élèves restants.

Rôle dans le jeu : donner une solution quasi instantanée, mais pas forcément la
meilleure. Elle sert de point de départ au 2-opt et au recuit simulé (Sdaq).

Limite (à expliquer à l'oral) : choisir le plus proche « maintenant » ne garantit
pas le trajet le plus court « au total ». Les derniers élèves restants sont souvent
loin les uns des autres et loin de l'école, ce qui rend la fin du trajet coûteuse.
"""

from __future__ import annotations

import time

from app.domain.models import SCHOOL, Solution, Step

from .tour import MatrixLike, n_students, validate_matrix

NAME = "plus_proche_voisin"


def nearest_neighbor(D: MatrixLike, record_steps: bool = True) -> Solution:
    """Construit un trajet avec la règle du plus proche voisin.

    En cas d'égalité de distance, on choisit l'élève de plus petit numéro :
    le résultat est ainsi toujours le même pour un même scénario.
    """
    validate_matrix(D)
    start = time.perf_counter()

    n = n_students(D)
    order = [SCHOOL]
    remaining = set(range(1, n + 1))
    length = 0.0
    explored = 0                       # nombre de distances comparées
    steps: list[Step] = []

    while remaining:
        current = order[-1]
        # min() sur (distance, numéro) : départage les égalités par le plus petit numéro
        nxt = min(remaining, key=lambda s: (D[current][s], s))
        explored += len(remaining)

        length += D[current][nxt]
        order.append(nxt)
        remaining.remove(nxt)
        if record_steps:
            steps.append(Step(order=list(order), length=length,
                              note=f"Élève {nxt} récupéré (+{D[current][nxt]:g})"))

    # Retour à l'école
    length += D[order[-1]][SCHOOL]
    order.append(SCHOOL)
    if record_steps:
        steps.append(Step(order=list(order), length=length, note="Retour à l'école"))

    return Solution(
        algorithm=NAME,
        order=order,
        length=length,
        exact=False,
        explored=explored,
        time_ms=(time.perf_counter() - start) * 1000,
        steps=steps,
    )
