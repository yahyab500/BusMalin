const STYLES = {
  primary: 'bg-bus text-navy shadow-sm hover:brightness-95',
  dark: 'bg-navy text-white hover:bg-navy-soft',
  ghost: 'border-2 border-slate-200 bg-white text-slate-700 hover:border-slate-300',
}

const BASE =
  'inline-flex items-center justify-center rounded-xl px-4 py-2.5 text-sm font-semibold transition ' +
  'focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-navy ' +
  'disabled:cursor-not-allowed disabled:opacity-50'

/** Bouton ou lien stylé. Avec href, c'est un lien ; sinon un bouton. */
export default function Button({ variant = 'primary', href, className = '', ...props }) {
  const classes = `${BASE} ${STYLES[variant]} ${className}`
  return href ? <a href={href} className={classes} {...props} /> : <button type="button" className={classes} {...props} />
}
