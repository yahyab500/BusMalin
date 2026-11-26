// Libellés, couleurs et fiches explicatives des algorithmes.
// La clé est le nom utilisé par le backend (app/algorithms/registry.py).
export const ALGORITHMS = {
  plus_proche_voisin: {
    label: 'Plus proche voisin',
    short: "Glouton : va toujours chez l'élève le plus proche.",
    color: 'var(--color-route-a)',
    family: 'Heuristique gloutonne',
    complexity: 'O(N²)',
    exact: false,
    principle:
      "Depuis la position du bus, aller chez l'élève non récupéré le plus proche, et recommencer. " +
      'Très rapide, mais un bon choix « maintenant » peut coûter cher à la fin du trajet.',
  },
  two_opt: {
    label: '2-opt',
    short: 'Améliore le trajet en supprimant ses croisements.',
    color: 'var(--color-route-c)',
    family: 'Recherche locale',
    complexity: 'O(N²) par passage',
    exact: false,
    principle:
      "Part du trajet glouton et inverse une portion du parcours chaque fois que cela le raccourcit. " +
      "S'arrête quand plus aucune inversion n'aide : c'est un optimum local.",
  },
  recuit_simule: {
    label: 'Recuit simulé',
    short: 'Accepte parfois pire pour trouver mieux ensuite.',
    color: 'var(--color-route-d)',
    family: 'Métaheuristique',
    complexity: 'O(itérations)',
    exact: false,
    principle:
      'Essaie des inversions au hasard. Un trajet plus long est parfois accepté, surtout au début ' +
      "(« température » élevée), pour sortir des optimums locaux. La température baisse peu à peu.",
  },
  force_brute: {
    label: 'Force brute',
    short: 'Teste tous les ordres de passage possibles.',
    color: 'var(--color-route-b)',
    family: 'Recherche exhaustive',
    complexity: 'O(N! × N)',
    exact: true,
    principle:
      'Essaie tous les ordres de passage et garde le plus court. Garantit le meilleur trajet, ' +
      "mais devient impossible au-delà de 9 élèves (362 880 ordres) : le nombre d'ordres est N!.",
  },
}

export const UNKNOWN_ALGORITHM = { label: 'Algorithme', short: '', color: '#64748B' }

export const algorithmMeta = (name) => ALGORITHMS[name] ?? UNKNOWN_ALGORITHM

// Recherche du plus court chemin entre deux points de la grille (calcul des distances)
export const PATHFINDING = [
  {
    key: 'bfs',
    label: 'BFS (parcours en largeur)',
    family: 'Recherche non informée',
    complexity: 'O(cases)',
    principle:
      'Explore les cases par vagues de distance croissante autour du départ. ' +
      'La première fois que la vague touche l’arrivée, le chemin trouvé est le plus court.',
  },
  {
    key: 'astar',
    label: 'A* (A étoile)',
    family: 'Recherche informée',
    complexity: 'O(cases), souvent bien moins',
    principle:
      'Explore d’abord les cases qui semblent mener vers l’arrivée, grâce à une estimation : ' +
      'la distance de Manhattan (|dx| + |dy|). Elle ne surestime jamais, donc A* trouve aussi le plus court chemin.',
  },
]

export const PLAYER_COLOR = 'var(--color-player)'
