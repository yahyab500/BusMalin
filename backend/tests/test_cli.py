import json
import shutil

from app.algorithms.registry import SOLVERS
from app.cli import main
from app.repositories.scenario_repository import DATA_FOLDER, ScenarioRepository
from app.services.solver_service import SolverService


def test_la_ligne_de_commande_affiche_la_comparaison(capsys):
    assert main(["cli", "niveau1"]) == 0
    out = capsys.readouterr().out
    assert "Force brute" in out and "Plus proche voisin" in out


def test_export_ecrit_les_solutions_de_chaque_scenario(tmp_path, capsys):
    for name in ("niveau1.json", "niveau1_distances.json"):
        shutil.copy(DATA_FOLDER / name, tmp_path / name)
    service = SolverService(ScenarioRepository(tmp_path))

    assert main(["cli", "--export"], service) == 0

    saved = json.loads((tmp_path / "niveau1_solutions.json").read_text(encoding="utf-8"))
    assert set(saved["solutions"]) == set(SOLVERS)
    assert "niveau1_solutions.json" in capsys.readouterr().out
