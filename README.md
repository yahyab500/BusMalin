# BusMalin 🚌

**Le jeu d'optimisation du ramassage scolaire**, projet du module *Introduction et éthique de l'IA* (EMSI).

Le bus part de l'école, passe une fois chez chaque élève, puis revient à l'école.
Le joueur choisit l'ordre de passage ; l'IA calcule le trajet le plus court et l'on compare les deux.
Mathématiquement, c'est le **problème du voyageur de commerce (TSP)**, NP-difficile.

## Équipe

| Membre | Algorithmes | Autres tâches |
|---|---|---|
| **Yahya Boujabit** | Plus proche voisin, force brute | Front-end généré par IA, dépôt Git, base de données, déploiement |
| **Ihssane Fouah** | BFS, A*, matrice de distances | Grille, générateur de scénarios, API FastAPI, niveaux |
| **Sdaq Rayane** | 2-opt, recuit simulé | Socle commun et tests, mode Équitable, benchmarks |

## Structure du dépôt

Le code est organisé **en couches** : chaque dossier a un seul rôle et ne
dépend que des couches en dessous. Tout est expliqué dans
[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), avec un tableau « où mettre mon code ? ».

```
busmalin/
├── backend/
│   ├── app/
│   │   ├── domain/        # 4. Les objets du problème (Scenario, Solution…)
│   │   ├── algorithms/    # 3. Les algorithmes, fonctions pures
│   │   ├── repositories/  # 3. Lire / écrire les données (JSON, puis SQLite)
│   │   ├── services/      # 2. Les cas d'utilisation (résoudre, comparer)
│   │   ├── api/           # 1. Routes FastAPI                (Ihssane)
│   │   └── cli.py         # 1. Ligne de commande
│   ├── scripts/           # Outils ponctuels (export des solutions)
│   ├── tests/             # Tests, rangés comme app/
│   └── requirements.txt
├── frontend/src/
│   ├── pages/             # Écrans complets
│   ├── components/        # Affichage (props seulement)
│   ├── hooks/             # Logique avec état réutilisable
│   ├── services/          # D'où viennent les données
│   ├── utils/             # Fonctions pures
│   └── constants/         # Libellés, couleurs
├── data/scenarios/        # Scénarios d'exemple au format JSON
├── notebooks/             # Évaluation et graphiques         (Sdaq)
└── docs/                  # Architecture, contrat de données, consignes
```

## Lancer le projet

### Backend (algorithmes et tests)

```bash
cd backend
python -m venv .venv
# Windows : .venv\Scripts\activate      macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
python -m pytest              # lance tous les tests (dont la règle des couches)
python -m app.cli niveau2     # compare les algorithmes sur un scénario d'exemple
```

### Frontend (interface)

```bash
cd frontend
npm install
npm run dev                   # puis ouvrir http://localhost:5173
```

## Règles de collaboration

- `main` doit toujours fonctionner : une branche par tâche, par exemple `feature/2.3-plus-proche-voisin`.
- Toute Pull Request est relue par un autre membre avant fusion, avec les tests verts.
- Messages de commit préfixés : `feat:`, `fix:`, `test:`, `docs:`, `refactor:`, `chore:`.
- Le contrat de données partagé est dans [`docs/CONTRAT_DONNEES.md`](docs/CONTRAT_DONNEES.md) : on ne le modifie qu'après accord de l'équipe.

## Usage de l'IA

Le front-end est généré par un assistant IA sous la responsabilité de Yahya
(consignes dans [`docs/front/CONSIGNES_FRONT.md`](docs/front/CONSIGNES_FRONT.md)).
Les algorithmes du dossier `backend/app/algorithms/` sont écrits et expliqués par l'équipe.
