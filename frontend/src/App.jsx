// Point d'entrée de l'interface : choisit la page à afficher selon l'adresse (#/jouer/niveau1…).
import { useState } from 'react'
import Header from './components/Header.jsx'
import { useHashRoute } from './hooks/useHashRoute.js'
import HomePage from './pages/HomePage.jsx'
import LeaderboardPage from './pages/LeaderboardPage.jsx'
import LearnPage from './pages/LearnPage.jsx'
import ObservePage from './pages/ObservePage.jsx'
import PlayPage from './pages/PlayPage.jsx'
import ResultsPage from './pages/ResultsPage.jsx'

export default function App() {
  const { page, param, navigate } = useHashRoute()
  // Résultat de la dernière partie, transmis de l'écran Défi à l'écran Résultats
  const [lastGame, setLastGame] = useState(null)

  const finishGame = (game) => {
    setLastGame(game)
    navigate(`/resultat/${game.level.id}`)
  }

  let content
  switch (page) {
    case 'jouer':
      content = <PlayPage key={param} levelId={param ?? 'niveau1'} onFinish={finishGame} />
      break
    case 'resultat':
      content = <ResultsPage game={lastGame?.level.id === param ? lastGame : null} levelId={param} />
      break
    case 'observer':
      content = <ObservePage levelId={param ?? 'niveau1'} navigate={navigate} />
      break
    case 'classement':
      content = <LeaderboardPage levelId={param ?? 'niveau1'} navigate={navigate} />
      break
    case 'comprendre':
      content = <LearnPage />
      break
    default:
      content = <HomePage />
  }

  return (
    <div className="min-h-screen">
      <Header current={page} />
      {content}
      <footer className="mx-auto max-w-6xl px-4 pb-8 pt-4 text-xs text-slate-500">
        BusMalin · Projet du module « Introduction et éthique de l'IA » (EMSI) · Yahya Boujabit, Ihssane Fouah, Sdaq Rayane
      </footer>
    </div>
  )
}
