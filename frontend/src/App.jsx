import { useEffect, useMemo, useState } from 'react'
import Countries from './Countries.jsx'
import { daysLeft, status, nextUp, sortItems, parseDate, matches, LANG_FILTERS, langMatch, langHint, FEE_FILTERS, feeMatch } from './logic.js'

const load = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d } catch { return d } }
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* private mode */ } }

const CATS = [
  ['all', 'All'],
  ['erasmus', 'Erasmus Mundus'],
  ['masters', "Master's funding"],
  ['research', 'Research & PhD'],
  ['internship', 'Internships & schools'],
  ['other', 'Other funding'],
]
const CAT_LABEL = Object.fromEntries(CATS)
const STATUS_LABEL = {
  closing: 'Closing soon',
  open: 'Open',
  upcoming: 'Opens soon',
  estimated: 'Est. date',
  expected: 'Next cycle',
  rolling: 'Rolling',
  unknown: 'Date TBA',
  closed: 'Closed',
}
const fmt = (iso, opts = { day: 'numeric', month: 'short', year: 'numeric' }) =>
  parseDate(iso).toLocaleDateString('en-GB', opts)
const monthKey = (iso) => iso.slice(0, 7)

function DueDate({ s }) {
  if (!s.deadline) return <span className="muted">{s.deadline_precision === 'rolling' ? 'Rolling' : 'Not announced'}</span>
  const d = daysLeft(s)
  const text = s.deadline_precision === 'month' || s.deadline_precision === 'estimated'
    ? fmt(s.deadline, { month: 'short', year: 'numeric' })
    : fmt(s.deadline)
  return (
    <>
      <span className="date">{s.deadline_precision === 'estimated' && '~'}{text}</span>
      {s.deadline_precision === 'estimated' ? (
        <span className="days past">{d < 0 ? 'past cycle' : 'estimated'}</span>
      ) : (
        <span className={`days ${d < 0 ? 'past' : d <= 7 ? 'urgent' : d <= 30 ? 'soon' : ''}`}>
          {s.deadline_precision === 'rolling' && 'rolling · '}
          {d < 0 ? `${-d}d ago` : d === 0 ? 'today' : `${d}d left`}
        </span>
      )}
    </>
  )
}

const WHEN = {
  at_application: 'Score must be submitted with the application',
  after_selection: 'Can be submitted after selection / with a conditional offer',
  not_required: 'No English test required',
}
function Language({ s }) {
  const L = s.language
  if (!L) return <p>{s.english_test || 'Not stated on the official page.'}</p>
  const tests = L.tests || []
  const score = (k, label) => L[k] && <span className="score"><b>{label}</b> {L[k]}</span>
  // "not accepted" only when the official text says so; silence is "not listed"
  const detNo = /duolingo[^.]*not|not[^.]*duolingo/i.test(`${L.note || ''} ${s.english_test || ''}`)
  const first = L.taught_in ? `Taught in ${L.taught_in}: no English test, but you need ${L.taught_in} proficiency`
    : L.required === 'no' ? 'No English test required'
    : L.required === 'waivable' && L.moi_accepted === true && L.when === 'at_application' ? 'Test score or English-medium letter needed with the application'
    : WHEN[L.when] || 'When the score is due is not stated'
  return (
    <div className="lang">
      <p className={`lang-when when-${L.when}`}>
        {first}
      </p>
      {L.required !== 'no' && (
        <p className="scores">
          {score('ielts', 'IELTS')}{score('toefl', 'TOEFL')}
          {L.duolingo ? score('duolingo', 'Duolingo') : tests.includes('Duolingo') ? <span className="score"><b>Duolingo</b> accepted (no minimum stated)</span> : <span className="score no"><b>Duolingo</b> {detNo ? 'not accepted' : 'not listed'}</span>}
          {tests.filter((t) => !['IELTS', 'TOEFL', 'Duolingo', 'MOI'].includes(t)).map((t) => <span key={t} className="score"><b>{t}</b> accepted</span>)}
        </p>
      )}
      {L.required !== 'no' && (
        <p>English-medium (MOI) letter from your university:{' '}
          <strong>{L.moi_accepted === true ? 'accepted instead of a test' : L.moi_accepted === false ? 'not accepted' : 'not stated'}</strong>
        </p>
      )}
      {L.note && <p className="muted">{L.note}</p>}
      {L.source && <p className="muted small"><a href={L.source} target="_blank" rel="noreferrer">Language rule source ↗</a></p>}
    </div>
  )
}

function Fee({ f }) {
  if (!f || f.required == null) return <p className="muted">Not stated on the official page.</p>
  if (!f.required) return <p><strong>✓ No application fee</strong>{f.amount && <span className="muted"> · {f.amount}</span>}{f.waiver && <span className="muted"> · {f.waiver}</span>}{f.source && <> · <a href={f.source} target="_blank" rel="noreferrer">source ↗</a></>}</p>
  return (
    <p>
      <strong>{f.amount || 'Fee required'}</strong>
      {f.waiver && <span className="muted"> · {f.waiver}</span>}
      {f.source && <> · <a href={f.source} target="_blank" rel="noreferrer">source ↗</a></>}
    </p>
  )
}

function Detail({ s, done, toggle }) {
  const st = status(s)
  return (
    <div className="detail">
      <div className="detail-main">
        <p className="lead">{s.funding_details}</p>
        <h4>Deadline</h4>
        <p>
          {s.deadline ? fmt(s.deadline, { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' }) : 'Not announced'}
          {s.deadline_precision === 'month' && ' (exact day not published; end of month shown)'}
          {s.deadline_precision === 'estimated' && ' (estimate based on previous cycle)'}
          {s.opens && <> · applications open {fmt(s.opens)}</>}
        </p>
        {s.deadline_note && <p className="muted">{s.deadline_note}</p>}
        <h4>Application fee</h4>
        <Fee f={s.application_fee} />
        <h4>Eligibility</h4>
        <p>{s.eligibility}</p>
        <h4>English language</h4>
        <Language s={s} />
        {s.fit_note && (<><h4>Fit for you</h4><p>{s.fit_note}</p></>)}
      </div>
      <aside className="detail-side">
        <a className="btn" href={s.official_url} target="_blank" rel="noreferrer">Official page ↗</a>
        <h4>Documents to prepare</h4>
        {s.documents.length ? (
          <ul className="docs">{s.documents.map((d) => (
            <li key={d}><label><input type="checkbox" checked={!!done[`${s.id}::${d}`]} onChange={() => toggle(`${s.id}::${d}`)} /> {d}</label></li>
          ))}</ul>
        ) : <p className="muted">Not listed on the official page.</p>}
        <p className="verify">
          {s.verified ? '✓ Deadline checked on the official site' : '⚠ Not confirmed on the official site — check before relying on it'}
          {st === 'expected' && '. Next cycle not yet announced.'}
        </p>
        {s.source_urls.length > 0 && (
          <details className="sources">
            <summary>Sources ({s.source_urls.length})</summary>
            {s.source_urls.map((u) => <a key={u} href={u} target="_blank" rel="noreferrer">{u.replace(/^https?:\/\/(www\.)?/, '')}</a>)}
          </details>
        )}
      </aside>
    </div>
  )
}

function Nav({ page }) {
  return (
    <nav className="topnav" aria-label="Pages">
      <a href="#" aria-current={page !== '#countries' ? 'page' : undefined}>Opportunities</a>
      <a href="#countries" aria-current={page === '#countries' ? 'page' : undefined}>Cold-email countries</a>
    </nav>
  )
}

export default function App() {
  const [page, setPage] = useState(() => window.location.hash)
  useEffect(() => {
    const on = () => { setPage(window.location.hash); window.scrollTo(0, 0) }
    window.addEventListener('hashchange', on)
    return () => window.removeEventListener('hashchange', on)
  }, [])
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [q, setQ] = useState('')
  const [cat, setCat] = useState('all')
  const [st, setSt] = useState('all')
  const [fit, setFit] = useState('all')
  const [funding, setFunding] = useState('all')
  const [country, setCountry] = useState('all')
  const [lang, setLang] = useState('all')
  const [fee, setFee] = useState('all')
  const [month, setMonth] = useState(null)
  const [sort, setSort] = useState('deadline')
  const [order, setOrder] = useState('asc')
  const [showClosed, setShowClosed] = useState(false)
  const [hideLow, setHideLow] = useState(true)
  const [done, setDone] = useState(() => load('docs-done', {}))
  const toggle = (k) => setDone((prev) => { const n = { ...prev, [k]: !prev[k] }; save('docs-done', n); return n })
  const [open, setOpen] = useState(null)

  useEffect(() => {
    fetch('./scholarships.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setData)
      .catch((e) => setError(e.message))
  }, [])

  const all = data?.scholarships ?? []
  const countries = useMemo(() => [...new Set(all.map((s) => s.country))].sort(), [all])
  const fundings = useMemo(() => [...new Set(all.map((s) => s.funding))].sort(), [all])
  const top = useMemo(() => nextUp(all), [all])

  // skip = the one filter to ignore, so tab and month counts reflect every other active filter
  const pass = (s, skip) => {
    const x = status(s)
    if (!showClosed && x === 'closed' && st !== 'closed') return false
    if (hideLow && fit === 'all' && s.fit === 'low') return false
    if (skip !== 'cat' && cat !== 'all' && s.category !== cat) return false
    if (st !== 'all' && x !== st) return false
    if (fit !== 'all' && s.fit !== fit) return false
    if (funding !== 'all' && s.funding !== funding) return false
    if (country !== 'all' && s.country !== country) return false
    if (lang !== 'all' && !langMatch(s, lang)) return false
    if (fee !== 'all' && !feeMatch(s, fee)) return false
    if (skip !== 'month' && month && (!s.deadline || monthKey(s.deadline) !== month)) return false
    return matches(s, q)
  }
  const deps = [all, q, cat, st, fit, funding, country, lang, fee, month, showClosed, hideLow]

  const rows = useMemo(() => sortItems(all.filter((s) => pass(s)), sort, order), [...deps, sort, order])

  const months = useMemo(() => {
    const m = {}
    for (const s of all) {
      if (s.deadline && status(s) !== 'closed' && pass(s, 'month')) m[monthKey(s.deadline)] = (m[monthKey(s.deadline)] || 0) + 1
    }
    return Object.entries(m).sort().slice(0, 10)
  }, deps)

  const counts = useMemo(() => {
    const c = { all: 0 }
    for (const s of all) if (pass(s, 'cat')) { c.all++; c[s.category] = (c[s.category] || 0) + 1 }
    return c
  }, deps)

  const stats = useMemo(() => {
    const by = (k) => all.filter((s) => status(s) === k).length
    return [
      ['Closing in 30 days', all.filter((s) => s.fit !== 'low' && status(s) === 'closing').length],
      ['Open now', by('open')],
      ['High fit, still open', all.filter((s) => s.fit === 'high' && ['open', 'closing', 'upcoming'].includes(status(s))).length],
      ['Days to next deadline', top.length ? daysLeft(top[0]) : '–'],
    ]
  }, [all, top])

  const reset = () => {
    setQ(''); setCat('all'); setSt('all'); setFit('all'); setHideLow(true); setFunding('all'); setCountry('all'); setLang('all'); setFee('all'); setMonth(null)
  }

  if (page === '#countries') return <main className="wrap"><Nav page={page} /><Countries /></main>
  if (error) return <main className="wrap"><p className="empty">Couldn't load scholarships.json ({error}).</p></main>
  if (!data) return <main className="wrap"><p className="empty">Loading…</p></main>

  return (
    <main className="wrap">
      <Nav page={page} />
      <header className="masthead">
        <div>
          <p className="eyebrow">Fall 2027 intake · {data.count} opportunities · checked {fmt(data.generated)}</p>
          <h1>Scholarship desk</h1>
          <p className="sub">Fully funded master's, Erasmus Mundus, government awards and summer research internships open to Pakistani CS students, with deadlines checked on the official pages.</p>
        </div>
        <dl className="stats">
          {stats.map(([k, v]) => (<div key={k}><dt>{k}</dt><dd>{v}</dd></div>))}
        </dl>
      </header>

      <section aria-labelledby="next-h">
        <h2 id="next-h">Work on these next</h2>
        <div className="next">
          {top.map((s, i) => {
            const d = daysLeft(s)
            return (
              <button key={s.id} className={`next-card c-${s.category}`}
                onClick={() => { reset(); setShowClosed(false); setOpen(s.id); setTimeout(() => document.getElementById(`row-${s.id}`)?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 50) }}>
                <span className="rank">{i + 1}</span>
                <span className="cat">{CAT_LABEL[s.category]}</span>
                <span className="nm">{s.name}</span>
                <span className="foot">
                  <b className={d <= 7 ? 'urgent' : d <= 30 ? 'soon' : ''}>{s.deadline_precision === 'estimated' && '~'}{d === 0 ? 'Today' : d === 1 ? '1 day' : `${d} days`}</b>
                  <span>{fmt(s.deadline, s.deadline_precision === 'month' ? { month: 'short', year: 'numeric' } : undefined)}</span>
                </span>
              </button>
            )
          })}
        </div>
      </section>

      <section aria-labelledby="cal-h">
        <h2 id="cal-h">Deadlines by month</h2>
        <div className="months">
          {months.map(([m, n]) => (
            <button key={m} className={`month ${month === m ? 'on' : ''}`} aria-pressed={month === m}
              onClick={() => setMonth(month === m ? null : m)}>
              <span>{fmt(m + '-01', { month: 'short' })}<small>{m.slice(0, 4)}</small></span>
              <b>{n}</b>
            </button>
          ))}
        </div>
      </section>

      <section aria-labelledby="list-h" className="list-section">
        <div className="list-head">
          <h2 id="list-h">All opportunities <span className="muted">{rows.length}</span></h2>
          <input className="search" type="search" placeholder="Search name, university, country, topic…"
            value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search" />
        </div>

        <div className="tabs" role="tablist">
          {CATS.map(([k, label]) => (
            <button key={k} role="tab" aria-selected={cat === k} className={cat === k ? 'on' : ''} onClick={() => setCat(k)}>
              {label} <span>{counts[k] || 0}</span>
            </button>
          ))}
        </div>

        <div className="filters">
          <label>Status
            <select value={st} onChange={(e) => setSt(e.target.value)}>
              <option value="all">Any</option>
              {Object.entries(STATUS_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
          <label>Fit
            <select value={fit} onChange={(e) => setFit(e.target.value)}>
              <option value="all">Any</option><option value="high">High</option><option value="medium">Medium</option><option value="low">Low</option>
            </select>
          </label>
          <label>Funding
            <select value={funding} onChange={(e) => setFunding(e.target.value)}>
              <option value="all">Any</option>
              {fundings.map((f) => <option key={f}>{f}</option>)}
            </select>
          </label>
          <label>Country
            <select value={country} onChange={(e) => setCountry(e.target.value)}>
              <option value="all">Any</option>
              {countries.map((c) => <option key={c}>{c}</option>)}
            </select>
          </label>
          <label>English test
            <select value={lang} onChange={(e) => setLang(e.target.value)}>
              <option value="all">Any</option>
              {Object.entries(LANG_FILTERS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
          <label>Application fee
            <select value={fee} onChange={(e) => setFee(e.target.value)}>
              <option value="all">Any</option>
              {Object.entries(FEE_FILTERS).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
          <label>Sort
            <select value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="deadline">Deadline</option><option value="fit">Fit</option><option value="name">Name</option>
            </select>
          </label>
          <button className="order" onClick={() => setOrder(order === 'asc' ? 'desc' : 'asc')}
            aria-label={`Sort ${order === 'asc' ? 'descending' : 'ascending'}`}>
            {order === 'asc' ? '↑ Ascending' : '↓ Descending'}
          </button>
          <label className="check"><input type="checkbox" checked={hideLow} onChange={(e) => setHideLow(e.target.checked)} /> Hide low fit</label>
          <label className="check"><input type="checkbox" checked={showClosed} onChange={(e) => setShowClosed(e.target.checked)} /> Show closed</label>
          {month && <button className="chip" onClick={() => setMonth(null)}>{fmt(month + '-01', { month: 'long', year: 'numeric' })} ✕</button>}
        </div>

        <div className="table" role="list">
          <div className="tr th" aria-hidden="true">
            <span>Deadline</span><span>Programme</span><span>Type</span><span>Funding</span><span>Fit</span><span>Status</span>
          </div>
          {rows.map((s) => {
            const x = status(s)
            const isOpen = open === s.id
            return (
              <div key={s.id} id={`row-${s.id}`} role="listitem" className={`row ${isOpen ? 'expanded' : ''} ${x === 'closed' ? 'is-closed' : ''}`}>
                <button className="tr" aria-expanded={isOpen} onClick={() => setOpen(isOpen ? null : s.id)}>
                  <span className="c-date"><DueDate s={s} /></span>
                  <span className="c-name"><b>{s.name}</b><small>{s.provider} · {s.country}</small><small className="lang-hint">{s.application_fee?.required === false && <b className="free">✓ Free to apply · </b>}{langHint(s)}</small></span>
                  <span className={`c-cat pill c-${s.category}`}>{CAT_LABEL[s.category]}</span>
                  <span className="c-fund">{s.funding}</span>
                  <span className={`c-fit fit-${s.fit}`}><i />{s.fit}</span>
                  <span className={`c-st st-${x}`}>{STATUS_LABEL[x]}{!s.verified && <em title="Not confirmed on the official site"> ⚠</em>}</span>
                </button>
                {isOpen && <Detail s={s} done={done} toggle={toggle} />}
              </div>
            )
          })}
          {rows.length === 0 && (
            <p className="empty">Nothing matches these filters. <button className="link" onClick={reset}>Clear filters</button></p>
          )}
        </div>
      </section>

      <footer>
        Deadlines change. Every entry links to its official page; confirm there before you submit.
        Entries marked ⚠ couldn't be confirmed on an official page.
      </footer>
    </main>
  )
}
