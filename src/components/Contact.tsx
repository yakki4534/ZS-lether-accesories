import { useEffect, useRef, useState, type SyntheticEvent } from 'react'
import { findProduct, products } from '../data/catalogue'
import { categories, contact, questions } from '../data/contact'
import { still } from '../data/media'
import { asksForPiece, emptyEnquiry, FIELDS, sizingHint, UNSURE, validateEnquiry, type Enquiry, type Field } from '../lib/enquiry'

const FIELD_NAMES: Record<Field, string> = { name: 'Full name', email: 'Email', category: 'What it is about', piece: 'Which piece', message: 'Message' }
const STITCHES = 30

export function Contact() {
  return (
    <article className="contact" aria-labelledby="page-title">
      <section className="contact-open">
        <h1 className="display-1" id="page-title" tabIndex={-1}>
          Write to us.
        </h1>
        <p className="lede">When the shop opens, a message from here will go to the two people who choose the pieces. For now the form is a demonstration, so you can see how it will work.</p>
        {/* The strap comes in from the edge of the screen. It is decoration here; its own page describes it. */}
        <img className="contact-strap" src={still('reversible-belt', 'black-cognac', 'alt', 1100)} width="1100" height="1100" alt="" decoding="async" />
      </section>
      <div className="contact-main">
        <Details />
        <EnquiryPanel />
      </div>
      <Questions />
    </article>
  )
}

function Details() {
  return (
    <section className="contact-details" aria-labelledby="details-title">
      <h2 className="vh" id="details-title">
        Contact details
      </h2>
      <dl>
        <div>
          <dt>Email</dt>
          <dd>
            <a href={`mailto:${contact.email}`}>{contact.email}</a>
          </dd>
        </div>
        <div>
          <dt>Telephone</dt>
          <dd className="num">
            <a href={`tel:${contact.phone.replaceAll(' ', '')}`}>{contact.phone}</a>
          </dd>
        </div>
        <div>
          <dt>Hours</dt>
          <dd>
            {contact.hours[0]}
            <br />
            {contact.hours[1]}
          </dd>
        </div>
        <div>
          <dt>Address</dt>
          <dd>
            {contact.name}
            <br />
            {contact.place.join(', ')}
          </dd>
        </div>
      </dl>
      {contact.detailsNotice && <p className="notice">{contact.detailsNotice}</p>}
    </section>
  )
}

/**
 * DEMONSTRATION. The values live in this component's memory and nowhere else:
 * they are never sent, stored or logged, and are cleared when the button is
 * pressed. A real shop would send `values` from `submit`, wait for the answer,
 * and only then call `setSent(true)`.
 */
function EnquiryPanel() {
  const [values, setValues] = useState<Enquiry>(emptyEnquiry)
  /** Fields that have been marked wrong once. They are checked again on every change; the others wait for the button. */
  const [marked, setMarked] = useState<readonly Field[]>([])
  /** What the summary listed when the button was last pressed. */
  const [listed, setListed] = useState<readonly Field[]>([])
  const [attempt, setAttempt] = useState(0)
  const [sent, setSent] = useState(false)
  const panel = useRef<HTMLElement>(null)
  const summary = useRef<HTMLDivElement>(null)
  const sentTitle = useRef<HTMLHeadingElement>(null)

  const problems = validateEnquiry(values)
  const errorFor = (f: Field) => (marked.includes(f) ? problems[f] : undefined)
  const set = (f: Field, v: string) => setValues((was) => ({ ...was, [f]: v }))
  const goTo = (f: Field) => {
    const el = document.getElementById(`enquiry-${f}`)
    el?.closest('.field')?.scrollIntoView({ block: 'center' })
    el?.focus({ preventScroll: true })
  }

  const submit = (e: SyntheticEvent) => {
    e.preventDefault()
    const wrong = FIELDS.filter((f) => problems[f])
    setListed(wrong)
    if (wrong.length > 0) {
      setMarked((was) => [...new Set([...was, ...wrong])])
      setAttempt((n) => n + 1)
      return
    }
    setValues(emptyEnquiry)
    setMarked([])
    setSent(true)
  }

  useEffect(() => {
    if (attempt) summary.current?.focus()
  }, [attempt])
  useEffect(() => {
    if (!sent) return
    panel.current!.scrollIntoView({ block: 'start' })
    sentTitle.current!.focus({ preventScroll: true })
  }, [sent])

  const text = (f: Field, extra?: string) => {
    const error = errorFor(f)
    return {
      id: `enquiry-${f}`,
      value: values[f],
      onChange: (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => set(f, e.target.value),
      'aria-invalid': error ? true : undefined,
      'aria-describedby': [error && `enquiry-${f}-error`, extra].filter(Boolean).join(' ') || undefined,
      required: true,
    } as const
  }
  const left = listed.filter((f) => problems[f]).length

  return (
    <section className="enquiry" ref={panel} aria-labelledby={sent ? 'sent-title' : 'enquiry-title'}>
      <p className="vh" role="status">
        {sent && 'Demonstration complete. Your enquiry has not been sent.'}
      </p>
      {sent ? (
        <div className="sent">
          <Stitches />
          <h2 className="display-2" id="sent-title" tabIndex={-1} ref={sentTitle}>
            That’s how it will work.
          </h2>
          <p className="lede">This was a demonstration, so your enquiry has not been sent. Nothing you typed was saved, and the form has been cleared.</p>
          <button
            className="btn btn-dark"
            type="button"
            onClick={() => {
              setSent(false)
              requestAnimationFrame(() => goTo('name'))
            }}
          >
            Write another
          </button>
        </div>
      ) : (
        <form noValidate onSubmit={submit} aria-labelledby="enquiry-title">
          <h2 className="display-3" id="enquiry-title">
            Send an enquiry
          </h2>
          {listed.length > 0 && (
            <div className="enquiry-summary" ref={summary} tabIndex={-1} role="group" aria-labelledby="summary-title">
              <h3 className="display-4" id="summary-title">
                {left === 0 ? 'All put right. Press the button again when you are ready.' : left === 1 ? 'One thing to put right' : `${left} things to put right`}
              </h3>
              <ul>
                {listed.map((f) => (
                  <li key={f}>
                    {problems[f] ? (
                      <a
                        className="link"
                        href="#contact"
                        onClick={(e) => {
                          e.preventDefault()
                          goTo(f)
                        }}
                      >
                        {problems[f]}
                      </a>
                    ) : (
                      <span className="muted">{FIELD_NAMES[f]}: done</span>
                    )}
                  </li>
                ))}
              </ul>
            </div>
          )}
          <FieldRow field="name" error={errorFor('name')}>
            <input {...text('name')} type="text" autoComplete="name" autoCapitalize="words" spellCheck={false} />
          </FieldRow>
          <FieldRow field="email" error={errorFor('email')}>
            <input {...text('email')} type="email" inputMode="email" autoComplete="email" autoCapitalize="none" spellCheck={false} />
          </FieldRow>
          <FieldRow field="category" error={errorFor('category')} hint={values.category === 'order' ? 'This preview takes no orders, so there is nothing to look up yet.' : undefined}>
            <span className="select">
              <select {...text('category', values.category === 'order' ? 'enquiry-category-hint' : undefined)}>
                <option value="">Choose one</option>
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </span>
          </FieldRow>
          {asksForPiece(values.category) && (
            <FieldRow field="piece" error={errorFor('piece')} hint={values.category === 'sizing' ? sizingHint(findProduct(values.piece)) : undefined}>
              <span className="select">
                <select {...text('piece', values.category === 'sizing' ? 'enquiry-piece-hint' : undefined)}>
                  <option value="">Choose a piece</option>
                  {products.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name}
                    </option>
                  ))}
                  <option value={UNSURE}>Several, or not sure yet</option>
                </select>
              </span>
            </FieldRow>
          )}
          <FieldRow field="message" error={errorFor('message')}>
            <textarea {...text('message')} rows={6} autoComplete="off" />
          </FieldRow>
          <p className="enquiry-demo" id="enquiry-demo">
            This form is a demonstration. Your enquiry will not be sent, and nothing you type is saved. Pressing the button clears the form.
          </p>
          <button className="btn btn-dark" type="submit" aria-describedby="enquiry-demo">
            Send demo enquiry
          </button>
        </form>
      )}
    </section>
  )
}

function FieldRow({ field, error, hint, children }: { field: Field; error: string | undefined; hint?: string | undefined; children: React.ReactNode }) {
  const id = `enquiry-${field}`
  return (
    <div className="field" data-error={error ? true : undefined}>
      <label htmlFor={id}>{FIELD_NAMES[field]}</label>
      {children}
      {error && (
        <p className="field-error" id={`${id}-error`}>
          {error}
        </p>
      )}
      {hint && (
        <p className="notice" id={`${id}-hint`} aria-live="polite">
          {hint}
        </p>
      )}
    </div>
  )
}

/** A row of stitches, set one after another. */
function Stitches() {
  return (
    <svg className="stitches" viewBox={`0 0 ${STITCHES * 20} 12`} aria-hidden="true" focusable="false">
      {Array.from({ length: STITCHES }, (_, i) => (
        <path key={i} d={`M${i * 20 + 3} 7.500l12-3`} style={{ animationDelay: `${i * 28}ms` }} />
      ))}
    </svg>
  )
}

function Questions() {
  return (
    <section className="questions" aria-labelledby="questions-title">
      <h2 className="display-2" id="questions-title">
        Questions we expect
      </h2>
      <div className="questions-list">
        {questions.map((q) => (
          <details key={q.id} id={`question-${q.id}`}>
            <summary>{q.question}</summary>
            <div className="answer">
              {q.answer.map((a) => (
                <p key={a}>{a}</p>
              ))}
            </div>
          </details>
        ))}
      </div>
    </section>
  )
}
