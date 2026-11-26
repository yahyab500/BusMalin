export default function Header() {
  return (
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
  )
}
