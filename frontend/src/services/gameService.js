// Services d'une partie : évaluation du trajet du joueur et classement.
import { request } from './api.js'

/** Compare l'ordre de passage du joueur au meilleur trajet de l'IA. */
export const evaluate = (scenarioId, order) =>
  request('/evaluate', { method: 'POST', body: { scenario_id: scenarioId, order } })

/** Enregistre la partie ; le serveur recalcule le score. Renvoie { score, rank }. */
export const saveScore = (scenarioId, pseudo, order) =>
  request('/scores', { method: 'POST', body: { scenario_id: scenarioId, pseudo, order } })

/** Les 10 meilleures parties d'un niveau. */
export const getLeaderboard = (scenarioId) =>
  request(`/leaderboard?scenario_id=${encodeURIComponent(scenarioId)}`)
