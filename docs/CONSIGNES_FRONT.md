# Consignes de génération du front-end par IA

Responsable : **Yahya Boujabit**. Ce fichier garde la trace de ce qui est demandé à l'assistant IA,
pour pouvoir régénérer un écran, et pour la section « usage de l'IA » du rapport.

## Méthode

1. **Contrat d'abord** : les données affichées respectent [`CONTRAT_DONNEES.md`](CONTRAT_DONNEES.md).
   On fournit toujours à l'IA un exemple de JSON réel (`data/scenarios/`).
2. **Un composant à la fois** : on demande un composant précis, jamais toute l'application d'un coup.
3. **Tester puis relire** : chaque écran est lancé, essayé dans tous les cas, puis relu en Pull Request
   par un autre membre avant fusion.
4. **Noter les retouches** : ce qui a été corrigé à la main est indiqué dans le journal ci-dessous.

## Charte visuelle

- Couleurs : bleu nuit `#1E3A5F` (titres, immeubles), jaune bus scolaire `#F2A900` (école, bus, actions),
  vert `#059669` et violet `#7C3AED` pour distinguer deux trajets.
- Police système, interface en français, lisible sur téléphone (largeur 360 px minimum).
- Chaque information transmise par la couleur l'est aussi par un texte ou une forme.

## Écrans prévus

| Écran | Contenu | Version |
|---|---|---|
| Jeu (v0) | Grille du quartier, choix de l'algorithme, trajet de l'IA, comparaison des algorithmes, animation du bus | v0, semaine 1-2 |
| Mode Défi | Le joueur clique sur les maisons dans l'ordre, distance en direct, bouton Annuler, comparaison avec l'IA | v1, semaine 3 |
| Résultats | Trajets joueur / IA superposés, score, étoiles, message pédagogique | v1, semaine 4 |
| Accueil et niveaux | Règles, choix du niveau, déblocage progressif | v1, semaine 4 |
| Classement | Pseudo et score par niveau | v1, semaine 4 |
| Comment ça marche ? | Une fiche courte par algorithme | v1, semaine 4 |

## Consigne de l'écran « Jeu » (v0)

> Crée une interface React (Vite, Tailwind CSS v4, JavaScript) pour le jeu BusMalin.
> Données : un scénario JSON (grille `size × size`, `obstacles`, `school`, `students`), un fichier de
> distances contenant `paths[i][j]` (liste de cases `[x, y]` du plus court chemin entre les points `i` et `j`,
> 0 = école) et un fichier de solutions par algorithme (`order`, `length`, `explored`, `time_ms`, `exact`).
> Affiche la grille en SVG : routes claires, immeubles foncés, école en jaune, maisons numérotées.
> Le trajet complet s'obtient en mettant bout à bout `paths[order[k]][order[k+1]]`.
> Panneau latéral : choix du niveau, liste des algorithmes avec distance, écart à l'optimum, nombre
> d'essais et temps, badge « optimal » ou « approché » ; option pour superposer deux trajets ;
> bouton « Lancer le bus » qui anime une icône de bus le long du trajet et numérote les maisons dans
> l'ordre de passage. Pas de bibliothèque d'interface externe. Respecter les couches de `frontend/src/` décrites dans le README : page `GamePage`, composants d'affichage (`Grid`, `AlgoPanel`, `LevelPicker`, `Legend`, `BusControls`), hook `useBusAnimation`, données uniquement via `services/scenarioService.js`.

## Journal

| Date | Écran | Demande | Retouches à la main |
|---|---|---|---|
| 26/11/2026 | Jeu (v0) | Consigne ci-dessus | Données d'exemple branchées sur `data/scenarios/` en attendant l'API |
| 26/11/2026 | Jeu (v0) | Réorganiser le code en couches (pages, components, hooks, services, utils, constants) | Aucune : comportement identique, vérifié par capture |
