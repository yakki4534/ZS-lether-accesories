import type { Finish, Product } from '../data/catalogue'
import { chip } from '../data/media'

interface Props {
  product: Product
  value: string
  onChange: (id: string) => void
  /** Makes the radio group unique on the page. */
  group: string
  /** Show every finish name; otherwise only the chosen one is announced nearby. */
  names?: boolean
}

function Chip({ finish }: { finish: Finish }) {
  const [a, b] = finish.leathers
  return (
    <span className="chip" aria-hidden="true">
      <img src={chip(a)} width="160" height="160" alt="" />
      {b && <img className="chip-second" src={chip(b)} width="160" height="160" alt="" />}
    </span>
  )
}

/** Real radio buttons under leather chips: arrow keys work, and the choice is marked by a rule and by name. */
export function Swatches({ product, value, onChange, group, names = false }: Props) {
  return (
    <fieldset className="swatches" data-names={names || undefined}>
      <legend className="vh">{product.name} finish</legend>
      {product.finishes.map((f) => (
        <label key={f.id} className="swatch">
          <input className="vh" type="radio" name={`${group}-${product.id}`} value={f.id} checked={f.id === value} onChange={() => onChange(f.id)} />
          <Chip finish={f} />
          <span className={names ? 'swatch-name' : 'vh'}>{f.name}</span>
        </label>
      ))}
    </fieldset>
  )
}
