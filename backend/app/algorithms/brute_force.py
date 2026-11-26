"""Force brute (recherche exhaustive) — porteur : Yahya Boujabit.

Principe : parcourir tout l'arbre de recherche, c'est-à-dire essayer tous les
ordres de passage possibles, et garder le plus court. L'école étant fixée au
départ et à l'arrivée, il y a N! ordres possibles pour N élèves.

Complexité : O(N! × N). C'est la seule méthode de ce projet qui garantit
l'optimum, mais elle explose : 9 élèves = 362 880 trajets, 12 élèves =
479 millions, 20 élèves ≈ 2,4 × 10^18. On la limite donc à MAX_STUDENTS élèves.

Rôle dans le jeu : donner la solution exacte des petits niveaux et servir de
référence pour mesurer l'écart des heuristiques (plus proche voisin, 2-opt,
recuit simulé).

Optimisation possible (étape « Optimisation et comparaison ») : si les distances
sont symétriques (D[i][j] == D[j][i], ce qui est le cas sur la grille), un trajet
et son trajet inverse ont la même longueur. Avec ``exploit_symmetry=True`` on
n'évalue qu'un trajet sur deux : deux fois moins de calculs, même résultat.

Petite accélération toujours active : pendant le calcul de la longueur d'un
trajet, on s'arrête dès qu'elle dépasse le meilleur trajet déjà trouvé. On teste
toujours tous les ordres, mais certains sont abandonnés plus tôt.
"""

from __future__ import annotations

import time
from itertools import permutations

from app.domain.models import SCHOOL, Solution, Step

from .tour import MatrixLike, n_students, validate_matrix

NAME = "force_brute"
MAX_STUDENTS = 9


def is_symmetric(D: MatrixLike) -> bool:
    return all(D[i][j] == D[j][i] for i in range(len(D)) for j in range(i + 1, len(D)))


def brute_force(
    D: MatrixLike,
    exploit_symmetry: bool = False,
    max_students: int = MAX_STUDENTS,
    record_steps: bool = True,
) -> Solution:
    """Renvoie le trajet le plus court en testant tous les ordres de passage.

    Lève ValueError si le nombre d'élèves dépasse ``max_students`` (le calcul
    prendrait trop de temps) ou si ``exploit_symmetry`` est demandé sur une
    matrice non symétrique.
    """
    validate_matrix(D)
    n = n_students(D)
    if n > max_students:
        raise ValueError(
            f"Force brute refusée : {n} élèves, soit plus de {max_students}. "
            "Le nombre de trajets à tester est trop grand ; utilisez une heuristique."
        )
    if exploit_symmetry and not is_symmetric(D):
        raise ValueError("exploit_symmetry exige une matrice de distances symétrique.")

    start = time.perf_counter()
    best_order = [SCHOOL] + list(range(1, n + 1)) + [SCHOOL]
    best_length = float("inf")
    explored = 0
    steps: list[Step] = []

    for perm in permutations(range(1, n + 1)):
        # Avec la symétrie, on ne garde que l'un des deux sens de parcours
        if exploit_symmetry and n >= 2 and perm[0] > perm[-1]:
            continue
        explored += 1

        length = D[SCHOOL][perm[0]] + D[perm[-1]][SCHOOL] if n else 0
        for a, b in zip(perm, perm[1:]):
            length += D[a][b]
            if length >= best_length:      # déjà plus long que le meilleur : inutile de continuer
                break
        else:
            if length < best_length:
                best_length = length
                best_order = [SCHOOL, *perm, SCHOOL]
                if record_steps:
                    steps.append(Step(order=list(best_order), length=length,
                                      note=f"Nouveau meilleur trajet après {explored} essais"))

    return Solution(
        algorithm=NAME,
        order=best_order,
        length=best_length,
        exact=True,
        explored=explored,
        time_ms=(time.perf_counter() - start) * 1000,
        steps=steps,
    )
