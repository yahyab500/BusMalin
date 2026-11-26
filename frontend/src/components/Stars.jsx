/** Étoiles obtenues (0 à 3). Le nombre est aussi annoncé en texte pour les lecteurs d'écran. */
export default function Stars({ count, size = 'text-2xl' }) {
  return (
    <span className={`inline-flex gap-0.5 ${size}`} role="img" aria-label={`${count} étoile${count > 1 ? 's' : ''} sur 3`}>
      {[1, 2, 3].map((i) => (
        <span key={i} aria-hidden="true" className={i <= count ? 'text-bus' : 'text-slate-300'}>★</span>
      ))}
    </span>
  )
}
