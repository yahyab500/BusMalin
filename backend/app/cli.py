"""Couche PRÉSENTATION : la ligne de commande. Elle affiche et laisse le travail au service.

Usage (depuis le dossier backend/) :

    python -m app.cli               # compare les algorithmes sur niveau2
    python -m app.cli niveau1
    python -m app.cli --generate    # crée les niveaux manquants et recalcule les distances par A*
    python -m app.cli --export      # recalcule data/scenarios/<id>_solutions.json
    python -m app.cli --benchmark   # compare les algorithmes sur des quartiers aléatoires → docs/RESULTATS.md

Les solutions exportées servent de trace pour le rapport ; l'interface, elle,
demande les solutions en direct à l'API.
"""

from __future__ import annotations

import sys
from datetime import date
from pathlib import Path

from app.services.benchmark_service import run_benchmark
from app.services.level_service import LevelService
from app.services.solver_service import SolverService


def compare(service: SolverService, scenario_id: str) -> int:
    scenario = service.repository.get_scenario(scenario_id)
    results = service.compare(scenario_id, record_steps=False)

    size = scenario["size"]
    print(f"Scénario {scenario['id']} : {len(scenario['students'])} élèves, grille {size} × {size}\n")
    best = min(s.length for s in results.values())
    print(f"{'Algorithme':<22}{'Distance':>10}{'Écart':>9}{'Essais':>10}{'Temps':>11}  Trajet")
    for name, s in results.items():
        gap = (s.length / best - 1) * 100 if best else 0
        exact = " (optimal)" if s.exact else ""
        print(f"{service.label(name):<22}{s.length:>10g}{gap:>8.1f}%{s.explored:>10}{s.time_ms:>8.2f} ms  "
              f"{' → '.join(map(str, s.order))}{exact}")
    return 0


def export(service: SolverService) -> int:
    for scenario_id in service.repository.list_ids():
        solutions = service.compare(scenario_id)
        path = service.repository.save_solutions(scenario_id, solutions)
        summary = ", ".join(f"{name} = {s.length:g}" for name, s in solutions.items())
        print(f"{path.name} : {summary}")
    return 0


def generate(levels: LevelService) -> int:
    for item in levels.generate():
        state = "créé" if item["created"] else "existant"
        print(f"{item['id']} ({state}) : distances recalculées par A*, {item['explored']} cases explorées")
    return 0


RESULTS_FILE = Path(__file__).resolve().parents[2] / "docs" / "RESULTATS.md"


def fr(value: float) -> str:
    """Nombre décimal à la française : 6,92."""
    return f"{value:.2f}".replace(".", ",")


def thousands(value: int) -> str:
    """Entier avec espaces entre les milliers : 362 880."""
    return f"{value:,}".replace(",", " ")


def benchmark_markdown(results: dict) -> str:
    """Met les résultats du benchmark en forme (tableaux Markdown) pour le rapport."""
    lines = [
        "# Résultats : comparaison des algorithmes",
        "",
        f"Généré le {date.today():%d/%m/%Y} par `python -m app.cli --benchmark` : {results['seeds']} quartiers "
        "aléatoires par taille (graines 0 à 4), distances calculées par A*. Les temps dépendent de l'ordinateur ; "
        "les écarts et les nombres d'essais, non.",
        "",
        "## Ordre de passage (TSP)",
        "",
        "Écart = (longueur trouvée / référence − 1) × 100. Référence : l'optimum de la force brute jusqu'à "
        "9 élèves, sinon le meilleur trajet trouvé par l'un des algorithmes. « Meilleur » = nombre de quartiers "
        "où l'algorithme atteint la référence.",
        "",
        "| Élèves | Algorithme | Écart moyen | Écart max | Meilleur | Essais moyens | Temps moyen |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for r in results["tsp"]:
        lines.append(
            f"| {r['n_students']} | {r['label']} | {fr(r['mean_gap'])} % | {fr(r['max_gap'])} % | "
            f"{r['best_count']}/{r['runs']} | {thousands(r['mean_explored'])} | {fr(r['mean_time_ms'])} ms |"
        )
    lines += [
        "",
        "## Recherche de chemin : BFS contre A*",
        "",
        "Cases développées au total pour calculer toute la matrice (moyenne). "
        + ("Sur tous ces quartiers, BFS et A* donnent exactement les mêmes distances."
           if all(r["same_distances"] for r in results["pathfinding"])
           else "Attention : BFS et A* donnent des distances différentes sur certains quartiers."),
        "",
        "| Élèves | Grille | Paires de points | BFS | A* | Gain |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for r in results["pathfinding"]:
        gain = 100 * (1 - r["astar_explored"] / r["bfs_explored"])
        lines.append(f"| {r['n_students']} | {r['grid']} × {r['grid']} | {r['pairs']} | {thousands(r['bfs_explored'])} | "
                     f"{thousands(r['astar_explored'])} | −{gain:.0f} % |")
    return "\n".join(lines) + "\n"


def benchmark(output: Path = RESULTS_FILE) -> int:
    text = benchmark_markdown(run_benchmark())
    print(text)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8", newline="\n")
    print(f"Résultats enregistrés dans {output}")
    return 0


def main(argv: list[str], service: SolverService | None = None) -> int:
    service = service or SolverService()
    args = argv[1:]
    if args == ["--export"]:
        return export(service)
    if args == ["--benchmark"]:
        return benchmark()
    if args == ["--generate"]:
        return generate(LevelService(service.repository))
    return compare(service, args[0] if args else "niveau2")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la console Windows (cp1252) ne sait pas afficher « → » ni « × »
    raise SystemExit(main(sys.argv))
