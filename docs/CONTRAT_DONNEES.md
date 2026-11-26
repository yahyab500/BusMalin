# Contrat de données BusMalin

Ce document fixe les formats échangés entre le moteur (Python), l'API et l'interface.
**Toute modification doit être validée par les trois membres**, car elle casse le code des autres.

> Statut : *version 1.0, implémentée par l'API (`backend/app/api/`). À relire en équipe avant toute modification.*

## 1. Conventions

- Coordonnées de grille : `[x, y]`, `x` = colonne, `y` = ligne, origine `[0, 0]` en haut à gauche.
- Déplacements autorisés : haut, bas, gauche, droite (4-voisinage), coût 1 par case.
- Indices des points : **0 = l'école**, puis `1..N` = les élèves dans l'ordre de la liste `students`.
- Un **trajet** (`order`) commence et finit par l'école : `[0, 3, 1, 2, 0]`.

## 2. Scénario

```json
{
  "id": "exemple-niveau1",
  "level": 1,
  "label": "Niveau 1 · Découverte",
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
Les scénarios sont créés par `generate_scenario()` (`app/algorithms/scenario_generator.py`) ;
les 4 niveaux du jeu sont listés dans `app/domain/levels.py`.

## 3. Matrice de distances (entrée de tous les solveurs TSP)

Liste de listes `(N+1) × (N+1)` de nombres ; `D[i][j]` = longueur du plus court chemin entre le point `i` et le point `j`.

- `D[i][i] = 0`, valeurs positives ou nulles.
- Une valeur infinie signifie « maison inaccessible » : les solveurs refusent la matrice (`ValueError`).
  Le générateur garantit que cela n'arrive jamais.

Fichier `data/scenarios/<id>_distances.json`, calculé par A* (`python -m app.cli --generate`) :
`{ "scenario_id", "note", "matrix": D, "paths": P }` où `P[i][j]` est la liste des cases `[x, y]`
du plus court chemin de `i` à `j` (l'interface s'en sert pour dessiner les trajets).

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

## 5. Routes de l'API

Toutes les routes commencent par `/api`. Documentation interactive : `http://localhost:8000/docs`.

| Méthode | Route | Entrée | Sortie |
|---|---|---|---|
| GET | `/api/health` | — | `{ "status": "ok" }` |
| GET | `/api/levels` | — | `[{ id, level, label, n_students, size }]` |
| GET | `/api/levels/{id}` | — | `{ id, scenario (§2), distances: { matrix, paths } }` |
| GET | `/api/levels/{id}/solutions?fair=false` | — | `{ nom: solution (§4, sans steps) + label + fairness }` pour chaque algorithme applicable |
| GET | `/api/levels/{id}/pathfinding` | — | `{ pairs, bfs_explored, astar_explored, same_distances }` |
| GET | `/api/algorithms` | — | `[{ name, label, max_students }]` |
| POST | `/api/solve` | `{ scenario_id, algorithm, fair? }` | solution (§4) + `label` + `fairness` |
| POST | `/api/evaluate` | `{ scenario_id, order }` | `{ player_length, ai_order, ai_length, ai_label, ai_exact, difference, score, stars, message }` |
| POST | `/api/scores` | `{ scenario_id, pseudo, order }` | `{ score: Score, rank }` (code 201) |
| GET | `/api/leaderboard?scenario_id=&limit=10` | — | 10 meilleures parties `[Score]` |

- `fairness` (mode Équitable) : `{ mean, max, longest_student, times }`, temps à bord en cases.
- Score = `round(100 × ai_length / player_length)`. Étoiles : 3 si ≥ 100, 2 si ≥ 90, 1 si ≥ 75.
  Le score est **toujours recalculé par le serveur** à partir de `order`.
- `Score` : `{ id, pseudo, scenario_id, score, stars, player_length, ai_length, created_at }`.
- Erreurs : `404` niveau introuvable, `400` trajet / pseudo / algorithme invalide, `422` format JSON incorrect.
  Le corps contient toujours `{ "detail": "message en français" }`.

Noms d'algorithmes : `plus_proche_voisin`, `two_opt`, `recuit_simule`, `force_brute`
(voir `app.algorithms.registry.SOLVERS`). La force brute est refusée au-delà de 9 élèves.
