import { useCallback, useEffect, useRef, useState } from 'react'

const MS_PER_CELL = 110

/**
 * Animation du bus le long d'un trajet.
 * Renvoie t (position du bus en nombre de cases, ou null si le bus est à l'arrêt),
 * play() pour lancer, reset() pour revenir à l'état initial, et finished.
 */
export function useBusAnimation(nCells, resetKey) {
  const [t, setT] = useState(null)
  const frame = useRef(null)
  const last = Math.max(nCells - 1, 0)

  const reset = useCallback(() => {
    cancelAnimationFrame(frame.current)
    setT(null)
  }, [])

  // On remet le bus à l'école quand le trajet change (autre niveau ou autre algorithme)
  useEffect(() => reset, [resetKey, reset])

  const play = useCallback(() => {
    cancelAnimationFrame(frame.current)
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      setT(last)
      return
    }
    const start = performance.now()
    const duration = last * MS_PER_CELL
    const tick = (now) => {
      const progress = Math.max(0, Math.min((now - start) / duration, 1))
      setT(progress * last)
      if (progress < 1) frame.current = requestAnimationFrame(tick)
    }
    frame.current = requestAnimationFrame(tick)
  }, [last])

  return { t, play, reset, finished: t !== null && t >= last }
}
