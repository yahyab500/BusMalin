"""Couche DOMAIN : la liste des niveaux du jeu (données fixes, aucun calcul).

Les niveaux 1 et 2 sont les scénarios d'exemple faits au début du projet ; les
niveaux 3 et 4 sont créés par le générateur avec la graine indiquée
(``python -m app.cli --generate``). Au-delà de 9 élèves, la force brute n'est plus
possible : la référence de l'IA devient le meilleur trajet trouvé par les heuristiques.
"""

LEVELS = [
    {"id": "niveau1", "level": 1, "label": "Niveau 1 · Découverte", "n_students": 5, "size": 10, "seed": 3},
    {"id": "niveau2", "level": 2, "label": "Niveau 2 · Quartier", "n_students": 8, "size": 15, "seed": 1},
    {"id": "niveau3", "level": 3, "label": "Niveau 3 · Centre-ville", "n_students": 12, "size": 16, "seed": 7},
    {"id": "niveau4", "level": 4, "label": "Niveau 4 · Grande tournée", "n_students": 18, "size": 18, "seed": 2026},
]
