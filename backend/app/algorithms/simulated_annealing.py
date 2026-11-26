"""Recuit simulé (métaheuristique) — porteur : Sdaq Rayane.

Idée : le 2-opt s'arrête au premier « optimum local » : aucun petit changement
n'améliore plus le trajet, même s'il existe bien mieux ailleurs. Le recuit
simulé accepte parfois un trajet PLUS LONG pour sortir de ce piège.

Le nom vient de la métallurgie : on chauffe un métal puis on le refroidit
lentement pour qu'il trouve une structure stable.

Déroulement :
1. partir du trajet du plus proche voisin, avec une « température » T élevée ;
2. à chaque itération, tirer au hasard un mouvement 2-opt (inverser une portion) ;
3. s'il raccourcit le trajet : l'accepter ;
   sinon : l'accepter quand même avec la probabilité exp(−Δ / T) ;
4. refroidir : T ← T × cooling. Quand T est chaud, on explore beaucoup ;
   quand T est froid, on n'accepte presque plus que des améliorations ;
5. garder en mémoire le meilleur trajet rencontré ;
6. finition : appliquer le 2-opt au meilleur trajet, pour qu'il ne reste
   aucun croisement facile à supprimer.

Par défaut, le coefficient de refroidissement est calculé pour que la
température soit divisée par 1 000 entre la première et la dernière itération.

Paramètres : ``seed`` rend le résultat reproductible (même graine ⇒ même trajet).
Complexité : O(iterations) ; aucune garantie d'optimum, mais en pratique très proche.
"""

from __future__ import annotations

import math
import random
import time

from app.domain.models import Matrix, Solution, Step

from .nearest_neighbor import nearest_neighbor
from .tour import is_symmetric, n_students, tour_length, validate_matrix
from .two_opt import reverse_segment, two_opt

NAME = "recuit_simule"


def simulated_annealing(
    D: Matrix,
    seed: int = 42,
    initial_temperature: float | None = None,
    cooling: float | None = None,
    iterations: int | None = None,
    record_steps: bool = True,
) -> Solution:
    """Cherche un trajet court par recuit simulé à partir du trajet du plus proche voisin."""
    validate_matrix(D)
    if cooling is not None and not 0 < cooling < 1:
        raise ValueError("Le coefficient de refroidissement doit être compris entre 0 et 1 (exclus).")
    start = time.perf_counter()

    n = n_students(D)
    order = nearest_neighbor(D, record_steps=False).order
    length = tour_length(order, D)
    best_order, best_length = list(order), length
    steps: list[Step] = [Step(order=list(order), length=length, note="Départ : trajet du plus proche voisin")] if record_steps else []

    if n < 3:   # avec 0, 1 ou 2 élèves, tous les trajets ont la même longueur
        return Solution(NAME, best_order, best_length, explored=0,
                        time_ms=(time.perf_counter() - start) * 1000, steps=steps)

    rng = random.Random(seed)
    symmetric = is_symmetric(D)
    # Température de départ : de l'ordre d'une distance moyenne entre deux points
    temperature = initial_temperature or sum(map(sum, D)) / (len(D) * (len(D) - 1))
    iterations = iterations or 3000 * n
    cooling = cooling or 0.001 ** (1 / iterations)

    for it in range(1, iterations + 1):
        i, k = sorted(rng.sample(range(1, n + 1), 2))      # deux positions d'élèves dans le trajet
        a, b, c, d = order[i - 1], order[i], order[k], order[k + 1]
        if symmetric:
            delta = D[a][c] + D[b][d] - D[a][b] - D[c][d]
        else:
            delta = tour_length(reverse_segment(order, i, k), D) - length

        if delta < 0 or rng.random() < math.exp(-delta / temperature):
            order = reverse_segment(order, i, k)
            length += delta
            if length < best_length - 1e-9:
                best_order, best_length = list(order), length
                if record_steps:
                    steps.append(Step(order=list(best_order), length=best_length,
                                      note=f"Meilleur trajet à l'itération {it} (T = {temperature:.2f})"))
        temperature = max(temperature * cooling, 1e-6)

    polished = two_opt(D, initial_order=best_order, record_steps=False).order
    if tour_length(polished, D) < best_length - 1e-9:
        best_order = polished
        if record_steps:
            steps.append(Step(order=list(best_order), length=tour_length(best_order, D),
                              note="Finition 2-opt du meilleur trajet"))

    return Solution(
        algorithm=NAME,
        order=best_order,
        length=tour_length(best_order, D),
        exact=False,
        explored=iterations,
        time_ms=(time.perf_counter() - start) * 1000,
        steps=steps,
    )
