// Scénarios d'exemple (provisoire) : seront remplacés par les routes /scenarios et /solve de l'API.
import niveau1 from '../../data/scenarios/niveau1.json'
import niveau1Distances from '../../data/scenarios/niveau1_distances.json'
import niveau1Solutions from '../../data/scenarios/niveau1_solutions.json'
import niveau2 from '../../data/scenarios/niveau2.json'
import niveau2Distances from '../../data/scenarios/niveau2_distances.json'
import niveau2Solutions from '../../data/scenarios/niveau2_solutions.json'

export const LEVELS = [
  { key: 'niveau1', label: 'Niveau 1 · Découverte', scenario: niveau1, distances: niveau1Distances, solutions: niveau1Solutions.solutions },
  { key: 'niveau2', label: 'Niveau 2 · Quartier', scenario: niveau2, distances: niveau2Distances, solutions: niveau2Solutions.solutions },
]

export const ALGORITHMS = {
  plus_proche_voisin: {
    label: 'Plus proche voisin',
    short: 'Glouton : va toujours chez l\'élève le plus proche.',
    color: 'var(--color-route-a)',
  },
  force_brute: {
    label: 'Force brute',
    short: 'Teste tous les ordres de passage possibles.',
    color: 'var(--color-route-b)',
  },
}
