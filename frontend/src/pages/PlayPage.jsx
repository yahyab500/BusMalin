// Mode Défi : le joueur choisit l'ordre de passage en cliquant sur les maisons.
import { useState } from 'react'
import Button from '../components/Button.jsx'
import Grid from '../components/Grid.jsx'
import Legend from '../components/Legend.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { PLAYER_COLOR } from '../constants/algorithms.js'
import { useAsync } from '../hooks/useAsync.js'
import { evaluate } from '../services/gameService.js'
import { getLevel } from '../services/scenarioService.js'
import { factorialLabel, plural, routeCells, tourLength, visitRanks } from '../utils/route.js'

export default function PlayPage({ levelId, onFinish }) {
  const { data: level, error, loading } = useAsync(() => getLevel(levelId), [levelId])
  const [order, setOrder] = useState([0]) // le trajet commence toujours à l'école (0)
  const [sending, setSending] = useState(false)
  const [submitError, setSubmitError] = useState(null)

  if (loading) return <Loading />
  if (error) return <ErrorMessage message={error} />

  const { scenario, distances } = level
  const n = scenario.students.length
  const visited = new Set(order.slice(1))
  const complete = visited.size === n
  const fullOrder = complete ? [...order, 0] : order // une fois tout le monde à bord, retour à l'école
  const length = tourLength(fullOrder, distances.matrix)
  const cells = fullOrder.length > 1 ? routeCells(fullOrder, distances.paths) : []
  const busCell = cells.length ? cells[cells.length - 1] : [scenario.school.x, scenario.school.y]
  const remaining = scenario.students.filter((s) => !visited.has(s.id))

  const pick = (id) => {
    if (!visited.has(id)) setOrder([...order, id])
  }

  const validate = async () => {
    setSending(true)
    setSubmitError(null)
    try {
      const result = await evaluate(levelId, fullOrder)
      onFinish({ level: { id: levelId, label: scenario.label }, scenario, distances, result })
    } catch (e) {
      setSubmitError(e.message)
      setSending(false)
    }
  }

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
      <section aria-labelledby="titre-defi">
        <div className="mb-3">
          <h1 id="titre-defi" className="text-lg font-semibold text-navy">Défi · {scenario.label}</h1>
          <p className="text-sm text-slate-600">
            Clique sur les maisons dans l'ordre de ton choix. Parmi{' '}
            <strong className="tabular-nums">{factorialLabel(n)}</strong> ordres possibles, trouve le plus court !
          </p>
        </div>
        <div className="mx-auto" style={{ maxWidth: 'min(100%, calc(100vh - 12rem))' }}>
          <Grid
            scenario={scenario}
            routes={cells.length ? [{ key: 'joueur', cells, color: PLAYER_COLOR }] : []}
            ranks={visitRanks(order)}
            done={visited}
            busCell={busCell}
            onStudentClick={complete ? undefined : pick}
          />
        </div>
        <Legend routes={[{ label: 'Ton trajet', color: PLAYER_COLOR }]} />
      </section>

      <aside className="space-y-5">
        <div className="rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200" aria-live="polite">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Distance parcourue</p>
          <p className="text-4xl font-bold tabular-nums text-navy">
            {length} <span className="text-lg font-semibold text-slate-500">cases</span>
          </p>
          <p className="mt-1 text-sm text-slate-600">
            {complete
              ? 'Tout le monde est à bord : retour à l’école compris.'
              : `${plural(visited.size, 'élève')} à bord sur ${n}.`}
          </p>
          <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100" aria-hidden="true">
            <div className="h-full rounded-full bg-player transition-all" style={{ width: `${(visited.size / n) * 100}%` }} />
          </div>
        </div>

        <div>
          <h2 className="mb-2 text-sm font-semibold text-navy">Ton ordre de passage</h2>
          <p className="rounded-xl bg-white p-3 text-sm tabular-nums text-slate-700 ring-1 ring-slate-200">
            {fullOrder.map((id) => (id === 0 ? 'École' : id)).join(' → ')}
          </p>
        </div>

        {!complete && (
          <div>
            <h2 className="mb-2 text-sm font-semibold text-navy">Élèves à récupérer</h2>
            <div className="flex flex-wrap gap-2">
              {remaining.map((s) => (
                <button
                  key={s.id}
                  type="button"
                  onClick={() => pick(s.id)}
                  className="h-10 min-w-10 rounded-full border-2 border-navy bg-white px-2 font-bold text-navy transition hover:bg-bus-soft focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-navy"
                  aria-label={`Aller chercher l'élève ${s.id}`}
                >
                  {s.id}
                </button>
              ))}
            </div>
          </div>
        )}

        <div className="grid grid-cols-2 gap-2">
          <Button onClick={validate} disabled={!complete || sending} className="col-span-2 py-3 text-base">
            {sending ? 'Calcul de l’IA…' : complete ? 'Valider mon trajet' : `Encore ${plural(n - visited.size, 'élève')} à récupérer`}
          </Button>
          <Button variant="ghost" onClick={() => setOrder(order.slice(0, -1))} disabled={order.length === 1 || sending}>
            Annuler
          </Button>
          <Button variant="ghost" onClick={() => setOrder([0])} disabled={order.length === 1 || sending}>
            Recommencer
          </Button>
        </div>
        {submitError && <ErrorMessage message={submitError} />}

        <p className="rounded-xl bg-bus-soft p-3 text-xs leading-relaxed text-slate-700">
          Astuce : un bon trajet ne se croise presque jamais et ne repasse pas deux fois dans la même rue.
        </p>
      </aside>
    </main>
  )
}
