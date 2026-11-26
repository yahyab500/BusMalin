"""Mode Équitable : le temps passé à bord par chaque élève — porteur : Sdaq Rayane.

Le trajet le plus court n'est pas forcément le plus juste : le premier élève
récupéré reste à bord pendant presque toute la tournée. Ce module mesure le
« temps à bord » de chaque élève (distance parcourue entre sa maison et l'école)
et choisit le sens de parcours le plus équitable.

Une tournée peut être faite dans les deux sens (0 → 3 → 1 → 2 → 0 ou
0 → 2 → 1 → 3 → 0) : sur la grille, la longueur totale est identique, mais
les élèves ne restent pas aussi longtemps à bord. Le mode Équitable garde le
sens où le temps à bord MOYEN est le plus faible (en cas d'égalité, celui où le
temps le plus long est le plus faible).
"""

from __future__ import annotations

from app.domain.models import SCHOOL, Matrix

from .tour import tour_length


def ride_times(order: list[int], D: Matrix) -> dict[int, float]:
    """Temps à bord de chaque élève : distance de sa maison jusqu'au retour à l'école."""
    times: dict[int, float] = {}
    remaining = 0.0
    # On remonte le trajet depuis la fin : chaque élève voyage sur tout ce qui suit sa maison
    for a, b in reversed(list(zip(order, order[1:]))):
        remaining += D[a][b]
        if a != SCHOOL:
            times[a] = remaining
    return times


def fairness_report(order: list[int], D: Matrix) -> dict:
    """Résumé : temps à bord moyen et maximal, et élève qui reste le plus longtemps."""
    times = ride_times(order, D)
    if not times:
        return {"mean": 0, "max": 0, "longest_student": None, "times": {}}
    longest = max(times, key=lambda s: (times[s], -s))
    return {
        "mean": round(sum(times.values()) / len(times), 2),
        "max": times[longest],
        "longest_student": longest,
        "times": times,
    }


def fairest_direction(order: list[int], D: Matrix) -> list[int]:
    """Renvoie le trajet dans le sens le plus équitable (même longueur sur une grille)."""
    reverse = order[::-1]
    if tour_length(reverse, D) > tour_length(order, D):   # matrice non symétrique : on ne rallonge jamais
        return list(order)

    def key(o: list[int]) -> tuple[float, float]:
        report = fairness_report(o, D)
        return report["mean"], report["max"]

    return reverse if key(reverse) < key(order) else list(order)
