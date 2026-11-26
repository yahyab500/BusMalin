// Écran Résultats : trajet du joueur contre trajet de l'IA, score, étoiles et classement.
import { useEffect, useState } from 'react'
import BusControls from '../components/BusControls.jsx'
import Button from '../components/Button.jsx'
import Grid from '../components/Grid.jsx'
import Legend from '../components/Legend.jsx'
import Stars from '../components/Stars.jsx'
import { ErrorMessage } from '../components/Status.jsx'
import { PLAYER_COLOR, algorithmMeta } from '../constants/algorithms.js'
import { useAsync } from '../hooks/useAsync.js'
import { useBusAnimation } from '../hooks/useBusAnimation.js'
import { saveScore } from '../services/gameService.js'
import { getSavedPseudo, rememberPseudo, saveProgress } from '../services/progressService.js'
import { getLevels } from '../services/scenarioService.js'
import { arrivalIndexes, routeCells, visitRanks } from '../utils/route.js'

const VIEWS = [
  { key: 'both', label: 'Les deux' },
  { key: 'player', label: 'Ton trajet' },
  { key: 'ai', label: "Trajet de l'IA" },
]

function SaveScoreForm({ levelId, order }) {
  const [pseudo, setPseudo] = useState(getSavedPseudo)
  const [status, setStatus] = useState({ state: 'idle' })

  const submit = async (e) => {
    e.preventDefault()
    setStatus({ state: 'sending' })
    try {
      const saved = await saveScore(levelId, pseudo, order)
      rememberPseudo(pseudo.trim())
      setStatus({ state: 'saved', rank: saved.rank })
    } catch (err) {
      setStatus({ state: 'error', message: err.message })
    }
  }

  if (status.state === 'saved') {
    return (
      <p className="rounded-xl bg-emerald-50 p-3 text-sm text-emerald-900" role="status">
        Score enregistré : tu es <strong>{status.rank === 1 ? '1er' : `${status.rank}e`}</strong> du classement.{' '}
        <a href={`#/classement/${levelId}`} className="font-semibold underline">Voir le classement</a>
      </p>
    )
  }
  return (
    <form onSubmit={submit} className="space-y-2">
      <label htmlFor="pseudo" className="block text-sm font-semibold text-navy">Enregistrer mon score</label>
      <div className="flex gap-2">
        <input
          id="pseudo"
          value={pseudo}
          onChange={(e) => setPseudo(e.target.value)}
          maxLength={20}
          required
          minLength={2}
          autoComplete="nickname"
          placeholder="Ton pseudo"
          aria-describedby="pseudo-aide"
          className="min-w-0 flex-1 rounded-xl border-2 border-slate-200 px-3 py-2 text-sm focus:border-navy focus:outline-none"
        />
        <Button type="submit" variant="dark" disabled={status.state === 'sending'}>
          {status.state === 'sending' ? 'Envoi…' : 'Enregistrer'}
        </Button>
      </div>
      <p id="pseudo-aide" className="text-xs text-slate-500">
        2 à 20 caractères. Évite ton nom complet : le classement est visible par tous.
      </p>
      {status.state === 'error' && <p className="text-sm text-red-700" role="alert">{status.message}</p>}
    </form>
  )
}

export default function ResultsPage({ game, levelId }) {
  const [view, setView] = useState('both')
  const { data: levels } = useAsync(getLevels, [])

  // On mémorise les étoiles obtenues : elles débloquent le niveau suivant
  useEffect(() => {
    if (game) saveProgress(game.level.id, { stars: game.result.stars, score: game.result.score })
  }, [game])

  const r = game?.result
  const paths = game?.distances.paths
  const ai = r ? algorithmMeta(r.ai_algorithm) : null
  const playerRoute = r && { key: 'joueur', cells: routeCells(r.player_order, paths), color: PLAYER_COLOR }
  const aiRoute = r && { key: 'ia', cells: routeCells(r.ai_order, paths), color: ai.color, dashed: view === 'both' }
  const routes = !r ? [] : view === 'player' ? [playerRoute] : view === 'ai' ? [{ ...aiRoute, dashed: false }] : [playerRoute, aiRoute]
  const mainOrder = view === 'ai' ? r?.ai_order : r?.player_order
  const bus = useBusAnimation(routes[0]?.cells.length ?? 0, view)

  if (!game) {
    return (
      <main className="mx-auto max-w-xl px-4 py-10 text-center">
        <p className="text-slate-600">Aucune partie en cours sur ce niveau.</p>
        <Button href={`#/jouer/${levelId ?? 'niveau1'}`} className="mt-4">Jouer ce niveau</Button>
      </main>
    )
  }

  const index = levels?.findIndex((l) => l.id === game.level.id) ?? -1
  const next = index >= 0 ? levels[index + 1] : null

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
      <section aria-labelledby="titre-resultat">
        <div className="mb-3 flex flex-wrap items-end justify-between gap-3">
          <h1 id="titre-resultat" className="text-lg font-semibold text-navy">Résultat · {game.level.label}</h1>
          <div className="flex rounded-xl bg-white p-1 ring-1 ring-slate-200" role="group" aria-label="Trajets affichés">
            {VIEWS.map((v) => (
              <button
                key={v.key}
                type="button"
                aria-pressed={view === v.key}
                onClick={() => setView(v.key)}
                className={`rounded-lg px-3 py-1.5 text-sm font-medium transition focus-visible:outline-2 focus-visible:outline-navy ${
                  view === v.key ? 'bg-navy text-white' : 'text-slate-600 hover:text-navy'
                }`}
              >
                {v.label}
              </button>
            ))}
          </div>
        </div>
        <div className="mx-auto" style={{ maxWidth: 'min(100%, calc(100vh - 12rem))' }}>
          <Grid
            scenario={game.scenario}
            routes={routes}
            ranks={visitRanks(mainOrder)}
            arrivals={arrivalIndexes(mainOrder, paths)}
            t={bus.t}
          />
        </div>
        <Legend
          routes={[
            ...(view !== 'ai' ? [{ label: `Ton trajet (${r.player_length} cases)`, color: PLAYER_COLOR }] : []),
            ...(view !== 'player'
              ? [{ label: `IA · ${r.ai_label} (${r.ai_length} cases)`, color: ai.color, dashed: view === 'both' }]
              : []),
          ]}
        />
      </section>

      <aside className="space-y-5">
        <div className="rounded-2xl bg-white p-5 text-center shadow-sm ring-1 ring-slate-200">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Ton score</p>
          <p className="text-5xl font-bold tabular-nums text-navy">{r.score}</p>
          <Stars count={r.stars} size="text-3xl" />
          <p className="mt-3 text-sm text-slate-700">{r.message}</p>
          <dl className="mt-4 grid grid-cols-2 gap-2 border-t border-slate-100 pt-4 text-sm">
            <div>
              <dt className="text-xs text-slate-500">Ton trajet</dt>
              <dd className="text-lg font-semibold tabular-nums" style={{ color: 'var(--color-player)' }}>{r.player_length} cases</dd>
            </div>
            <div>
              <dt className="text-xs text-slate-500">Meilleur trajet de l'IA</dt>
              <dd className="text-lg font-semibold tabular-nums text-navy">{r.ai_length} cases</dd>
            </div>
          </dl>
          <p className="mt-2 text-xs text-slate-500">
            IA : {r.ai_label}, {r.ai_exact ? 'trajet optimal garanti' : 'meilleur trajet trouvé (sans garantie d’optimum)'}.
            Score = 100 × distance de l'IA ÷ ta distance.
          </p>
        </div>

        <BusControls running={bus.t !== null} finished={bus.finished} onPlay={bus.play} onReset={bus.reset} />

        <SaveScoreForm levelId={game.level.id} order={r.player_order} />

        <div className="flex flex-wrap gap-2">
          <Button variant="ghost" href={`#/jouer/${game.level.id}`}>Rejouer</Button>
          {next && r.stars >= 1 && <Button href={`#/jouer/${next.id}`}>Niveau suivant</Button>}
          <Button variant="ghost" href={`#/observer/${game.level.id}`}>Comment l'IA a fait ?</Button>
        </div>
        {next && r.stars === 0 && (
          <p className="text-xs text-slate-500">Obtiens au moins 1 étoile (score ≥ 75) pour débloquer le niveau suivant.</p>
        )}
        {!r.ai_exact && <HeuristicNote />}
      </aside>
    </main>
  )
}

function HeuristicNote() {
  return (
    <p className="rounded-xl bg-bus-soft p-3 text-xs leading-relaxed text-slate-700">
      Sur ce niveau, la force brute est impossible (trop d'ordres de passage). L'IA se compare donc au meilleur
      trajet trouvé par ses heuristiques : tu peux parfois la battre !
    </p>
  )
}
