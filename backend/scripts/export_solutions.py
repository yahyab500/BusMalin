"""Pré-calcule les solutions des scénarios d'exemple pour le front-end v0.

En attendant la route /solve de l'API, l'interface lit ces solutions dans
data/scenarios/<id>_solutions.json. Usage (depuis backend/) :

    python -m scripts.export_solutions
"""

from __future__ import annotations

from app.services.solver_service import SolverService


def main() -> None:
    service = SolverService()
    for scenario_id in service.repository.list_ids():
        solutions = service.compare(scenario_id)
        path = service.repository.save_solutions(scenario_id, solutions)
        summary = ", ".join(f"{name} = {s.length:g}" for name, s in solutions.items())
        print(f"{path.name} : {summary}")


if __name__ == "__main__":
    main()
