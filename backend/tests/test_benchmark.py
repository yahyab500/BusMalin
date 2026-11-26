from app.cli import benchmark, benchmark_markdown
from app.services.benchmark_service import run_benchmark


def test_benchmark_sur_de_petits_quartiers():
    results = run_benchmark(sizes=(5, 10), seeds=(0, 1))
    rows = {(r["n_students"], r["algorithm"]): r for r in results["tsp"]}
    assert rows[(5, "force_brute")]["mean_gap"] == 0 and rows[(5, "force_brute")]["reference"] == "optimum"
    assert (10, "force_brute") not in rows                   # plus de 9 élèves : pas de force brute
    assert rows[(10, "recuit_simule")]["reference"] == "meilleur trouvé"
    assert all(r["mean_gap"] >= 0 for r in results["tsp"])
    assert all(p["same_distances"] and p["astar_explored"] < p["bfs_explored"] for p in results["pathfinding"])


def test_tableaux_markdown(tmp_path, monkeypatch):
    import app.cli as cli
    monkeypatch.setattr(cli, "run_benchmark", lambda: run_benchmark(sizes=(5,), seeds=(0,)))
    out = tmp_path / "RESULTATS.md"
    assert benchmark(out) == 0
    text = out.read_text(encoding="utf-8")
    assert "| 5 | Force brute | 0,00 % |" in text and "BFS et A* donnent exactement les mêmes distances" in text
    assert benchmark_markdown(run_benchmark(sizes=(5,), seeds=(0,))).startswith("# Résultats")
