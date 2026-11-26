/**
 * Construit la liste complète des cases parcourues par le bus.
 * order : [0, 3, 1, 2, 0]   paths[i][j] : cases du plus court chemin de i à j.
 */
export function routeCells(order, paths) {
  const cells = []
  for (let k = 0; k < order.length - 1; k++) {
    const segment = paths[order[k]][order[k + 1]]
    cells.push(...(k === 0 ? segment : segment.slice(1)))
  }
  return cells
}

/**
 * Indice (dans la liste des cases) auquel le bus arrive chez chaque élève.
 * Sert à colorer les maisons au passage du bus pendant l'animation.
 */
export function arrivalIndexes(order, paths) {
  const arrivals = {}
  let index = 0
  for (let k = 0; k < order.length - 1; k++) {
    index += paths[order[k]][order[k + 1]].length - 1
    if (order[k + 1] !== 0) arrivals[order[k + 1]] = index
  }
  return arrivals
}

/** Rang de passage de chaque élève : { idEleve: 1, ... }. */
export function visitRanks(order) {
  const ranks = {}
  order.slice(1).forEach((id, i) => {
    if (id !== 0) ranks[id] = i + 1
  })
  return ranks
}

/** Longueur d'un trajet (complet ou en cours) avec la matrice de distances. */
export function tourLength(order, matrix) {
  let total = 0
  for (let k = 0; k < order.length - 1; k++) total += matrix[order[k]][order[k + 1]]
  return total
}

/** Nombre de trajets possibles pour n élèves (n!), formaté en français. */
export function factorialLabel(n) {
  let f = 1n
  for (let i = 2n; i <= BigInt(n); i++) f *= i
  return f.toLocaleString('fr-FR')
}

/** « 1 élève », « 3 élèves »… */
export const plural = (n, word) => `${n} ${word}${n > 1 ? 's' : ''}`
