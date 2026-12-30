import { useEffect, useRef, useState } from 'react'

interface Shot {
  src: string
  srcSet?: string | undefined
  alt: string
}
interface Props extends Shot {
  sizes: string
  size?: number
  /** The first picture on a page: load it at once and never hide it. */
  first?: boolean
  /** A smaller copy that is probably here already, shown until the full picture arrives. */
  low?: string
  className?: string
}

/** A product picture that dissolves into the next when its colour changes, instead of blinking while it loads. */
export function Photo({ src, srcSet, alt, sizes, size = 1100, first = false, low, className = '' }: Props) {
  const [shown, setShown] = useState<Shot>({ src, srcSet, alt })
  const [under, setUnder] = useState<Shot | null>(null)
  const [arrived, setArrived] = useState(first && !low)
  const top = useRef<HTMLImageElement>(null)

  useEffect(() => {
    if (src === shown.src) return
    let live = true
    const next = new Image()
    next.sizes = sizes
    if (srcSet) next.srcset = srcSet
    next.src = src
    const swap = () => {
      if (!live) return
      setUnder(shown)
      setShown({ src, srcSet, alt })
    }
    next.decode().then(swap, swap)
    return () => {
      live = false
    }
  }, [src, srcSet, alt, sizes, shown])

  useEffect(() => {
    if (top.current?.complete) setArrived(true)
  }, [])

  return (
    <span className={`photo ${className}`} data-waiting={(!arrived && !low) || undefined} style={!arrived && low ? { backgroundImage: `url(${low})` } : undefined}>
      {under && <img src={under.src} srcSet={under.srcSet} sizes={sizes} width={size} height={size} alt="" aria-hidden="true" />}
      <img
        key={shown.src}
        ref={top}
        className={under ? 'photo-in' : undefined}
        src={shown.src}
        srcSet={shown.srcSet}
        sizes={sizes}
        width={size}
        height={size}
        loading={first ? 'eager' : 'lazy'}
        fetchPriority={first ? 'high' : 'auto'}
        decoding={first ? 'sync' : 'async'}
        alt={shown.alt}
        onLoad={() => setArrived(true)}
        onAnimationEnd={() => setUnder(null)}
      />
    </span>
  )
}
