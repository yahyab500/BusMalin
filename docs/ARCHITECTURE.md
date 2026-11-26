# Architecture de BusMalin

Le code est rangé **en couches**. Chaque couche a **un seul rôle** et ne parle
qu'aux couches situées **en dessous** d'elle. Résultat : on sait toujours où
chercher un bout de code, et on peut changer une couche sans casser les autres.

## Vue d'ensemble

```
            ┌──────────────────────────────────────────────┐
 FRONTEND   │  pages  →  components / hooks  →  utils       │   React
            │    └────→  services (données)                 │
            └──────────────────────┬───────────────────────┘
                                   │ HTTP / JSON (plus tard)
            ┌──────────────────────▼───────────────────────┐
            │  api  (FastAPI, Ihssane)    cli  (terminal)   │  1. Présentation
            ├───────────────────────────────────────────────┤
 BACKEND    │  services        les cas d'utilisation        │  2. Coordination
            ├──────────────────────┬────────────────────────┤
            │  algorithms          │  repositories          │  3. Travail
            │  (calculs purs)      │  (lire / écrire)       │
            ├──────────────────────┴────────────────────────┤
            │  domain              les objets du problème   │  4. Vocabulaire
            └───────────────────────────────────────────────┘
```

**La règle d'or : une flèche descend toujours.** Une couche du bas ne connaît
jamais une couche du haut. Par exemple, un algorithme ne lit jamais un fichier,
et le domaine n'importe rien du tout. Le test `backend/tests/test_architecture.py`
vérifie cette règle automatiquement à chaque `pytest`.

## Backend : `backend/app/`

| Couche | Dossier | Rôle | A le droit d'utiliser | Exemple |
|---|---|---|---|---|
| Domain | `domain/` | Décrire les objets : position, élève, scénario, solution | rien | `Scenario`, `Solution` |
| Algorithms | `algorithms/` | Calculer. Fonctions pures : une matrice de distances entre, un trajet sort | domain | `nearest_neighbor(D)` |
| Repositories | `repositories/` | Lire et écrire les données (fichiers JSON, plus tard SQLite) | domain | `ScenarioRepository.get_scenario("niveau1")` |
| Services | `services/` | Répondre à une demande en enchaînant repository puis algorithmes | domain, algorithms, repositories | `SolverService.solve("niveau1", "force_brute")` |
| Présentation | `api/`, `cli.py` | Recevoir une demande (HTTP ou terminal) et afficher la réponse | domain, services | route `POST /solve`, `python -m app.cli` |

### Le trajet d'une demande

Quand l'interface demandera « résous le niveau 1 avec la force brute » :

```
1. api        reçoit  POST /solve {"scenario_id": "niveau1", "algorithm": "force_brute"}
2. api        appelle SolverService.solve("niveau1", "force_brute")
3. service    demande les distances au repository   → ScenarioRepository.get_distances("niveau1")
4. repository lit     data/scenarios/niveau1_distances.json et renvoie un objet Distances
5. service    donne la matrice à l'algorithme       → brute_force(D)
6. algorithme renvoie une Solution (domain)
7. api        renvoie la Solution en JSON (solution.to_dict())
```

Chaque étape ne fait qu'une chose. Pour tester l'algorithme, pas besoin de
fichier ; pour tester le service, on lui donne un faux repository
(voir `tests/services/test_solver_service.py`).

## Frontend : `frontend/src/`

| Couche | Dossier | Rôle | Exemple |
|---|---|---|---|
| Pages | `pages/` | Un écran complet : charge les données, garde l'état, assemble les composants | `GamePage.jsx` |
| Composants | `components/` | Afficher. Tout arrive par les props, aucun chargement de données | `Grid.jsx`, `AlgoPanel.jsx` |
| Hooks | `hooks/` | Logique réutilisable avec un état React | `useBusAnimation.js` |
| Services | `services/` | Le seul endroit qui sait d'où viennent les données (JSON d'exemple, puis API) | `scenarioService.js` |
| Utils | `utils/` | Fonctions pures, sans React | `routeCells(order, paths)` |
| Constantes | `constants/` | Valeurs fixes : libellés, couleurs | `algorithms.js` |

Quand l'API sera prête, **seul `services/scenarioService.js` changera** : ses
fonctions renvoient déjà des promesses, comme `fetch`.

## Où mettre mon code ?

| Je dois coder… | Fichier | Qui |
|---|---|---|
| BFS, A*, calcul de la matrice de distances | `app/algorithms/pathfinding.py` | Ihssane |
| Générateur de scénarios aléatoires | `app/algorithms/scenario_generator.py` (renvoie un `Scenario`) | Ihssane |
| Routes FastAPI | `app/api/routes.py` (appelle `SolverService`, rien d'autre) | Ihssane |
| 2-opt, recuit simulé | `app/algorithms/two_opt.py`, `simulated_annealing.py`, puis une ligne dans `registry.py` | Sdaq |
| Mode Équitable (temps à bord) | `app/algorithms/fairness.py` | Sdaq |
| Benchmarks | `notebooks/`, en utilisant `SolverService` | Sdaq |
| Base de données des scores | `app/repositories/score_repository.py` + `app/services/score_service.py` | Yahya |
| Un nouvel écran | `frontend/src/pages/` + ses composants dans `components/` | Yahya |

### Ajouter un algorithme en 3 étapes

1. Créer `app/algorithms/mon_algo.py` avec une fonction `mon_algo(D, record_steps=True) -> Solution`.
2. L'ajouter dans `SOLVERS` et `LABELS` de `app/algorithms/registry.py`.
3. Écrire ses tests dans `tests/algorithms/test_mon_algo.py`.

Le service, la ligne de commande, le script d'export et (bientôt) l'API le
proposent alors automatiquement.
