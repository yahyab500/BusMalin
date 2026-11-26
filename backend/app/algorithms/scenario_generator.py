"""Générateur de quartiers aléatoires — porteuse : Ihssane Fouah.

Un scénario est une grille size × size avec des immeubles (obstacles), une
école et N maisons d'élèves. Même ``seed`` ⇒ même scénario : indispensable pour
comparer les algorithmes et reproduire un bug.

Garantie : toutes les maisons sont accessibles depuis l'école. Plutôt que de
tirer au hasard puis vérifier, on calcule d'abord la zone atteignable depuis
l'école (parcours en largeur) et on ne place les maisons que dans cette zone.
"""

from __future__ import annotations

import random
from collections import deque

from .pathfinding import Cell, neighbors


def reachable_cells(start: Cell, size: int, blocked: set[Cell]) -> set[Cell]:
    """Toutes les cases qu'on peut atteindre depuis ``start`` (parcours en largeur)."""
    seen = {start}
    queue = deque([start])
    while queue:
        for nxt in neighbors(queue.popleft(), size, blocked):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return seen


def generate_scenario(
    n_students: int,
    size: int,
    seed: int,
    obstacle_ratio: float = 0.18,
    scenario_id: str | None = None,
    level: int | None = None,
    label: str | None = None,
) -> dict:
    """Crée un scénario au format de docs/CONTRAT_DONNEES.md.

    Lève ValueError si la grille est trop petite pour placer tous les élèves.
    """
    if n_students < 1:
        raise ValueError("Il faut au moins un élève.")
    if size < 2:
        raise ValueError("La grille doit mesurer au moins 2 × 2 cases.")
    if not 0 <= obstacle_ratio < 0.5:
        raise ValueError("La proportion d'immeubles doit être comprise entre 0 et 0,5.")

    rng = random.Random(seed)
    all_cells = [(x, y) for y in range(size) for x in range(size)]
    school = rng.choice(all_cells)

    # Immeubles : jamais sur l'école ni juste à côté (le bus doit pouvoir sortir)
    around_school = {school, *neighbors(school, size, set())}
    candidates = [c for c in all_cells if c not in around_school]
    blocked = set(rng.sample(candidates, int(obstacle_ratio * size * size)))

    # Maisons : uniquement dans la zone atteignable depuis l'école
    free = sorted(reachable_cells(school, size, blocked) - {school})
    if len(free) < n_students:
        raise ValueError(f"Grille trop petite : {len(free)} cases libres pour {n_students} élèves.")
    homes = rng.sample(free, n_students)

    return {
        "id": scenario_id or f"aleatoire-{n_students}-{size}-{seed}",
        "level": level,
        "label": label or f"{n_students} élèves, grille {size} × {size}",
        "size": size,
        "obstacles": [list(c) for c in sorted(blocked)],
        "school": {"x": school[0], "y": school[1]},
        "students": [{"id": i, "name": f"Élève {i}", "x": x, "y": y} for i, (x, y) in enumerate(homes, start=1)],
        "seed": seed,
    }
