import type { Product } from '../data/catalogue'

const CARD = { w: 85.6, h: 54, r: 3.2 }

/** A pair of handles seen from the front, rising `lift` above the body at `height`. */
const arch = (w: number, height: number, base: number, lift: number, from: number) => {
  const [l, r, y] = [w * from, w * (1 - from), base - height]
  return `M${l} ${y}V${y - lift * 0.35}Q${l} ${y - lift} ${w / 2} ${y - lift}Q${r} ${y - lift} ${r} ${y - lift * 0.35}V${y}`
}

/** A true-to-scale line drawing, generated from the catalogue dimensions, with a bank card for reference. */
export function SizeDrawing({ product }: { product: Product }) {
  const { shape, width: w, height: h, radius: r } = product.outline
  const gap = Math.max(w * 0.06, 12)
  const lift = shape === 'bag' || shape === 'frame' ? h * 0.36 : shape === 'brief' ? h * 0.16 : 0 // room for the handles
  const total = { w: w + gap + CARD.w, h: Math.max(h + lift, CARD.h) }
  const pad = total.w * 0.01
  const base = total.h
  const inset = w * 0.022 + 1.6
  return (
    <svg
      className="drawing"
      viewBox={`${-pad} ${-pad} ${total.w + pad * 2} ${total.h + pad * 2}`}
      style={{ aspectRatio: `${total.w} / ${total.h}` }}
      role="img"
      aria-label={`${product.name} drawn to scale beside a bank card, ${CARD.w} by ${CARD.h} millimetres`}
    >
      <g className="drawing-piece">
        {shape === 'loop' ? (
          <>
            <circle cx={16} cy={base - h / 2} r={15} />
            <path d={`M26 ${base - h / 2 - 4}H52C70 ${base - h / 2 - 4} 78 ${base - h} ${w - 24} ${base - h}A24 24 0 0 1 ${w - 24} ${base}C78 ${base} 70 ${base - h / 2 + 4} 52 ${base - h / 2 + 4}H26Z`} />
          </>
        ) : shape === 'strap' ? (
          <>
            <path d={`M${w} ${base - h}H40V${base}H${w}`} />
            <rect x={1} y={base - h - 4} width={40} height={h + 8} rx={9} />
            <path className="stitch" d={`M${w} ${base - h + 3.4}H46V${base - 3.4}H${w}`} />
          </>
        ) : shape === 'watch' ? (
          <>
            {/* the buckle half, then the longer half with the holes */}
            <path d={`M78 ${base - h}L12 ${base - h + 2}V${base - 2}L78 ${base}Z`} />
            <rect x={1} y={base - h - 1} width={12} height={h + 2} rx={3} />
            <path d={`M84 ${base - h}L${w - 8} ${base - h + 2}Q${w} ${base - h + 4} ${w} ${base - h / 2}Q${w} ${base - 4} ${w - 8} ${base - 2}L84 ${base}Z`} />
            {Array.from({ length: 7 }, (_, i) => (
              <circle key={i} cx={w - 20 - i * 7} cy={base - h / 2} r={1} />
            ))}
          </>
        ) : shape === 'frame' ? (
          <>
            <path d={`M0 ${base - 14}Q${w * 0.02} ${base - h * 0.55} ${w * 0.06} ${base - h + 16}H${w * 0.94}Q${w * 0.98} ${base - h * 0.55} ${w} ${base - 14}Q${w} ${base} ${w - 14} ${base}H14Q0 ${base} 0 ${base - 14}Z`} />
            <rect x={w * 0.045} y={base - h} width={w * 0.91} height={16} rx={5} />
            <path d={arch(w, h, base, lift, 0.32)} />
          </>
        ) : (
          <>
            <path d={`M0 ${base - 4}V${base - h + r}A${r} ${r} 0 0 1 ${r} ${base - h}H${w - r}A${r} ${r} 0 0 1 ${w} ${base - h + r}V${base - 4}Q${w} ${base} ${w - 4} ${base}H4Q0 ${base} 0 ${base - 4}Z`} />
            <rect className="stitch" x={inset} y={base - h + inset} width={w - inset * 2} height={h - inset * 2} rx={Math.max(2, r - inset)} />
            {shape === 'bag' && <path d={arch(w, h * 0.72, base, lift + h * 0.28, 0.3)} />}
            {shape === 'brief' && (
              <>
                <path d={`M0 ${base - h * 0.5}L${w * 0.42} ${base - h * 0.42}H${w * 0.58}L${w} ${base - h * 0.5}`} />
                <rect x={w * 0.47} y={base - h * 0.47} width={w * 0.06} height={h * 0.09} rx={4} />
                <path d={`M${w * 0.34} ${base - h}V${base - h - lift * 0.4}Q${w * 0.34} ${base - h - lift} ${w * 0.4} ${base - h - lift}H${w * 0.6}Q${w * 0.66} ${base - h - lift} ${w * 0.66} ${base - h - lift * 0.4}V${base - h}`} />
              </>
            )}
          </>
        )}
      </g>
      <rect className="drawing-card" x={w + gap} y={base - CARD.h} width={CARD.w} height={CARD.h} rx={CARD.r} />
      <rect className="drawing-chip" x={w + gap + 9} y={base - CARD.h + 19} width={12} height={9.5} rx={1.6} />
    </svg>
  )
}
