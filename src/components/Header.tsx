import { useSyncExternalStore } from 'react'
import { countItems } from '../lib/bag'
import { useBag } from '../lib/store'
import { getTone, onTone } from '../lib/tone'
import { Mark } from './Icons'

export function Lockup() {
  return (
    <span className="lockup">
      <Mark className="lockup-mark" />
      <span className="lockup-words">
        <span className="lockup-zs">ZS Leather</span> <span className="lockup-acc">Accessories</span>
      </span>
    </span>
  )
}

export function Header({ onBag, home }: { onBag: () => void; home: boolean }) {
  const stage = useSyncExternalStore(onTone, getTone, getTone)
  const count = countItems(useBag())
  return (
    <header className="header" data-tone={home ? stage : 'solid'}>
      <a className="header-home" href="#top" aria-label="ZS Leather Accessories, home">
        <Lockup />
      </a>
      <nav className="header-nav" aria-label="Shop">
        <a className="header-link" href="#collection">
          Collection
        </a>
        <button className="header-link" type="button" onClick={onBag} aria-haspopup="dialog">
          Bag <span className="num header-count">{count}</span>
          <span className="vh">{count === 1 ? ' item' : ' items'}</span>
        </button>
      </nav>
    </header>
  )
}
