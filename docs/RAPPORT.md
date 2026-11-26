# BusMalin : plan du rapport (les 10 étapes demandées)

Ce document suit les 10 étapes de la consigne. Chaque partie indique le contenu
à rédiger, les chiffres à citer et le fichier du dépôt qui sert de preuve.
Les chiffres viennent de `python -m app.cli niveauX` et de [`RESULTATS.md`](RESULTATS.md).

---

## 1. Formulation du problème

Un bus scolaire part de l'école, doit passer **une seule fois** chez chacun des N élèves,
puis revenir à l'école. **Dans quel ordre passer pour parcourir la plus petite distance ?**

C'est le **problème du voyageur de commerce (TSP)**. Il est **NP-difficile** : on ne connaît
aucun algorithme qui donne toujours la meilleure réponse en un temps raisonnable quand N grandit.

## 2. Description du problème

- **Entrées** : un quartier en grille (cases de route, immeubles infranchissables), la position
  de l'école et des N maisons.
- **Sortie** : un ordre de passage `[0, i1, …, iN, 0]` (0 = école) et sa longueur en cases.
- **Contraintes** : déplacement d'une case à la fois (haut, bas, gauche, droite), pas de traversée
  d'immeuble, chaque élève récupéré exactement une fois.
- **Critère** : minimiser la distance totale. Critère secondaire (mode Équitable) : le temps
  passé à bord par les élèves.
- **Dans le jeu** : le joueur propose son ordre, l'IA calcule le sien, on compare.

## 3. Modélisation

Deux graphes, deux problèmes de recherche :

1. **Graphe de la grille** : chaque case libre est un nœud, relié à ses 4 voisines par une
   arête de coût 1. Problème : plus court chemin entre deux points (BFS, A*).
   Résultat : la **matrice des distances** `D[i][j]` entre l'école et toutes les maisons.
2. **Graphe complet des points d'arrêt** : N + 1 nœuds (école + maisons), arête i–j de poids
   `D[i][j]`. Problème : cycle hamiltonien de poids minimal partant de l'école (TSP).
   - **Espace de recherche** : les N! ordres de passage (120 pour 5 élèves, 362 880 pour 9,
     479 millions pour 12, 6,4 × 10¹⁵ pour 18).
   - Vu comme un **arbre de recherche** : la racine est l'école, chaque niveau choisit l'élève
     suivant, chaque feuille est un trajet complet (c'est l'arbre que parcourt la force brute).
   - Vu comme une **recherche locale** : un état = un trajet complet, un voisin = le même trajet
     avec une portion inversée (mouvement 2-opt).

Preuve dans le code : `pathfinding.py` (grille), `tour.py` (trajet, longueur, validité).

## 4. Algorithmes choisis et justification

| Algorithme | Famille (consigne) | Pourquoi ce choix | Garantie |
|---|---|---|---|
| BFS | Recherche non informée | Référence simple : le plus court chemin quand toutes les arêtes coûtent 1 | Optimal |
| A* (Manhattan) | Recherche informée / heuristique | Même résultat que BFS en explorant beaucoup moins ; l'heuristique de Manhattan est admissible sur une grille en 4 directions | Optimal |
| Plus proche voisin | Heuristique gloutonne | Solution instantanée, point de départ des autres méthodes | Approché |
| 2-opt | Recherche locale | Supprime les croisements du glouton, très rapide | Optimum local |
| Recuit simulé | Métaheuristique | Sort des optimums locaux en acceptant parfois un trajet plus long | Approché, très bon en pratique |
| Force brute | Recherche exhaustive | Seule méthode qui garantit l'optimum : sert de référence jusqu'à 9 élèves | Optimal |

La consigne demande des algorithmes de recherche et des heuristiques / métaheuristiques :
le projet couvre la recherche non informée, informée, exhaustive, locale et une métaheuristique.

## 5. Architecture de la solution

```
Interface React  ──HTTP/JSON──▶  API FastAPI ─▶ services ─▶ algorithmes
(pages, composants)               (app/api)       │           (calculs purs)
                                                  └──────▶ repositories ─▶ fichiers JSON, SQLite
```

- Architecture **en couches** : présentation (`api/`, `cli.py`), services, algorithmes et
  repositories, domaine. Une couche n'utilise que celles du dessous : on peut tester un
  algorithme sans fichier et un service sans base de données.
- **Choix des outils** (à justifier, comme le demande la consigne) :
  - **Python** : recommandé par le module, lisible, idéal pour écrire et tester des algorithmes ;
  - **FastAPI** : API web en quelques lignes, validation automatique des requêtes, documentation `/docs` ;
  - **SQLite** : base dans un seul fichier, aucun serveur à installer, suffisant pour un classement ;
  - **React + Vite + Tailwind** : interface interactive (grille SVG cliquable, animation du bus) ;
  - **pytest** : 248 tests automatiques ; **Git / GitHub** : travail en équipe par branches ;
  - **Docker + Render** : mise en ligne gratuite pour la démonstration.

## 6. Implémentation et simulation

- **Scénarios reproductibles** : `generate_scenario(n, taille, graine)` ; même graine, même quartier ;
  les maisons ne sont placées que dans la zone atteignable depuis l'école.
- **4 niveaux** (`app/domain/levels.py`) : 5, 8, 12 et 18 élèves.
- **Simulation** : écran « Observer l'IA » (trajet de chaque algorithme, animation du bus,
  superposition) et commande `python -m app.cli niveau2`.
- **Tests** : 248 tests (`python -m pytest`), dont des cas construits à la main pour montrer
  les défauts du glouton (`test_le_glouton_nest_pas_optimal`) et la correction du 2-opt.

## 7. Optimisation et comparaison

Optimisations réalisées (à expliquer à l'oral) :

| Où | Optimisation | Effet |
|---|---|---|
| Force brute | Abandon d'un trajet dès qu'il dépasse le meilleur connu | Moins de calculs, même résultat |
| Force brute | Option symétrie : un trajet et son inverse ont la même longueur | 2 fois moins de trajets testés |
| A* | Heuristique de Manhattan | 75 à 89 % de cases explorées en moins que BFS |
| Matrice | Un seul calcul par paire (le chemin j → i est l'inverse de i → j) | 2 fois moins de recherches |
| 2-opt et recuit | Gain d'une inversion calculé avec 4 distances au lieu du trajet entier | O(1) au lieu de O(N) par mouvement |
| Recuit | Refroidissement calculé selon le nombre d'itérations, finition 2-opt | Meilleurs trajets |
| Jeu | Trajet de référence de l'IA gardé en mémoire | Une seule résolution par niveau |

**Protocole de comparaison** (`python -m app.cli --benchmark`) : 5 quartiers aléatoires par taille
(5 à 20 élèves), mêmes graines pour tous les algorithmes ; on mesure l'écart à la référence,
le nombre d'essais et le temps.

## 8. Résultats

Sur les niveaux du jeu (distance en cases) :

| Niveau | Élèves | Plus proche voisin | 2-opt | Recuit simulé | Force brute |
|---|---:|---:|---:|---:|---:|
| 1 | 5 | 38 | 36 | 36 | **36** (optimal) |
| 2 | 8 | 68 | 58 | 58 | **58** (optimal) |
| 3 | 12 | 78 | 72 | 72 | impossible |
| 4 | 18 | 102 | 96 | **92** | impossible |

Sur 30 quartiers aléatoires (détail dans [`RESULTATS.md`](RESULTATS.md)) :

- plus proche voisin : 6 à 23 % plus long que la référence, en moins de 0,1 ms ;
- 2-opt : 0 à 4 % d'écart moyen, en moins de 1 ms ;
- recuit simulé : atteint la référence sur les 30 quartiers, en 20 à 80 ms ;
- force brute : optimum garanti, mais 362 880 trajets testés pour 9 élèves (≈ 130 ms) et
  impossible au-delà ;
- A* explore 75 à 89 % de cases en moins que BFS, pour exactement les mêmes distances.

Ajouter des captures d'écran : Accueil, Défi, Résultats, Observer l'IA (niveau 4).

## 9. Interprétation

- **Compromis qualité / temps** : plus une méthode explore, meilleur est le trajet, mais plus elle
  coûte. La force brute est parfaite mais explose (N!) ; le glouton est instantané mais myope.
- **Le glouton se trompe surtout à la fin** : les derniers élèves restants sont loin les uns des
  autres et de l'école (niveau 2 : +17 %).
- **La recherche locale corrige l'essentiel** : 2-opt supprime les croisements et retrouve souvent
  l'optimum sur les petits quartiers, mais reste bloqué dans un optimum local (niveau 4 : 96).
- **La métaheuristique sort de ces pièges** : le recuit accepte temporairement un trajet plus long
  et trouve 92 sur le niveau 4, sans garantie que ce soit l'optimum.
- **Une bonne heuristique rend la recherche exacte efficace** : A* est aussi exact que BFS, mais
  guidé vers l'arrivée.

## 10. Discussion et perspectives

**Limites**
- Au-delà de 9 élèves, on ne sait pas si le meilleur trajet trouvé est l'optimum.
- Le quartier est une grille simplifiée : pas de sens unique, de feux ou de circulation.
- Un seul bus, sans horaire ni capacité.

**Éthique** (module *Introduction et éthique de l'IA*)
- **Équité** : le trajet le plus court laisse le premier élève longtemps à bord. Le mode Équitable
  choisit le sens de parcours qui réduit le temps moyen à bord, sans rallonger la tournée.
  Faut-il accepter un trajet un peu plus long pour être plus juste ? C'est un choix humain, pas
  celui de l'algorithme.
- **Données personnelles** : un vrai service manipulerait l'adresse d'enfants (données sensibles,
  loi 09-08 au Maroc, RGPD en Europe). Ici, les maisons sont fictives et le classement ne demande
  qu'un pseudo.
- **Explicabilité** : l'interface affiche l'algorithme utilisé, s'il est exact ou approché, et ses
  chiffres. Le score est recalculé par le serveur (pas de triche possible).
- **Usage de l'IA dans le projet** : le code a été produit avec un assistant IA, puis relu, testé
  et expliqué par l'équipe (voir le README).

**Perspectives**
- Programmation dynamique de Held-Karp (exacte en O(N² · 2ᴺ), jusqu'à environ 20 élèves).
- Autres métaheuristiques : algorithme génétique, colonie de fourmis ; comparer au recuit.
- Plusieurs bus avec capacité et horaires (problème de tournées de véhicules, VRP).
- Vraie carte (OpenStreetMap) à la place de la grille.

---

## Livrables

### Vidéo de démonstration (3 à 4 minutes)

1. Accueil : le problème et le nombre de trajets possibles (30 s).
2. Défi au niveau 1 : jouer, valider, montrer le score et les trajets superposés (1 min).
3. Observer l'IA au niveau 2 : comparer les 4 algorithmes, lancer le bus (1 min).
4. Niveau 4 : la force brute est impossible ; le recuit bat le 2-opt (30 s).
5. Comment ça marche ? : BFS contre A*, mode Équitable (30 s).

### Démonstration en direct : vérifications

- [ ] Site ouvert 5 minutes avant (l'hébergement gratuit s'endort).
- [ ] Plan B : le projet lancé en local (`uvicorn` + `npm run dev`) et la vidéo prête.
- [ ] Niveau 1 joué une fois pour débloquer le niveau 2.

### Présentation orale (qui présente quoi)

| Partie | Membre |
|---|---|
| Problème, modélisation, plus proche voisin, force brute, interface | Yahya Boujabit |
| Grille, BFS, A*, matrice de distances, API | Ihssane Fouah |
| 2-opt, recuit simulé, mode Équitable, résultats et comparaison | Sdaq Rayane |
