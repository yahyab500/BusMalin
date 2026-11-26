// Couche SERVICES du front-end : le seul endroit qui sait D'OÙ viennent les données.
// Les pages appellent ces fonctions sans savoir qu'il y a une API derrière.
import { request } from './api.js'

/** Liste des niveaux : [{ id, level, label, n_students, size }]. */
export const getLevels = () => request('/levels')

/** Un niveau à afficher : { id, scenario, distances: { matrix, paths } }. */
export const getLevel = (id) => request(`/levels/${encodeURIComponent(id)}`)

/** Solutions de tous les algorithmes, calculées en direct : { nom: solution }. */
export const getSolutions = (id, { fair = false } = {}) =>
  request(`/levels/${encodeURIComponent(id)}/solutions${fair ? '?fair=true' : ''}`)

/** Comparaison BFS / A* sur toutes les paires de points du niveau. */
export const getPathfinding = (id) => request(`/levels/${encodeURIComponent(id)}/pathfinding`)
