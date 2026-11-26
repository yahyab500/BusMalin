// Couche PAGES : un écran complet. La page charge les données (via les services),
// garde l'état de l'écran (niveau, algorithme choisi…) et le transmet aux composants.
import { useEffect, useMemo, useState } from 'react'
import AlgoPanel from '../components/AlgoPanel.jsx'
import BusControls from '../components/BusControls.jsx'
import Grid from '../components/Grid.jsx'
import Header from '../components/Header.jsx'
import Legend from '../components/Legend.jsx'
import LevelPicker from '../components/LevelPicker.jsx'
import { ALGORITHMS } from '../constants/algorithms.js'
import { useBusAnimation } from '../hooks/useBusAnimation.js'
import { getLevel, getLevels } from '../services/scenarioService.js'
import { arrivalIndexes, factorialLabel, routeCells, visitRanks } from '../utils/route.js'

export default function GamePage() {
  const [levels, setLevels] = useState([])
  const [levelKey, setLevelKey] = useState('niveau1')
  const [level, setLevel] = useState(null)
  const [error, setError] = useState(null)
  const [algo, setAlgo] = useState('plus_proche_voisin')
  const [overlay, setOverlay] = useState(false)

  // 1. Chargement des données par le service
  useEffect(() => {
    getLevels().then(setLevels).catch((e) => setError(e.message))
  }, [])

  useEffect(() => {
    getLevel(levelKey).then(setLevel).catch((e) => setError(e.message))
  }, [levelKey])

  // 2. Calcul de ce qu'il faut afficher (fonctions pures de utils/)
  const view = useMemo(() => {
    if (!level) return null
    const { distances, solutions } = level
    const current = solutions[algo] ?? Object.values(solutions)[0]
    const otherKey = Object.keys(solutions).find((k) => k !== algo)
    const routes = [{ key: algo, cells: routeCells(current.order, distances.paths), color: ALGORITHMS[algo]?.color }]
    if (overlay && otherKey) {
      routes.push({
        key: otherKey,
        cells: routeCells(solutions[otherKey].order, distances.paths),
        color: ALGORITHMS[otherKey]?.color,
        dashed: true,
      })
    }
    return {
      current,
      otherKey,
      routes,
      ranks: visitRanks(current.order),
      arrivals: arrivalIndexes(current.order, distances.paths),
    }
  }, [level, algo, overlay])

  const bus = useBusAnimation(view?.routes[0].cells.length ?? 0, `${levelKey}-${algo}`)

  if (error) return <p className="p-6 text-red-700">Erreur : {error}</p>
  if (!level || !view) return <p className="p-6 text-slate-500">Chargement…</p>

  const { scenario, label } = level
  const n = scenario.students.length

  // 3. Affichage : les composants reçoivent tout par leurs props
  return (
    <div className="min-h-screen">
      <Header />

      <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
        <section aria-labelledby="titre-quartier">
          <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 id="titre-quartier" className="text-lg font-semibold text-navy">{label}</h2>
              <p className="text-sm text-slate-600">
                {n} élèves à récupérer · <strong className="tabular-nums">{factorialLabel(n)}</strong> ordres de passage possibles
              </p>
            </div>
            <p className="text-sm text-slate-600" aria-live="polite">
              {bus.finished
                ? `Tournée terminée : ${view.current.length} cases parcourues.`
                : `Trajet affiché : ${view.current.length} cases.`}
            </p>
          </div>

          {/* La grille tient dans la hauteur de l'écran sur ordinateur */}
          <div className="mx-auto" style={{ maxWidth: 'min(100%, calc(100vh - 13rem))' }}>
            <Grid scenario={scenario} routes={view.routes} ranks={view.ranks} arrivals={view.arrivals} t={bus.t} />
          </div>
          <Legend />
        </section>

        <aside className="space-y-5">
          <LevelPicker levels={levels} selected={levelKey} onSelect={setLevelKey} />
          <AlgoPanel solutions={level.solutions} selected={algo} onSelect={setAlgo} />

          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input type="checkbox" checked={overlay} onChange={(e) => setOverlay(e.target.checked)}
              className="h-4 w-4 accent-navy" disabled={!view.otherKey} />
            Superposer l'autre trajet (en pointillés)
          </label>

          <BusControls running={bus.t !== null} finished={bus.finished} onPlay={bus.play} onReset={bus.reset} />

          <p className="rounded-xl bg-bus-soft p-3 text-xs leading-relaxed text-slate-700">
            {view.current.exact
              ? "Solution exacte : l'IA a comparé tous les ordres de passage. Aucun trajet n'est plus court."
              : "Solution approchée : l'IA a suivi une règle simple et rapide. Un trajet plus court peut exister."}
          </p>
        </aside>
      </main>
    </div>
  )
}
