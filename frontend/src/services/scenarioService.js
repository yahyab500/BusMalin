// Couche SERVICES du front-end : le seul fichier qui sait D'OÙ viennent les données.
//
// Aujourd'hui : fichiers JSON d'exemple de data/scenarios/.
// Demain : appels à l'API d'Ihssane, par exemple
//   const res = await fetch(`${API_URL}/scenarios/${key}`)
// Les pages et les composants ne changeront pas, car ces fonctions renvoient
// déjà des promesses (comme fetch).

import niveau1 from '../../../data/scenarios/niveau1.json'
import niveau1Distances from '../../../data/scenarios/niveau1_distances.json'
import niveau1Solutions from '../../../data/scenarios/niveau1_solutions.json'
import niveau2 from '../../../data/scenarios/niveau2.json'
import niveau2Distances from '../../../data/scenarios/niveau2_distances.json'
import niveau2Solutions from '../../../data/scenarios/niveau2_solutions.json'

const LOCAL_DATA = {
  niveau1: { label: 'Niveau 1 · Découverte', scenario: niveau1, distances: niveau1Distances, solutions: niveau1Solutions.solutions },
  niveau2: { label: 'Niveau 2 · Quartier', scenario: niveau2, distances: niveau2Distances, solutions: niveau2Solutions.solutions },
}

/** Liste des niveaux : [{ key, label, nStudents }]. */
export async function getLevels() {
  return Object.entries(LOCAL_DATA).map(([key, d]) => ({
    key,
    label: d.label,
    nStudents: d.scenario.students.length,
  }))
}

/** Tout ce qu'il faut pour jouer un niveau : { key, label, scenario, distances, solutions }. */
export async function getLevel(key) {
  const data = LOCAL_DATA[key]
  if (!data) throw new Error(`Niveau inconnu : ${key}`)
  return { key, ...data }
}
