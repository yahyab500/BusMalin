// Progression du joueur (étoiles par niveau), gardée dans le navigateur.
// localStorage peut être indisponible (navigation privée) : on ne bloque jamais le jeu.

const KEY = 'busmalin.progress'

/** { niveau1: { stars: 3, score: 100 }, ... } */
export function getProgress() {
  try {
    return JSON.parse(localStorage.getItem(KEY)) ?? {}
  } catch {
    return {}
  }
}

/** Garde le meilleur résultat obtenu sur un niveau. */
export function saveProgress(levelId, { stars, score }) {
  const progress = getProgress()
  const previous = progress[levelId]
  if (!previous || score > previous.score) progress[levelId] = { stars, score }
  try {
    localStorage.setItem(KEY, JSON.stringify(progress))
  } catch {
    /* rien : la progression ne sera simplement pas mémorisée */
  }
  return progress
}

/** Un niveau est débloqué si c'est le premier, ou si le précédent a au moins 1 étoile. */
export function isUnlocked(levels, index, progress) {
  return index === 0 || (progress[levels[index - 1].id]?.stars ?? 0) >= 1
}

const PSEUDO_KEY = 'busmalin.pseudo'

/** Dernier pseudo utilisé, pour ne pas le retaper à chaque partie. */
export function getSavedPseudo() {
  try {
    return localStorage.getItem(PSEUDO_KEY) ?? ''
  } catch {
    return ''
  }
}

export function rememberPseudo(pseudo) {
  try {
    localStorage.setItem(PSEUDO_KEY, pseudo)
  } catch {
    /* rien */
  }
}
