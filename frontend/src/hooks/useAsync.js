import { useEffect, useState } from 'react'

/**
 * Charge une donnée asynchrone (appel à un service) et suit son état.
 * Renvoie { data, error, loading }. Relance le chargement quand deps change.
 */
export function useAsync(load, deps) {
  const [state, setState] = useState({ data: null, error: null, loading: true })

  useEffect(() => {
    let cancelled = false
    setState((s) => ({ ...s, error: null, loading: true }))
    load()
      .then((data) => !cancelled && setState({ data, error: null, loading: false }))
      .catch((error) => !cancelled && setState({ data: null, error: error.message, loading: false }))
    return () => {
      cancelled = true
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return state
}
