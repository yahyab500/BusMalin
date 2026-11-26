/** Choix du niveau. levels : [{ id, label, n_students }]. */
export default function LevelPicker({ levels, selected, onSelect, title = 'Niveau' }) {
  return (
    <div>
      <h2 className="mb-2 text-sm font-semibold text-navy">{title}</h2>
      <div className="grid grid-cols-2 gap-2">
        {levels.map((l) => {
          const active = l.id === selected
          return (
            <button
              key={l.id}
              type="button"
              onClick={() => onSelect(l.id)}
              aria-pressed={active}
              className={`rounded-lg border-2 px-3 py-2 text-left text-sm transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-navy ${
                active ? 'border-navy bg-navy text-white' : 'border-slate-200 bg-white hover:border-slate-300'
              }`}
            >
              <span className="block font-semibold">{l.label.split(' · ')[0]}</span>
              <span className={active ? 'text-slate-300' : 'text-slate-500'}>{l.n_students} élèves</span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
