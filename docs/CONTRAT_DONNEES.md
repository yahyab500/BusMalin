# Contrat de données BusMalin

Ce document fixe les formats échangés entre le moteur (Python), l'API et l'interface.
**Toute modification doit être validée par les trois membres**, car elle casse le code des autres.

> Statut : *proposition de Yahya, à valider par Ihssane (API) et Sdaq (socle commun).*

## 1. Conventions

- Coordonnées de grille : `[x, y]`, `x` = colonne, `y` = ligne, origine `[0, 0]` en haut à gauche.
- Déplacements autorisés : haut, bas, gauche, droite (4-voisinage), coût 1 par case.
- Indices des points : **0 = l'école**, puis `1..N` = les élèves dans l'ordre de la liste `students`.
- Un **trajet** (`order`) commence et finit par l'école : `[0, 3, 1, 2, 0]`.

## 2. Scénario

```json
{
  "id": "exemple-niveau1",
  "size": 10,
  "obstacles": [[3, 4], [3, 5]],
  "school":   {"x": 0, "y": 0},
  "students": [
    {"id": 1, "name": "Élève 1", "x": 4, "y": 9},
    {"id": 2, "name": "Élève 2", "x": 8, "y": 3}
  ],
  "seed": 42
}
```

Même `seed` ⇒ même scénario (indispensable pour comparer les algorithmes et déboguer).

## 3. Matrice de distances (entrée de tous les solveurs TSP)

Liste de listes `(N+1) × (N+1)` de nombres ; `D[i][j]` = longueur du plus court chemin entre le point `i` et le point `j`.

- `D[i][i] = 0`, valeurs positives ou nulles.
- Une valeur infinie signifie « maison inaccessible » : les solveurs refusent la matrice (`ValueError`).

## 4. Solution renvoyée par un solveur

Classe `app.domain.models.Solution`, sérialisée en JSON par `to_dict()` :

```json
{
  "algorithm": "plus_proche_voisin",
  "order": [0, 2, 1, 0],
  "length": 27,
  "time_ms": 0.04,
  "explored": 3,
  "exact": false,
  "steps": [
    {"order": [0, 2], "length": 9, "note": "Élève 2 récupéré (+9)"}
  ]
}
```

- `explored` : nombre de trajets (force brute) ou de choix (glouton) évalués : utile pour la comparaison.
- `exact` : `true` si la solution est garantie optimale (force brute), `false` pour une heuristique.
- `steps` : étapes successives, utilisées par l'interface pour animer l'algorithme.

## 5. Routes de l'API (proposition pour Ihssane)

| Méthode | Route | Entrée | Sortie |
|---|---|---|---|
| GET | `/levels` | — | liste des niveaux |
| POST | `/scenarios` | `{ level }` ou `{ n_students, size, seed }` | scénario (§2) |
| POST | `/solve` | `{ scenario_id, algorithm }` | solution (§4) + `path` : liste de cases `[x, y]` du trajet complet |
| POST | `/evaluate` | `{ scenario, player_order }` | `{ player_length, ai_length, score, stars }` |
| POST | `/scores` | `{ pseudo, level, score }` | score enregistré |
| GET | `/leaderboard?level=` | — | 10 meilleurs scores |

Noms d'algorithmes acceptés par `/solve` : voir `app.algorithms.registry.SOLVERS`
(`plus_proche_voisin`, `force_brute`, puis `two_opt` et `recuit_simule` quand Sdaq les ajoute).
