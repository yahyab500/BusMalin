# Résultats : comparaison des algorithmes

Généré le 26/11/2026 par `python -m app.cli --benchmark` : 5 quartiers aléatoires par taille (graines 0 à 4), distances calculées par A*. Les temps dépendent de l'ordinateur ; les écarts et les nombres d'essais, non.

## Ordre de passage (TSP)

Écart = (longueur trouvée / référence − 1) × 100. Référence : l'optimum de la force brute jusqu'à 9 élèves, sinon le meilleur trajet trouvé par l'un des algorithmes. « Meilleur » = nombre de quartiers où l'algorithme atteint la référence.

| Élèves | Algorithme | Écart moyen | Écart max | Meilleur | Essais moyens | Temps moyen |
|---:|---|---:|---:|---:|---:|---:|
| 5 | Plus proche voisin | 6,92 % | 20,00 % | 2/5 | 15 | 0,01 ms |
| 5 | 2-opt | 1,25 % | 6,25 % | 4/5 | 14 | 0,02 ms |
| 5 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 15 000 | 18,98 ms |
| 5 | Force brute | 0,00 % | 0,00 % | 5/5 | 120 | 0,04 ms |
| 7 | Plus proche voisin | 5,82 % | 20,00 % | 2/5 | 28 | 0,01 ms |
| 7 | 2-opt | 0,95 % | 4,76 % | 4/5 | 29 | 0,02 ms |
| 7 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 21 000 | 24,66 ms |
| 7 | Force brute | 0,00 % | 0,00 % | 5/5 | 5 040 | 1,60 ms |
| 9 | Plus proche voisin | 13,90 % | 36,36 % | 0/5 | 45 | 0,01 ms |
| 9 | 2-opt | 0,00 % | 0,00 % | 5/5 | 86 | 0,03 ms |
| 9 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 27 000 | 34,58 ms |
| 9 | Force brute | 0,00 % | 0,00 % | 5/5 | 362 880 | 129,01 ms |
| 12 | Plus proche voisin | 14,18 % | 31,58 % | 0/5 | 78 | 0,02 ms |
| 12 | 2-opt | 2,03 % | 7,14 % | 3/5 | 145 | 0,06 ms |
| 12 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 36 000 | 54,83 ms |
| 15 | Plus proche voisin | 12,70 % | 16,98 % | 0/5 | 120 | 0,02 ms |
| 15 | 2-opt | 4,10 % | 11,32 % | 2/5 | 231 | 0,07 ms |
| 15 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 45 000 | 52,90 ms |
| 20 | Plus proche voisin | 23,11 % | 37,93 % | 0/5 | 210 | 0,03 ms |
| 20 | 2-opt | 2,15 % | 4,62 % | 2/5 | 456 | 0,12 ms |
| 20 | Recuit simulé | 0,00 % | 0,00 % | 5/5 | 60 000 | 73,80 ms |

## Recherche de chemin : BFS contre A*

Cases développées au total pour calculer toute la matrice (moyenne). Sur tous ces quartiers, BFS et A* donnent exactement les mêmes distances.

| Élèves | Grille | Paires de points | BFS | A* | Gain |
|---:|---:|---:|---:|---:|---:|
| 5 | 10 × 10 | 15 | 617 | 156 | −75 % |
| 7 | 11 × 11 | 28 | 1 553 | 331 | −79 % |
| 9 | 13 × 13 | 45 | 3 074 | 550 | −82 % |
| 12 | 16 × 16 | 78 | 8 529 | 1 275 | −85 % |
| 15 | 19 × 19 | 120 | 18 160 | 2 569 | −86 % |
| 20 | 24 × 24 | 210 | 49 547 | 5 419 | −89 % |
