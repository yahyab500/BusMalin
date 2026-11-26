"""Calcule les solutions des scénarios d'exemple pour le front-end v0.

En attendant la route /solve de l'API, l'interface lit des solutions
pré-calculées par notre moteur. Usage (depuis backend/) :

    python -m scripts.export_solutions
"""

from __future__ import annotations

import json
from pathlib import Path

from app.algorithms.registry import SOLVERS, solve
from app.algorithms.brute_force import MAX_STUDENTS

SCENARIOS = Path(__file__).resolve().parents[2] / "data" / "scenarios"


def main() -> None:
    for dist_file in sorted(SCENARIOS.glob("*_distances.json")):
        data = json.loads(dist_file.read_text(encoding="utf-8"))
        D = data["matrix"]
        results = {}
        for name in SOLVERS:
            if name == "force_brute" and len(D) - 1 > MAX_STUDENTS:
                continue
            s = solve(name, D)
            results[name] = {k: v for k, v in s.to_dict().items() if k != "steps"}
            results[name]["time_ms"] = round(s.time_ms, 3)
        out = dist_file.with_name(dist_file.name.replace("_distances", "_solutions"))
        out.write_text(json.dumps({"scenario_id": data["scenario_id"], "solutions": results},
                                  ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{out.name} : {', '.join(f'{k} = {v['length']:g}' for k, v in results.items())}")


if __name__ == "__main__":
    main()
