"""Couche PRÉSENTATION : la ligne de commande. Elle affiche et laisse le travail au service.

Usage (depuis le dossier backend/) :

    python -m app.cli               # compare les algorithmes sur niveau2
    python -m app.cli niveau1
    python -m app.cli --generate    # crée les niveaux manquants et recalcule les distances par A*
    python -m app.cli --export      # recalcule data/scenarios/<id>_solutions.json

Les solutions exportées servent de trace pour le rapport ; l'interface, elle,
demande les solutions en direct à l'API.
"""

from __future__ import annotations

import sys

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


def main(argv: list[str], service: SolverService | None = None) -> int:
    service = service or SolverService()
    args = argv[1:]
    if args == ["--export"]:
        return export(service)
    if args == ["--generate"]:
        return generate(LevelService(service.repository))
    return compare(service, args[0] if args else "niveau2")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # la console Windows (cp1252) ne sait pas afficher « → » ni « × »
    raise SystemExit(main(sys.argv))
