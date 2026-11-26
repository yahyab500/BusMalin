"""Vérifie automatiquement la règle des couches (voir docs/ARCHITECTURE.md).

Chaque couche n'a le droit d'importer que les couches listées ci-dessous.
Si ce test échoue, c'est qu'un fichier appelle une couche qu'il ne devrait pas connaître.
"""

import ast
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "app"

ALLOWED = {
    "domain": {"domain"},
    "algorithms": {"domain", "algorithms"},
    "repositories": {"domain", "repositories"},
    "services": {"domain", "algorithms", "repositories", "services"},
    "api": {"domain", "services", "api"},
}


def app_imports(path: Path) -> set[str]:
    """Couches de app/ importées par un fichier (app.services.x → "services")."""
    layers = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names = [node.module]
        elif isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        else:
            continue
        for name in names:
            parts = name.split(".")
            if parts[0] == "app" and len(parts) > 1:
                layers.add(parts[1])
    return layers


@pytest.mark.parametrize("layer", sorted(ALLOWED))
def test_chaque_couche_nimporte_que_les_couches_autorisees(layer):
    for path in (APP / layer).glob("*.py"):
        forbidden = app_imports(path) - ALLOWED[layer]
        assert not forbidden, f"{path.relative_to(APP)} importe {forbidden} : interdit pour la couche {layer}"
