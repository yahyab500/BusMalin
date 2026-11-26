const BASE_ITEMS = [
  { label: 'École (É)', swatch: 'h-3 w-3 rounded bg-bus' },
  { label: "Maison d'un élève", swatch: 'h-3 w-3 rounded-full border-2 border-navy bg-white' },
  { label: 'Ordre de passage', swatch: 'h-3 w-3 rounded-full bg-bus' },
  { label: 'Immeuble (infranchissable)', swatch: 'h-3 w-3 rounded bg-navy' },
]

/** Légende de la grille. routes : [{ label, color, dashed }] pour les trajets affichés. */
export default function Legend({ routes = [] }) {
  return (
    <ul className="mt-3 flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-600">
      {routes.map((r) => (
        <li key={r.label} className="flex items-center gap-1.5">
          <svg width="22" height="8" aria-hidden="true">
            <line x1="1" y1="4" x2="21" y2="4" stroke={r.color} strokeWidth="4" strokeLinecap="round"
              strokeDasharray={r.dashed ? '5 4' : undefined} />
          </svg>
          {r.label}
        </li>
      ))}
      {BASE_ITEMS.map((item) => (
        <li key={item.label} className="flex items-center gap-1.5">
          <span className={`inline-block ${item.swatch}`} aria-hidden="true" />
          {item.label}
        </li>
      ))}
    </ul>
  )
}
