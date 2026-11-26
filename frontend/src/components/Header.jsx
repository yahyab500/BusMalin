const LINKS = [
  { page: '', href: '#/', label: 'Accueil' },
  { page: 'observer', href: '#/observer/niveau1', label: "Observer l'IA" },
  { page: 'classement', href: '#/classement/niveau1', label: 'Classement' },
  { page: 'comprendre', href: '#/comprendre', label: 'Comment ça marche ?' },
]

/** En-tête et menu de navigation. current : page affichée (pour marquer le lien actif). */
export default function Header({ current }) {
  return (
    <header className="bg-navy text-white">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-x-6 gap-y-3 px-4 py-4">
        <a href="#/" className="flex items-center gap-3 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-bus">
          <img src="/bus.svg" alt="" className="h-9 w-9" />
          <div>
            <p className="text-xl font-bold tracking-tight">BusMalin</p>
            <p className="text-sm text-slate-300">Le jeu d'optimisation du ramassage scolaire</p>
          </div>
        </a>
        <nav aria-label="Menu principal">
          <ul className="flex flex-wrap gap-1 text-sm font-medium">
            {LINKS.map((link) => {
              const active = link.page === current
              return (
                <li key={link.page}>
                  <a
                    href={link.href}
                    aria-current={active ? 'page' : undefined}
                    className={`block rounded-lg px-3 py-2 transition focus-visible:outline-2 focus-visible:outline-bus ${
                      active ? 'bg-white/15 text-white' : 'text-slate-300 hover:bg-white/10 hover:text-white'
                    }`}
                  >
                    {link.label}
                  </a>
                </li>
              )
            })}
          </ul>
        </nav>
      </div>
      <div className="h-1.5 bg-bus" />
    </header>
  )
}
