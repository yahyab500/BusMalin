// « Comment ça marche ? » : les algorithmes de l'IA expliqués simplement.
import Button from '../components/Button.jsx'
import { ALGORITHMS, PATHFINDING } from '../constants/algorithms.js'
import { useAsync } from '../hooks/useAsync.js'
import { getPathfinding } from '../services/scenarioService.js'
import { factorialLabel } from '../utils/route.js'

const GROWTH = [5, 8, 9, 12, 18, 20]

function Card({ title, family, complexity, exact, color, children }) {
  return (
    <article className="flex flex-col rounded-2xl bg-white p-4 ring-1 ring-slate-200">
      <div className="flex items-center gap-2">
        {color && <span className="h-3 w-3 shrink-0 rounded-full" style={{ background: color }} aria-hidden="true" />}
        <h3 className="font-bold text-navy">{title}</h3>
      </div>
      <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-slate-500">{family}</p>
      <p className="mt-2 flex-1 text-sm leading-relaxed text-slate-700">{children}</p>
      <dl className="mt-3 flex flex-wrap gap-x-4 gap-y-1 border-t border-slate-100 pt-3 text-xs text-slate-600">
        <div><dt className="inline">Complexité : </dt><dd className="inline font-semibold">{complexity}</dd></div>
        {exact !== undefined && (
          <div><dt className="inline">Résultat : </dt><dd className="inline font-semibold">{exact ? 'optimal garanti' : 'approché'}</dd></div>
        )}
      </dl>
    </article>
  )
}

function Section({ id, step, title, intro, children }) {
  return (
    <section aria-labelledby={id} className="mt-10">
      <p className="text-xs font-semibold uppercase tracking-wide text-player">{step}</p>
      <h2 id={id} className="text-xl font-bold text-navy">{title}</h2>
      {intro && <p className="mt-1 max-w-3xl text-sm leading-relaxed text-slate-600">{intro}</p>}
      <div className="mt-4">{children}</div>
    </section>
  )
}

export default function LearnPage() {
  const search = useAsync(() => getPathfinding('niveau2'), [])

  return (
    <main className="mx-auto max-w-6xl px-4 py-8">
      <h1 className="text-3xl font-bold tracking-tight text-navy">Comment l'IA trouve le trajet le plus court</h1>
      <p className="mt-2 max-w-3xl text-slate-600">
        Le ramassage scolaire est un exemple du <strong>problème du voyageur de commerce</strong> (TSP) : passer une
        fois par chaque point et revenir au départ, en parcourant la plus petite distance. C'est un problème
        NP-difficile : on ne connaît aucune méthode rapide qui donne toujours la meilleure réponse.
      </p>

      <Section id="t-explosion" step="Pourquoi c'est difficile" title="Le nombre de trajets explose"
        intro="Avec N élèves, il y a N! ordres de passage possibles (N × (N−1) × … × 1). Ajouter un seul élève multiplie ce nombre.">
        <div className="max-w-md overflow-x-auto rounded-2xl bg-white ring-1 ring-slate-200">
          <table className="w-full text-sm">
            <thead className="border-b border-slate-200 text-left text-xs uppercase tracking-wide text-slate-500">
              <tr><th scope="col" className="px-4 py-2">Élèves</th><th scope="col" className="px-4 py-2 text-right">Ordres possibles</th></tr>
            </thead>
            <tbody>
              {GROWTH.map((n) => (
                <tr key={n} className="border-b border-slate-100 last:border-0">
                  <td className="px-4 py-2 font-semibold">{n}</td>
                  <td className="px-4 py-2 text-right tabular-nums">{factorialLabel(n)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>

      <Section id="t-chemins" step="Étape 1 · Recherche de chemin" title="Mesurer les distances dans le quartier"
        intro="Le quartier est un graphe : chaque case libre est un nœud, relié à ses 4 voisines. On calcule le plus court chemin entre l'école et chaque maison, et entre chaque paire de maisons. Cela donne la matrice des distances utilisée par l'étape 2.">
        <div className="grid gap-4 md:grid-cols-2">
          {PATHFINDING.map((a) => (
            <Card key={a.key} title={a.label} family={a.family} complexity={a.complexity}>{a.principle}</Card>
          ))}
        </div>
        {search.data && (
          <p className="mt-3 rounded-xl bg-bus-soft p-3 text-sm text-slate-700">
            Mesuré en direct sur le niveau 2 ({search.data.pairs} paires de points) : BFS explore{' '}
            <strong className="tabular-nums">{search.data.bfs_explored.toLocaleString('fr-FR')}</strong> cases, A* seulement{' '}
            <strong className="tabular-nums">{search.data.astar_explored.toLocaleString('fr-FR')}</strong>,
            {search.data.same_distances ? ' pour exactement les mêmes distances.' : ' mais les distances diffèrent (à vérifier).'}
          </p>
        )}
      </Section>

      <Section id="t-ordre" step="Étape 2 · Ordre de passage" title="Choisir dans quel ordre passer"
        intro="Avec la matrice des distances, quatre algorithmes cherchent l'ordre de passage le plus court. Ils vont du plus simple au plus garanti.">
        <div className="grid gap-4 md:grid-cols-2">
          {Object.entries(ALGORITHMS).map(([key, a]) => (
            <Card key={key} title={a.label} family={a.family} complexity={a.complexity} exact={a.exact} color={a.color}>
              {a.principle}
            </Card>
          ))}
        </div>
        <Button variant="ghost" href="#/observer/niveau2" className="mt-4">Comparer les 4 algorithmes sur un niveau</Button>
      </Section>

      <Section id="t-score" step="Ton score" title="Comment on te compare à l'IA"
        intro="Score = 100 × distance de l'IA ÷ ta distance. Jusqu'à 9 élèves, l'IA utilise la force brute : son trajet est le meilleur possible. Au-delà, elle garde le meilleur trajet trouvé par ses heuristiques, et tu peux la battre.">
        <ul className="flex flex-wrap gap-3 text-sm">
          <li className="rounded-xl bg-white px-4 py-2 ring-1 ring-slate-200">★★★ score ≥ 100</li>
          <li className="rounded-xl bg-white px-4 py-2 ring-1 ring-slate-200">★★ score ≥ 90</li>
          <li className="rounded-xl bg-white px-4 py-2 ring-1 ring-slate-200">★ score ≥ 75</li>
        </ul>
      </Section>

      <Section id="t-ethique" step="Éthique" title="Ce que l'IA ne décide pas seule">
        <ul className="grid gap-3 text-sm leading-relaxed text-slate-700 md:grid-cols-3">
          <li className="rounded-2xl bg-white p-4 ring-1 ring-slate-200">
            <strong className="text-navy">Le plus court n'est pas toujours le plus juste.</strong> Le premier élève récupéré
            reste longtemps à bord. Le mode Équitable choisit le sens de parcours qui réduit ce temps, sans rallonger la tournée.
          </li>
          <li className="rounded-2xl bg-white p-4 ring-1 ring-slate-200">
            <strong className="text-navy">Des données personnelles à protéger.</strong> Un vrai service connaîtrait l'adresse
            des enfants. Ici, les maisons sont fictives et le classement ne demande qu'un pseudo.
          </li>
          <li className="rounded-2xl bg-white p-4 ring-1 ring-slate-200">
            <strong className="text-navy">Une IA explicable.</strong> Chaque trajet indique l'algorithme utilisé, son temps de
            calcul et s'il est garanti optimal ou seulement approché.
          </li>
        </ul>
      </Section>
    </main>
  )
}
