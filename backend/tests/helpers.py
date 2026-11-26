"""Outils partagés par les tests : génération de matrices de distances aléatoires."""

import math
import random


def random_points_matrix(n_students: int, seed: int) -> list[list[float]]:
    """Matrice de distances euclidiennes entre l'école et n élèves placés au hasard."""
    rng = random.Random(seed)
    points = [(rng.uniform(0, 100), rng.uniform(0, 100)) for _ in range(n_students + 1)]
    return [[math.dist(p, q) for q in points] for p in points]


def line_matrix(positions: list[float]) -> list[list[float]]:
    """Matrice pour des points alignés sur une droite (positions[0] = l'école)."""
    return [[abs(a - b) for b in positions] for a in positions]
