import { about, aboutPictures, type AboutPicture, type AboutPictureId, type Passage } from '../data/about'
import { altText, getFinish, getProduct } from '../data/catalogue'
import { still, stillSet } from '../data/media'
import { useStillEdition } from '../lib/hooks'
import { Arrow } from './Icons'

const { start, everyday, choosing, detail, philosophy, future } = about.story

/** About us. All the words and picture choices are in src/data/about.ts. */
export function About() {
  // The movement is CSS alone, tied to the scroll position. Everything is in place and readable without it.
  const stay = useStillEdition()
  return (
    <article className="about" aria-labelledby="page-title" data-stay={stay || undefined}>
      <section className="about-open" data-scene={hasScene('opening')}>
        <div className="about-open-copy">
          <h1 className="display-1" id="page-title" tabIndex={-1}>
            {about.title[0]}
            <br />
            {about.title[1]}
          </h1>
          <p className="lede">{about.lede}</p>
          {about.notice && <p className="notice">{about.notice}</p>}
        </div>
        <Shot id="opening" sizes="(min-width: 760px) 64vw, 130vw" first />
      </section>

      <section className="about-start" aria-labelledby="about-start" data-scene={hasScene('start')}>
        <Shot id="start" sizes="(min-width: 760px) 58vw, 100vw" />
        <Words passage={start} id="about-start" />
      </section>

      <section className="about-everyday" aria-labelledby="about-everyday" data-scene={hasScene('everyday')}>
        <Shot id="everyday" sizes="(min-width: 760px) 66vw, 120vw" />
        <Words passage={everyday} id="about-everyday" />
      </section>

      <section className="about-choosing" aria-labelledby="about-choosing" data-scene={hasScene('choosing')}>
        <Shot id="choosing" sizes="(min-width: 760px) 66vw, 100vw" passing />
        <Words passage={choosing} id="about-choosing">
          <a className="link settle" href={choosing.link.href}>
            {choosing.link.label} <Arrow />
          </a>
        </Words>
      </section>

      <section className="about-detail" aria-labelledby="about-detail">
        <Shot id="detailHandle" sizes="(min-width: 760px) 42vw, 100vw" />
        <Words passage={detail} id="about-detail" />
        <Shot id="detailZip" sizes="(min-width: 760px) 50vw, 80vw" />
      </section>

      <section className="about-philosophy" aria-labelledby="about-philosophy">
        <Words passage={philosophy} id="about-philosophy" />
      </section>

      <section className="about-future" aria-labelledby="about-future" data-scene={hasScene('closing')}>
        <Words passage={future} id="about-future">
          <a className="btn btn-dark settle" href={future.link.href}>
            {future.link.label}
          </a>
        </Words>
        <Shot id="closing" sizes="100vw" />
      </section>
    </article>
  )
}

function Words({ passage, id, children }: { passage: Passage; id: string; children?: React.ReactNode }) {
  return (
    <div className="about-words">
      <h2 className="display-2 settle" id={id}>
        {passage.title}
      </h2>
      {passage.text.map((t) => (
        <p className="lede settle" key={t}>
          {t}
        </p>
      ))}
      {children}
    </div>
  )
}

const choice = (id: AboutPictureId): AboutPicture => aboutPictures[id]
const hasScene = (id: AboutPictureId) => (choice(id).wide ? true : undefined)

interface ShotProps {
  id: AboutPictureId
  sizes: string
  /** On screen when the page opens, so it is fetched at once. */
  first?: boolean
  /** Grows very slightly inside its frame as it goes by. */
  passing?: boolean
}
/** A full-width scene when there is one, otherwise the product photograph. */
function Shot({ id, sizes, first = false, passing = false }: ShotProps) {
  const { still: s, alt, wide, tall } = choice(id)
  const product = getProduct(s.product)
  const common = {
    alt: alt ?? altText(product, getFinish(product, s.finish), s.shot),
    loading: first ? 'eager' : 'lazy',
    fetchPriority: first ? 'high' : 'auto',
    decoding: 'async',
  } as const
  return (
    <div className="shot" data-picture={id} data-passing={passing || undefined}>
      {wide ? (
        <picture>
          {tall && <source media="(min-width: 760px)" srcSet={wide.src} width={wide.width} height={wide.height} />}
          <img src={(tall ?? wide).src} width={(tall ?? wide).width} height={(tall ?? wide).height} {...common} />
        </picture>
      ) : (
        <img src={still(s.product, s.finish, s.shot, 1100)} srcSet={stillSet(s.product, s.finish, s.shot)} sizes={sizes} width="1100" height="1100" {...common} />
      )}
    </div>
  )
}
