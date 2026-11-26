// Écran « Observer l'IA » : les trajets des 4 algorithmes, calculés en direct par l'API.
import { useState } from 'react'
import AlgoPanel from '../components/AlgoPanel.jsx'
import BusControls from '../components/BusControls.jsx'
import Grid from '../components/Grid.jsx'
import Legend from '../components/Legend.jsx'
import LevelPicker from '../components/LevelPicker.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { algorithmMeta } from '../constants/algorithms.js'
import { useAsync } from '../hooks/useAsync.js'
import { useBusAnimation } from '../hooks/useBusAnimation.js'
import { getLevel, getLevels, getSolutions } from '../services/scenarioService.js'
import { arrivalIndexes, factorialLabel, routeCells, visitRanks } from '../utils/route.js'

function FairnessCard({ fairness, fair, onToggle }) {
  return (
    <div className="rounded-xl bg-white p-3 ring-1 ring-slate-200">
      <label className="flex items-start gap-2 text-sm text-slate-700">
        <input type="checkbox" checked={fair} onChange={(e) => onToggle(e.target.checked)} className="mt-0.5 h-4 w-4 accent-navy" />
        <span>
          <strong className="text-navy">Mode Équitable</strong> : parcourir la tournée dans le sens où les élèves
          restent le moins longtemps à bord (même distance).
        </span>
      </label>
      <p className="mt-2 text-sm text-slate-600">
        Temps à bord : <strong className="tabular-nums">{fairness.mean}</strong> cases en moyenne,{' '}
        <strong className="tabular-nums">{fairness.max}</strong> au plus
        {fairness.longest_student ? ` (élève ${fairness.longest_student})` : ''}.
      </p>
    </div>
  )
}

export default function ObservePage({ levelId, navigate }) {
  const [algo, setAlgo] = useState('plus_proche_voisin')
  const [compareWith, setCompareWith] = useState('')
  const [fair, setFair] = useState(false)

  const levels = useAsync(getLevels, [])
  const level = useAsync(() => getLevel(levelId), [levelId])
  // Les solutions sont marquées avec leur niveau : on n'affiche jamais les trajets d'un niveau sur la grille d'un autre
  const loaded = useAsync(() => getSolutions(levelId, { fair }).then((data) => ({ levelId, data })), [levelId, fair])
  const solutions = { ...loaded, data: loaded.data?.levelId === levelId ? loaded.data.data : null }

  const ready = level.data?.id === levelId && solutions.data
  const current = ready ? solutions.data[algo] ?? Object.values(solutions.data)[0] : null
  const currentKey = current?.algorithm
  const other = ready && compareWith && compareWith !== currentKey ? solutions.data[compareWith] : null
  const paths = level.data?.distances.paths
  const routes = current
    ? [
        { key: currentKey, cells: routeCells(current.order, paths), color: algorithmMeta(currentKey).color },
        ...(other ? [{ key: compareWith, cells: routeCells(other.order, paths), color: algorithmMeta(compareWith).color, dashed: true }] : []),
      ]
    : []
  const bus = useBusAnimation(routes[0]?.cells.length ?? 0, `${levelId}-${currentKey}-${fair}`)

  const error = level.error || solutions.error || levels.error
  if (error) return <ErrorMessage message={error} />
  if (!ready || !current) return <Loading label="L'IA calcule les trajets…" />

  const { scenario } = level.data
  const n = scenario.students.length

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
      <section aria-labelledby="titre-quartier">
        <div className="mb-3 flex flex-wrap items-end justify-between gap-2">
          <div>
            <h1 id="titre-quartier" className="text-lg font-semibold text-navy">Observer l'IA · {scenario.label}</h1>
            <p className="text-sm text-slate-600">
              {n} élèves à récupérer · <strong className="tabular-nums">{factorialLabel(n)}</strong> ordres de passage possibles
            </p>
          </div>
          <p className="text-sm text-slate-600" aria-live="polite">
            {bus.finished ? `Tournée terminée : ${current.length} cases parcourues.` : `Trajet affiché : ${current.length} cases.`}
          </p>
        </div>

        <div className="mx-auto" style={{ maxWidth: 'min(100%, calc(100vh - 12rem))' }}>
          <Grid scenario={scenario} routes={routes} ranks={visitRanks(current.order)} arrivals={arrivalIndexes(current.order, paths)} t={bus.t} />
        </div>
        <Legend
          routes={[
            { label: current.label, color: algorithmMeta(currentKey).color },
            ...(other ? [{ label: other.label, color: algorithmMeta(compareWith).color, dashed: true }] : []),
          ]}
        />
      </section>

      <aside className="space-y-5">
        {levels.data && <LevelPicker levels={levels.data} selected={levelId} onSelect={(id) => navigate(`/observer/${id}`)} />}
        <AlgoPanel solutions={solutions.data} selected={currentKey} onSelect={setAlgo} />

        <div>
          <label htmlFor="comparer" className="mb-1 block text-sm font-semibold text-navy">Superposer un autre trajet</label>
          <select
            id="comparer"
            value={compareWith}
            onChange={(e) => setCompareWith(e.target.value)}
            className="w-full rounded-xl border-2 border-slate-200 bg-white px-3 py-2 text-sm focus:border-navy focus:outline-none"
          >
            <option value="">Aucun</option>
            {Object.values(solutions.data)
              .filter((s) => s.algorithm !== currentKey)
              .map((s) => (
                <option key={s.algorithm} value={s.algorithm}>{s.label} (en pointillés)</option>
              ))}
          </select>
        </div>

        <BusControls running={bus.t !== null} finished={bus.finished} onPlay={bus.play} onReset={bus.reset} />

        <FairnessCard fairness={current.fairness} fair={fair} onToggle={setFair} />

        <p className="rounded-xl bg-bus-soft p-3 text-xs leading-relaxed text-slate-700">
          {current.exact
            ? "Solution exacte : l'IA a comparé tous les ordres de passage. Aucun trajet n'est plus court."
            : 'Solution approchée : l’IA a suivi une méthode rapide. Un trajet plus court peut exister.'}
          {!solutions.data.force_brute && ' Ici, la force brute est désactivée : avec autant d’élèves, elle prendrait des années.'}
        </p>
      </aside>
    </main>
  )
}
