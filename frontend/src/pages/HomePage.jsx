// Écran d'accueil : règles du jeu et choix du niveau (déblocage progressif).
import Button from '../components/Button.jsx'
import Stars from '../components/Stars.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { useAsync } from '../hooks/useAsync.js'
import { getLevels } from '../services/scenarioService.js'
import { getProgress, isUnlocked } from '../services/progressService.js'
import { factorialLabel } from '../utils/route.js'

const RULES = [
  { title: 'Pars de l’école', text: 'Le bus jaune démarre à l’école, marquée « É ».' },
  { title: 'Clique les maisons', text: 'Choisis dans quel ordre aller chercher chaque élève.' },
  { title: 'Bats l’IA', text: 'Le bus rentre à l’école. Plus ton trajet est court, plus tu gagnes d’étoiles.' },
]

function LevelCard({ level, unlocked, progress }) {
  return (
    <li className={`flex flex-col rounded-2xl border-2 bg-white p-4 ${unlocked ? 'border-slate-200' : 'border-dashed border-slate-300'}`}>
      <div className="flex items-start justify-between gap-2">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Niveau {level.level}</p>
          <h3 className="text-lg font-bold text-navy">{level.label.split(' · ')[1] ?? level.label}</h3>
        </div>
        {progress ? <Stars count={progress.stars} size="text-lg" /> : null}
      </div>
      <p className="mt-2 text-sm text-slate-600">
        {level.n_students} élèves · grille {level.size} × {level.size}
      </p>
      <p className="text-sm text-slate-600">
        <strong className="tabular-nums text-slate-800">{factorialLabel(level.n_students)}</strong> ordres de passage possibles
      </p>
      {progress && <p className="mt-1 text-sm text-slate-600">Meilleur score : <strong>{progress.score}</strong></p>}
      <div className="mt-auto flex gap-2 pt-4">
        {unlocked ? (
          <Button href={`#/jouer/${level.id}`} className="flex-1">Jouer</Button>
        ) : (
          <p className="flex-1 rounded-xl bg-slate-100 px-3 py-2.5 text-center text-sm text-slate-600">
            🔒 Gagne 1 étoile au niveau {level.level - 1}
          </p>
        )}
        <Button variant="ghost" href={`#/observer/${level.id}`}>Voir l'IA</Button>
      </div>
    </li>
  )
}

export default function HomePage() {
  const { data: levels, error, loading } = useAsync(getLevels, [])
  const progress = getProgress()

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <section className="grid items-center gap-8 lg:grid-cols-[1.2fr_1fr]">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-navy sm:text-4xl">
            Ramène tous les élèves à l'école par le chemin le plus court.
          </h1>
          <p className="mt-3 max-w-xl text-slate-600">
            Chaque matin, le bus scolaire part de l'école, passe chez chaque élève puis revient.
            Dans quel ordre passer pour rouler le moins possible ? Tu joues contre une IA qui
            utilise de vrais algorithmes de recherche.
          </p>
          <div className="mt-5 flex flex-wrap gap-2">
            <Button href="#/jouer/niveau1">Commencer au niveau 1</Button>
            <Button variant="ghost" href="#/comprendre">Comment l'IA réfléchit ?</Button>
          </div>
        </div>
        <ol className="grid gap-3">
          {RULES.map((rule, i) => (
            <li key={rule.title} className="flex gap-3 rounded-2xl bg-white p-4 shadow-sm ring-1 ring-slate-200">
              <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-bus font-bold text-navy">{i + 1}</span>
              <div>
                <p className="font-semibold text-navy">{rule.title}</p>
                <p className="text-sm text-slate-600">{rule.text}</p>
              </div>
            </li>
          ))}
        </ol>
      </section>

      <section aria-labelledby="titre-niveaux" className="mt-10">
        <h2 id="titre-niveaux" className="text-xl font-bold text-navy">Les niveaux</h2>
        <p className="text-sm text-slate-600">Chaque élève en plus multiplie le nombre de trajets possibles.</p>
        {loading && <Loading />}
        {error && <ErrorMessage message={error} />}
        {levels && (
          <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {levels.map((level, i) => (
              <LevelCard key={level.id} level={level} unlocked={isUnlocked(levels, i, progress)} progress={progress[level.id]} />
            ))}
          </ul>
        )}
      </section>
    </main>
  )
}
