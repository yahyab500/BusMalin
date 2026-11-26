/** Messages d'attente et d'erreur, identiques sur tous les écrans. */
export function Loading({ label = 'Chargement…' }) {
  return <p className="py-10 text-center text-slate-500" role="status">{label}</p>
}

export function ErrorMessage({ message }) {
  return (
    <div role="alert" className="mx-auto my-6 max-w-xl rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
      <p className="font-semibold">Une erreur est survenue</p>
      <p className="mt-1">{message}</p>
    </div>
  )
}
