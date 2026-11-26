import { useCallback, useEffect, useState } from 'react'

/**
 * Navigation très simple par l'adresse : #/jouer/niveau1 → { page: 'jouer', param: 'niveau1' }.
 * Le bouton « Retour » du navigateur fonctionne, et aucune bibliothèque n'est nécessaire.
 */
function parse() {
  const [page = '', param = null] = window.location.hash.replace(/^#\/?/, '').split('/')
  return { page, param: param && decodeURIComponent(param) }
}

export function useHashRoute() {
  const [route, setRoute] = useState(parse)

  useEffect(() => {
    const onChange = () => {
      setRoute(parse())
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', onChange)
    return () => window.removeEventListener('hashchange', onChange)
  }, [])

  const navigate = useCallback((path) => {
    window.location.hash = path
  }, [])

  return { ...route, navigate }
}
