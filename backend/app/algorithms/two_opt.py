"""Amélioration locale 2-opt — porteur : Sdaq Rayane.

Principe : partir d'un trajet existant (celui du plus proche voisin) et
supprimer ses « croisements ». Un mouvement 2-opt retire deux tronçons
(a → b) et (c → d) du trajet et les remplace par (a → c) et (b → d), ce qui
revient à parcourir à l'envers toute la portion b … c :

    avant : 0 → a → b → … → c → d → … → 0
    après : 0 → a → c → … → b → d → … → 0

On garde le mouvement s'il raccourcit le trajet, et on recommence jusqu'à ce
qu'aucun mouvement n'améliore plus rien : le trajet est alors un « optimum local ».

Optimisation : sur une grille, les distances sont symétriques ; la longueur de la
portion inversée ne change donc pas, et le gain se calcule avec 4 distances
seulement : (D[a][c] + D[b][d]) − (D[a][b] + D[c][d]). Pas besoin de recalculer
tout le trajet.

Complexité : O(N²) mouvements testés par passage ; en pratique quelques passages.
Limite : un optimum local n'est pas forcément l'optimum global.
"""

from __future__ import annotations

import time

from app.domain.models import Matrix, Solution, Step

from .nearest_neighbor import nearest_neighbor
from .tour import is_symmetric, tour_length, validate_matrix

NAME = "two_opt"


def reverse_segment(order: list[int], i: int, k: int) -> list[int]:
    """Copie du trajet où la portion order[i..k] (incluse) est parcourue à l'envers."""
    return order[:i] + order[i:k + 1][::-1] + order[k + 1:]


def two_opt(D: Matrix, initial_order: list[int] | None = None, record_steps: bool = True) -> Solution:
    """Améliore ``initial_order`` (par défaut le trajet du plus proche voisin) par des mouvements 2-opt."""
    validate_matrix(D)
    start = time.perf_counter()

    order = list(initial_order) if initial_order else nearest_neighbor(D, record_steps=False).order
    length = tour_length(order, D)
    symmetric = is_symmetric(D)
    explored = 0
    steps: list[Step] = [Step(order=list(order), length=length, note="Départ : trajet du plus proche voisin")] if record_steps else []

    improved = True
    while improved:
        improved = False
        # order[0] et order[-1] sont l'école : on ne retourne que les positions 1 .. len-2
        for i in range(1, len(order) - 2):
            for k in range(i + 1, len(order) - 1):
                explored += 1
                a, b, c, d = order[i - 1], order[i], order[k], order[k + 1]
                if symmetric:
                    delta = D[a][c] + D[b][d] - D[a][b] - D[c][d]
                else:
                    delta = tour_length(reverse_segment(order, i, k), D) - length
                if delta < -1e-9:
                    order = reverse_segment(order, i, k)
                    length += delta
                    improved = True
                    if record_steps:
                        steps.append(Step(order=list(order), length=length,
                                          note=f"Portion {b} … {c} inversée ({delta:+g})"))

    return Solution(
        algorithm=NAME,
        order=order,
        length=tour_length(order, D),     # recalcul exact, sans erreurs d'arrondi accumulées
        exact=False,
        explored=explored,
        time_ms=(time.perf_counter() - start) * 1000,
        steps=steps,
    )
