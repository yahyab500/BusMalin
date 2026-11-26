// Libellés et couleurs des algorithmes affichés dans l'interface.
// La clé est le nom utilisé par le backend (app/algorithms/registry.py).
export const ALGORITHMS = {
  plus_proche_voisin: {
    label: 'Plus proche voisin',
    short: "Glouton : va toujours chez l'élève le plus proche.",
    color: 'var(--color-route-a)',
  },
  force_brute: {
    label: 'Force brute',
    short: 'Teste tous les ordres de passage possibles.',
    color: 'var(--color-route-b)',
  },
}

export const UNKNOWN_ALGORITHM = { label: 'Algorithme', short: '', color: '#64748B' }
