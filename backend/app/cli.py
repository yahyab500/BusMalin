"""Point d'entrée en ligne de commande : compare les algorithmes sur un scénario.

C'est une « couche de présentation », comme l'API : elle affiche, et laisse
le travail au service. Usage (depuis le dossier backend/) :

    python -m app.cli               # scénario niveau2
    python -m app.cli niveau1
"""

from __future__ import annotations

import sys

from app.algorithms.registry import LABELS
from app.services.solver_service import SolverService


def main(argv: list[str]) -> int:
    scenario_id = argv[1] if len(argv) > 1 else "niveau2"
    service = SolverService()
    scenario = service.repository.get_scenario(scenario_id)
    results = service.compare(scenario_id, record_steps=False)

    print(f"Scénario {scenario.id} : {len(scenario.students)} élèves, grille {scenario.size} × {scenario.size}\n")
    best = min(s.length for s in results.values())
    print(f"{'Algorithme':<22}{'Distance':>10}{'Écart':>9}{'Essais':>10}{'Temps':>11}  Trajet")
    for name, s in results.items():
        gap = (s.length / best - 1) * 100 if best else 0
        exact = " (optimal)" if s.exact else ""
        print(f"{LABELS.get(name, name):<22}{s.length:>10g}{gap:>8.1f}%{s.explored:>10}{s.time_ms:>8.2f} ms  "
              f"{' → '.join(map(str, s.order))}{exact}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
