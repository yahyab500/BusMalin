/** Choix du niveau. levels : [{ key, label, nStudents }]. */
export default function LevelPicker({ levels, selected, onSelect }) {
  return (
    <div>
      <h2 className="mb-2 text-sm font-semibold text-navy">Niveau</h2>
      <div className="grid grid-cols-2 gap-2">
        {levels.map((l) => {
          const active = l.key === selected
          return (
            <button
              key={l.key}
              type="button"
              onClick={() => onSelect(l.key)}
              aria-pressed={active}
              className={`rounded-lg border-2 px-3 py-2 text-left text-sm transition ${
                active ? 'border-navy bg-navy text-white' : 'border-slate-200 bg-white hover:border-slate-300'
              }`}
            >
              <span className="block font-semibold">{l.label.split(' · ')[0]}</span>
              <span className={active ? 'text-slate-300' : 'text-slate-500'}>{l.nStudents} élèves</span>
            </button>
          )
        })}
      </div>
    </div>
  )
}
