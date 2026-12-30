import { useCallback, useSyncExternalStore } from 'react'

export function useMedia(query: string): boolean {
  const subscribe = useCallback(
    (cb: () => void) => {
      const m = matchMedia(query)
      m.addEventListener('change', cb)
      return () => m.removeEventListener('change', cb)
    },
    [query],
  )
  return useSyncExternalStore(subscribe, () => matchMedia(query).matches, () => false)
}

/** People who ask for less motion, or less data, get the still edition of the film. */
export function useStillEdition(): boolean {
  const reduced = useMedia('(prefers-reduced-motion: reduce)')
  const data = useMedia('(prefers-reduced-data: reduce)')
  return reduced || data
}
