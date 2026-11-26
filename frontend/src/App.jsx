import { useEffect, useMemo, useRef, useState } from 'react'
import Grid from './components/Grid.jsx'
import AlgoPanel from './components/AlgoPanel.jsx'
import { ALGORITHMS, LEVELS } from './data.js'
import { arrivalIndexes, factorialLabel, routeCells, visitRanks } from './lib/route.js'

const MS_PER_CELL = 110

export default function App() {
  const [levelKey, setLevelKey] = useState(LEVELS[0].key)
  const [algo, setAlgo] = useState('plus_proche_voisin')
  const [overlay, setOverlay] = useState(false)
  const [t, setT] = useState(null) // position du bus pendant l'animation
  const frame = useRef(null)

  const level = LEVELS.find((l) => l.key === levelKey)
  const { scenario, distances, solutions } = level
  const n = scenario.students.length
  const current = solutions[algo] ?? Object.values(solutions)[0]
  const otherKey = Object.keys(solutions).find((k) => k !== algo)

  const routes = useMemo(() => {
    const list = [{ key: algo, cells: routeCells(current.order, distances.paths), color: ALGORITHMS[algo]?.color }]
    if (overlay && otherKey) {
      list.push({
        key: otherKey,
        cells: routeCells(solutions[otherKey].order, distances.paths),
        color: ALGORITHMS[otherKey]?.color,
        dashed: true,
      })
    }
    return list
  }, [algo, current, overlay, otherKey, solutions, distances])

  const arrivals = useMemo(() => arrivalIndexes(current.order, distances.paths), [current, distances])

  const stop = () => {
    cancelAnimationFrame(frame.current)
    setT(null)
  }

  // Arrête l'animation quand on change de niveau ou d'algorithme
  useEffect(() => stop, [levelKey, algo])

  const play = () => {
    const cells = routes[0].cells
    const last = cells.length - 1
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setT(last)
      return
    }
    cancelAnimationFrame(frame.current)
    const start = performance.now()
    const duration = last * MS_PER_CELL
    const tick = (now) => {
      const p = Math.min((now - start) / duration, 1)
      setT(p * last)
      if (p < 1) frame.current = requestAnimationFrame(tick)
    }
    frame.current = requestAnimationFrame(tick)
  }

  const finished = t !== null && t >= routes[0].cells.length - 1

  return (
    <div className="min-h-screen">
      <header className="bg-navy text-white">
        <div className="mx-auto flex max-w-6xl items-center gap-3 px-4 py-4">
          <img src="/bus.svg" alt="" className="h-9 w-9" />
          <div>
            <h1 className="text-xl font-bold tracking-tight">BusMalin</h1>
            <p className="text-sm text-slate-300">Le jeu d'optimisation du ramassage scolaire</p>
          </div>
        </div>
        <div className="h-1.5 bg-bus" />
      </header>

      <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
        <section aria-labelledby="titre-quartier">
          <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 id="titre-quartier" className="text-lg font-semibold text-navy">{level.label}</h2>
              <p className="text-sm text-slate-600">
                {n} élèves à récupérer · <strong className="tabular-nums">{factorialLabel(n)}</strong> ordres de passage possibles
              </p>
            </div>
            <p className="text-sm text-slate-600" aria-live="polite">
              {finished ? `Tournée terminée : ${current.length} cases parcourues.` : `Trajet affiché : ${current.length} cases.`}
            </p>
          </div>

          {/* La grille tient dans la hauteur de l'écran sur ordinateur */}
          <div className="mx-auto" style={{ maxWidth: 'min(100%, calc(100vh - 13rem))' }}>
            <Grid scenario={scenario} routes={routes} ranks={visitRanks(current.order)} arrivals={arrivals} t={t} />
          </div>

          <ul className="mx-auto mt-3 flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-600">
            <li className="flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded bg-bus" /> École (É)</li>
            <li className="flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded-full border-2 border-navy bg-white" /> Maison d'un élève</li>
            <li className="flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded-full bg-bus" /> Ordre de passage</li>
            <li className="flex items-center gap-1.5"><span className="inline-block h-3 w-3 rounded bg-navy" /> Immeuble (infranchissable)</li>
          </ul>
        </section>

        <aside className="space-y-5">
          <div>
            <h2 className="mb-2 text-sm font-semibold text-navy">Niveau</h2>
            <div className="grid grid-cols-2 gap-2">
              {LEVELS.map((l) => (
                <button
                  key={l.key}
                  type="button"
                  onClick={() => setLevelKey(l.key)}
                  aria-pressed={l.key === levelKey}
                  className={`rounded-lg border-2 px-3 py-2 text-left text-sm transition ${
                    l.key === levelKey ? 'border-navy bg-navy text-white' : 'border-slate-200 bg-white hover:border-slate-300'
                  }`}
                >
                  <span className="block font-semibold">{l.label.split(' · ')[0]}</span>
                  <span className={l.key === levelKey ? 'text-slate-300' : 'text-slate-500'}>
                    {l.scenario.students.length} élèves
                  </span>
                </button>
              ))}
            </div>
          </div>

          <AlgoPanel solutions={solutions} selected={algo} onSelect={setAlgo} />

          <label className="flex items-center gap-2 text-sm text-slate-700">
            <input type="checkbox" checked={overlay} onChange={(e) => setOverlay(e.target.checked)}
              className="h-4 w-4 accent-navy" disabled={!otherKey} />
            Superposer l'autre trajet (en pointillés)
          </label>

          <div className="flex gap-2">
            <button
              type="button"
              onClick={play}
              className="flex-1 rounded-xl bg-bus px-4 py-3 font-semibold text-navy shadow-sm transition hover:brightness-95 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-navy"
            >
              {finished ? 'Relancer le bus' : 'Lancer le bus'}
            </button>
            {t !== null && (
              <button type="button" onClick={stop}
                className="rounded-xl border-2 border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 hover:border-slate-300">
                Réinitialiser
              </button>
            )}
          </div>

          <p className="rounded-xl bg-bus-soft p-3 text-xs leading-relaxed text-slate-700">
            {current.exact
              ? "Solution exacte : l'IA a comparé tous les ordres de passage. Aucun trajet n'est plus court."
              : "Solution approchée : l'IA a suivi une règle simple et rapide. Un trajet plus court peut exister."}
          </p>
        </aside>
      </main>
    </div>
  )
}
