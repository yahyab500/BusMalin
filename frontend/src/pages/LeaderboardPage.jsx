// Classement : les 10 meilleures parties de chaque niveau.
import Button from '../components/Button.jsx'
import LevelPicker from '../components/LevelPicker.jsx'
import Stars from '../components/Stars.jsx'
import { ErrorMessage, Loading } from '../components/Status.jsx'
import { useAsync } from '../hooks/useAsync.js'
import { getLeaderboard } from '../services/gameService.js'
import { getLevels } from '../services/scenarioService.js'

const formatDate = (iso) => new Date(iso).toLocaleDateString('fr-FR', { day: 'numeric', month: 'short' })

export default function LeaderboardPage({ levelId, navigate }) {
  const levels = useAsync(getLevels, [])
  const board = useAsync(() => getLeaderboard(levelId), [levelId])
  const label = levels.data?.find((l) => l.id === levelId)?.label ?? levelId

  return (
    <main className="mx-auto grid max-w-6xl gap-6 px-4 py-6 lg:grid-cols-[1fr_22rem]">
      <section aria-labelledby="titre-classement">
        <h1 id="titre-classement" className="text-lg font-semibold text-navy">Classement · {label}</h1>
        <p className="mb-4 text-sm text-slate-600">Score = 100 × distance de l'IA ÷ distance du joueur. 100 = aussi bien que l'IA.</p>
        {board.loading && <Loading />}
        {board.error && <ErrorMessage message={board.error} />}
        {board.data && board.data.length === 0 && (
          <div className="rounded-2xl bg-white p-8 text-center ring-1 ring-slate-200">
            <p className="text-slate-600">Aucune partie enregistrée sur ce niveau. Sois le premier !</p>
            <Button href={`#/jouer/${levelId}`} className="mt-4">Jouer ce niveau</Button>
          </div>
        )}
        {board.data?.length > 0 && (
          <div className="overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-500">
                <tr>
                  <th scope="col" className="px-4 py-3">Rang</th>
                  <th scope="col" className="px-4 py-3">Pseudo</th>
                  <th scope="col" className="px-4 py-3 text-right">Score</th>
                  <th scope="col" className="px-4 py-3">Étoiles</th>
                  <th scope="col" className="px-4 py-3 text-right">Distance</th>
                  <th scope="col" className="hidden px-4 py-3 sm:table-cell">Date</th>
                </tr>
              </thead>
              <tbody>
                {board.data.map((s, i) => (
                  <tr key={s.id} className="border-b border-slate-100 last:border-0">
                    <td className="px-4 py-3 font-semibold tabular-nums text-navy">{i + 1}</td>
                    <td className="px-4 py-3 font-medium">{s.pseudo}</td>
                    <td className="px-4 py-3 text-right font-semibold tabular-nums">{s.score}</td>
                    <td className="px-4 py-3"><Stars count={s.stars} size="text-base" /></td>
                    <td className="px-4 py-3 text-right tabular-nums text-slate-600">{s.player_length} cases</td>
                    <td className="hidden px-4 py-3 text-slate-500 sm:table-cell">{formatDate(s.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <aside className="space-y-4">
        {levels.data && <LevelPicker levels={levels.data} selected={levelId} onSelect={(id) => navigate(`/classement/${id}`)} />}
        <Button href={`#/jouer/${levelId}`} className="w-full">Jouer ce niveau</Button>
      </aside>
    </main>
  )
}
