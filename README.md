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

Le code est organisé **en couches** : chaque couche n'utilise que les couches
situées en dessous d'elle (un algorithme ne lit jamais de fichier, le domaine
n'importe rien).

```
busmalin/
├── backend/
│   ├── app/
│   │   ├── cli.py                 # 4. Présentation : ligne de commande (plus tard : api/)
│   │   ├── services/              # 3. Cas d'utilisation : résoudre, comparer
│   │   ├── algorithms/            # 2. Calculs purs : plus proche voisin, force brute…
│   │   ├── repositories/          # 2. Lire / écrire les fichiers de data/scenarios
│   │   └── domain/                # 1. Objets partagés : Solution, Step
│   ├── tests/
│   └── requirements.txt
├── frontend/src/
│   ├── pages/                     # Écrans complets
│   ├── components/                # Affichage (props seulement)
│   ├── hooks/                     # Logique avec état réutilisable
│   ├── services/                  # D'où viennent les données
│   ├── utils/                     # Fonctions pures
│   └── constants/                 # Libellés, couleurs
├── data/scenarios/                # Scénarios d'exemple au format JSON
└── docs/                          # Contrat de données, consignes du front-end
```

### Ajouter un algorithme

1. Créer `backend/app/algorithms/mon_algo.py` avec une fonction `mon_algo(D, record_steps=True) -> Solution`.
2. L'ajouter dans `SOLVERS` et `LABELS` de `backend/app/algorithms/registry.py`.
3. Écrire ses tests dans `backend/tests/algorithms/test_mon_algo.py`.

Le service et la ligne de commande le proposent alors automatiquement.

## Lancer le projet

### Backend (algorithmes et tests)

```bash
cd backend
python -m venv .venv
# Windows : .venv\Scripts\activate      macOS / Linux : source .venv/bin/activate
pip install -r requirements.txt
python -m pytest              # lance tous les tests
python -m app.cli niveau2     # compare les algorithmes sur un scénario d'exemple
python -m app.cli --export    # recalcule data/scenarios/*_solutions.json (lus par le front-end)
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
(consignes dans [`docs/CONSIGNES_FRONT.md`](docs/CONSIGNES_FRONT.md)).
Les algorithmes du dossier `backend/app/algorithms/` sont écrits et expliqués par l'équipe.
