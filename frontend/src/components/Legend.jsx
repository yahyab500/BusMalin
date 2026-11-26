const ITEMS = [
  { label: 'École (É)', swatch: 'h-3 w-3 rounded bg-bus' },
  { label: "Maison d'un élève", swatch: 'h-3 w-3 rounded-full border-2 border-navy bg-white' },
  { label: 'Ordre de passage', swatch: 'h-3 w-3 rounded-full bg-bus' },
  { label: 'Immeuble (infranchissable)', swatch: 'h-3 w-3 rounded bg-navy' },
]

export default function Legend() {
  return (
    <ul className="mt-3 flex flex-wrap gap-x-5 gap-y-1 text-xs text-slate-600">
      {ITEMS.map((item) => (
        <li key={item.label} className="flex items-center gap-1.5">
          <span className={`inline-block ${item.swatch}`} aria-hidden="true" />
          {item.label}
        </li>
      ))}
    </ul>
  )
}
