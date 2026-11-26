# BusMalin 🚌

**Le jeu d'optimisation du ramassage scolaire**, projet du module *Introduction et éthique de l'IA* (EMSI).

Le bus part de l'école, passe une fois chez chaque élève, puis revient à l'école.
Le joueur choisit l'ordre de passage ; l'IA calcule le trajet le plus court et l'on compare les deux.
Mathématiquement, c'est le **problème du voyageur de commerce (TSP)**, NP-difficile.

## Équipe

| Membre | Algorithmes à présenter | Autres responsabilités |
|---|---|---|
| **Yahya Boujabit** | Plus proche voisin, force brute | Front-end, dépôt Git, base de données des scores, déploiement |
| **Ihssane Fouah** | BFS, A*, matrice de distances | Grille, générateur de scénarios, API FastAPI, niveaux |
| **Sdaq Rayane** | 2-opt, recuit simulé | Mode Équitable, benchmarks |

## Ce que fait le jeu

| Écran | Contenu |
|---|---|
| Accueil | Règles, 4 niveaux (5, 8, 12 et 18 élèves) qui se débloquent avec 1 étoile |
| Défi | Le joueur clique les maisons dans l'ordre ; distance en direct |
| Résultats | Score, étoiles, trajet du joueur et trajet de l'IA superposés, enregistrement du score |
| Observer l'IA | Les 4 algorithmes calculés en direct, comparaison, animation du bus, mode Équitable |
| Classement | 10 meilleurs scores par niveau (SQLite) |
| Comment ça marche ? | N!, BFS contre A* mesurés en direct, fiches des algorithmes, éthique |

## Les algorithmes

| Étape | Algorithme | Famille | Fichier |
|---|---|---|---|
| Distances sur la grille | BFS | Recherche non informée | `backend/app/algorithms/pathfinding.py` |
| | A* (Manhattan) | Recherche informée (heuristique) | `backend/app/algorithms/pathfinding.py` |
| Ordre de passage | Plus proche voisin | Heuristique gloutonne | `backend/app/algorithms/nearest_neighbor.py` |
| | 2-opt | Recherche locale | `backend/app/algorithms/two_opt.py` |
| | Recuit simulé | Métaheuristique | `backend/app/algorithms/simulated_annealing.py` |
| | Force brute | Recherche exhaustive (exacte) | `backend/app/algorithms/brute_force.py` |

Résultats mesurés : [`docs/RESULTATS.md`](docs/RESULTATS.md). Plan du rapport en 10 étapes : [`docs/RAPPORT.md`](docs/RAPPORT.md).

## Structure du dépôt

Le code est organisé **en couches** : chaque couche n'utilise que les couches
situées en dessous d'elle (un algorithme ne lit jamais de fichier, le domaine
n'importe rien).

```
busmalin/
├── backend/
│   ├── app/
│   │   ├── api/                   # 4. Présentation : API web FastAPI (routes /api/…)
│   │   ├── cli.py                 # 4. Présentation : ligne de commande
│   │   ├── services/              # 3. Cas d'utilisation : résoudre, jouer, niveaux, benchmark
│   │   ├── algorithms/            # 2. Calculs purs : BFS, A*, TSP, générateur, équité
│   │   ├── repositories/          # 2. Données : fichiers de data/scenarios, base SQLite des scores
│   │   └── domain/                # 1. Objets partagés : Solution, Score, liste des niveaux
│   ├── tests/                     # 248 tests automatiques
│   └── requirements.txt
├── frontend/src/
│   ├── pages/                     # Écrans complets (Accueil, Défi, Résultats…)
│   ├── components/                # Affichage (props seulement)
│   ├── hooks/                     # Logique avec état réutilisable
│   ├── services/                  # Le seul endroit qui appelle l'API
│   ├── utils/                     # Fonctions pures
│   └── constants/                 # Libellés, couleurs, fiches des algorithmes
├── data/scenarios/                # Les 4 niveaux et leurs distances (JSON)
├── docs/                          # Contrat de données, résultats, rapport, déploiement
├── Dockerfile                     # Image de production (API + interface)
└── render.yaml                    # Déploiement sur Render
```

### Ajouter un algorithme

1. Créer `backend/app/algorithms/mon_algo.py` avec une fonction `mon_algo(D, record_steps=True) -> Solution`.
2. L'ajouter dans `SOLVERS` et `LABELS` de `backend/app/algorithms/registry.py`.
3. Écrire ses tests dans `backend/tests/algorithms/test_mon_algo.py`.
4. Lui donner une couleur et une fiche dans `frontend/src/constants/algorithms.js`.

Le service, l'API, la ligne de commande et l'interface le proposent alors automatiquement.

## Lancer le projet

Il faut **Python 3.11 ou plus** et **Node.js 22** (ou 20.19 minimum). Deux terminaux :

### Terminal 1 : l'API (backend)

```bash
cd backend
python -m venv .venv
# Windows : .venv\Scripts\activate      macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
python -m pytest                       # lance les 248 tests
uvicorn app.api.main:app --reload      # API sur http://localhost:8000 (doc : /docs)
```

### Terminal 2 : l'interface (frontend)

```bash
cd frontend
npm install
npm run dev                            # puis ouvrir http://localhost:5173
```

En développement, Vite transmet les appels `/api` à l'API du terminal 1.

### Commandes utiles (depuis `backend/`)

```bash
python -m app.cli niveau2      # compare les algorithmes sur un niveau, dans le terminal
python -m app.cli --generate   # crée les niveaux manquants et recalcule les distances par A*
python -m app.cli --export     # enregistre les solutions dans data/scenarios/*_solutions.json
python -m app.cli --benchmark  # compare les algorithmes sur 30 quartiers aléatoires → docs/RESULTATS.md
```

### Version de production (une seule adresse)

```bash
cd frontend && npm run build           # crée frontend/dist
cd ../backend && uvicorn app.api.main:app
```

L'API sert alors aussi l'interface sur http://localhost:8000. Mise en ligne : [`docs/DEPLOIEMENT.md`](docs/DEPLOIEMENT.md).

## Règles de collaboration

- `main` doit toujours fonctionner : une branche par tâche, par exemple `feature/mode-defi`.
- Toute Pull Request est relue par un autre membre avant fusion, avec les tests verts.
- Messages de commit préfixés : `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `chore:`.
- Le contrat de données partagé est dans [`docs/CONTRAT_DONNEES.md`](docs/CONTRAT_DONNEES.md) : on ne le modifie qu'après accord de l'équipe.

## Usage de l'IA

Le code de ce dépôt (algorithmes, API, interface, tests) a été écrit avec l'aide d'un
assistant IA, sous la responsabilité de l'équipe. Chaque membre doit comprendre, relire et
savoir expliquer à l'oral les algorithmes dont il est responsable (tableau « Équipe »).
Les consignes données à l'IA pour l'interface sont tracées dans
[`docs/CONSIGNES_FRONT.md`](docs/CONSIGNES_FRONT.md).
