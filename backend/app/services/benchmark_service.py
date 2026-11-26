"""Couche SERVICES : comparaison des algorithmes sur des quartiers aléatoires.

Pour chaque taille (nombre d'élèves) et chaque graine, on génère un quartier,
on calcule ses distances par BFS et par A*, puis on lance tous les algorithmes
TSP applicables. La référence est l'optimum de la force brute quand elle est
possible (≤ 9 élèves), sinon le meilleur trajet trouvé.

Ces chiffres alimentent l'étape « Optimisation et comparaison » du rapport
(python -m app.cli --benchmark → docs/RESULTATS.md).
"""

from __future__ import annotations

from statistics import mean

from app.algorithms import registry
from app.algorithms.pathfinding import distance_matrix
from app.algorithms.scenario_generator import generate_scenario

DEFAULT_SIZES = (5, 7, 9, 12, 15, 20)
DEFAULT_SEEDS = tuple(range(5))


def grid_size(n_students: int) -> int:
    """Taille de grille proportionnée au nombre d'élèves."""
    return max(10, n_students + 4)


def run_benchmark(sizes=DEFAULT_SIZES, seeds=DEFAULT_SEEDS) -> dict:
    """Renvoie {"tsp": [...], "pathfinding": [...]} : une ligne par (taille, algorithme)."""
    tsp_rows, path_rows = [], []
    for n in sizes:
        runs: dict[str, list[dict]] = {name: [] for name in registry.SOLVERS}
        bfs_explored, astar_explored, same = [], [], True
        for seed in seeds:
            scenario = generate_scenario(n, grid_size(n), seed)
            by_astar, by_bfs = distance_matrix(scenario, "astar"), distance_matrix(scenario, "bfs")
            same = same and by_astar["matrix"] == by_bfs["matrix"]
            bfs_explored.append(by_bfs["explored"])
            astar_explored.append(by_astar["explored"])
            D = by_astar["matrix"]

            results = {
                name: registry.solve(name, D, record_steps=False)
                for name in registry.SOLVERS if registry.can_solve(name, n)
            }
            reference = min(s.length for s in results.values())
            for name, s in results.items():
                runs[name].append({"gap": 100 * (s.length / reference - 1), "time_ms": s.time_ms, "explored": s.explored})

        exact_reference = registry.can_solve("force_brute", n)
        for name, items in runs.items():
            if not items:
                continue
            tsp_rows.append({
                "n_students": n,
                "algorithm": name,
                "label": registry.LABELS[name],
                "reference": "optimum" if exact_reference else "meilleur trouvé",
                "mean_gap": round(mean(i["gap"] for i in items), 2),
                "max_gap": round(max(i["gap"] for i in items), 2),
                "best_count": sum(i["gap"] < 1e-9 for i in items),
                "runs": len(items),
                "mean_time_ms": round(mean(i["time_ms"] for i in items), 3),
                "mean_explored": round(mean(i["explored"] for i in items)),
            })
        path_rows.append({
            "n_students": n,
            "grid": grid_size(n),
            "pairs": (n + 1) * n // 2,
            "bfs_explored": round(mean(bfs_explored)),
            "astar_explored": round(mean(astar_explored)),
            "same_distances": same,
        })
    return {"tsp": tsp_rows, "pathfinding": path_rows, "seeds": len(seeds)}
