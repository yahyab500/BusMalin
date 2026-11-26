import { algorithmMeta } from '../constants/algorithms.js'

function Badge({ exact }) {
  return exact ? (
    <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-xs font-semibold text-emerald-800">Optimal</span>
  ) : (
    <span className="rounded-full bg-amber-100 px-2 py-0.5 text-xs font-semibold text-amber-800">Approché</span>
  )
}

function Stat({ label, value }) {
  return (
    <div>
      <dt className="text-xs text-slate-500">{label}</dt>
      <dd className="font-semibold tabular-nums text-slate-800">{value}</dd>
    </div>
  )
}

/** Liste des algorithmes : choix du trajet affiché et comparaison des résultats. */
export default function AlgoPanel({ solutions, selected, onSelect }) {
  const best = Math.min(...Object.values(solutions).map((s) => s.length))
  const hasOptimum = Object.values(solutions).some((s) => s.exact)

  return (
    <fieldset className="space-y-2">
      <legend className="mb-2 text-sm font-semibold text-navy">Trajet de l'IA</legend>
      {Object.entries(solutions).map(([key, s]) => {
        const meta = algorithmMeta(key)
        const gap = best ? ((s.length / best - 1) * 100).toFixed(1) : '0.0'
        const active = key === selected
        return (
          <label
            key={key}
            className={`block cursor-pointer rounded-xl border-2 bg-white p-3 transition has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-offset-2 has-[:focus-visible]:outline-navy ${
              active ? 'border-navy shadow-sm' : 'border-slate-200 hover:border-slate-300'
            }`}
          >
            <input type="radio" name="algo" value={key} checked={active} onChange={() => onSelect(key)} className="sr-only" />
            <div className="flex items-center justify-between gap-2">
              <span className="flex items-center gap-2 font-semibold text-slate-900">
                <span className="inline-block h-3 w-3 rounded-full" style={{ background: meta.color }} aria-hidden="true" />
                {meta.label}
              </span>
              <Badge exact={s.exact} />
            </div>
            <p className="mt-1 text-xs text-slate-500">{meta.short}</p>
            <dl className="mt-2 grid grid-cols-4 gap-2 text-sm">
              <Stat label="Distance" value={s.length} />
              <Stat label={hasOptimum ? 'Écart opt.' : 'Écart'} value={`${gap} %`} />
              <Stat label="Essais" value={s.explored.toLocaleString('fr-FR')} />
              <Stat label="Temps" value={`${s.time_ms < 1 ? s.time_ms.toFixed(2) : Math.round(s.time_ms)} ms`} />
            </dl>
          </label>
        )
      })}
    </fieldset>
  )
}
