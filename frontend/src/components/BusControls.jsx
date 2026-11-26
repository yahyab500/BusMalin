/** Boutons « Lancer le bus » et « Réinitialiser ». */
export default function BusControls({ running, finished, onPlay, onReset }) {
  return (
    <div className="flex gap-2">
      <button
        type="button"
        onClick={onPlay}
        className="flex-1 rounded-xl bg-bus px-4 py-3 font-semibold text-navy shadow-sm transition hover:brightness-95 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-navy"
      >
        {finished ? 'Relancer le bus' : 'Lancer le bus'}
      </button>
      {running && (
        <button
          type="button"
          onClick={onReset}
          className="rounded-xl border-2 border-slate-200 bg-white px-4 py-3 text-sm font-semibold text-slate-700 hover:border-slate-300"
        >
          Réinitialiser
        </button>
      )}
    </div>
  )
}
