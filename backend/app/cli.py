"""Démo en ligne de commande : compare les solveurs sur un scénario d'exemple.

Usage (depuis le dossier backend/) :
    python -m app.cli                      # scénario du niveau 2
    python -m app.cli ../data/scenarios/niveau1_distances.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from app.algorithms.registry import LABELS, SOLVERS, solve
from app.algorithms.brute_force import MAX_STUDENTS

DEFAULT = Path(__file__).resolve().parents[2] / "data" / "scenarios" / "niveau2_distances.json"


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else DEFAULT
    data = json.loads(path.read_text(encoding="utf-8"))
    D = data["matrix"]
    n = len(D) - 1
    print(f"Scénario {data.get('scenario_id', path.name)} : {n} élèves\n")

    results = {}
    for name in SOLVERS:
        if name == "force_brute" and n > MAX_STUDENTS:
            continue
        results[name] = solve(name, D, record_steps=False)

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
