from app.cli import main


def test_la_ligne_de_commande_affiche_la_comparaison(capsys):
    assert main(["cli", "niveau1"]) == 0
    out = capsys.readouterr().out
    assert "Force brute" in out and "Plus proche voisin" in out
