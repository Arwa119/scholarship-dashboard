import { useEffect, useMemo, useState } from 'react'

const STRENGTH = {
  strong: ['Strong', 'Master’s is commonly funded by a supervisor — cold emails work'],
  possible: ['Possible', 'Some labs fund master’s, or a professor’s letter unlocks a scholarship'],
  rare: ['Rare', 'Master’s funding comes from scholarships; cold emails mostly help for PhD'],
}
const VERDICT_ORDER = { 'top pick': 0, good: 1, consider: 2 }
const rank = (c) => VERDICT_ORDER[c.verdict] ?? 3

function Field({ label, children }) {
  return children ? (<><dt>{label}</dt><dd>{children}</dd></>) : null
}

export default function Countries() {
  const [data, setData] = useState(null)
  const [error, setError] = useState(null)
  const [strength, setStrength] = useState('all')
  const [region, setRegion] = useState('all')
  const [sort, setSort] = useState('verdict')

  useEffect(() => {
    fetch('./countries.json')
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
      .then(setData)
      .catch((e) => setError(e.message))
  }, [])

  const all = data?.countries ?? []
  const regions = useMemo(() => [...new Set(all.map((c) => c.region))].sort(), [all])
  const rows = useMemo(() => all
    .filter((c) => (strength === 'all' || c.cold_email === strength) && (region === 'all' || c.region === region))
    .sort((a, b) => sort === 'peace'
      ? (a.peace_rank_gpi_2025 ?? 999) - (b.peace_rank_gpi_2025 ?? 999)
      : rank(a) - rank(b) || (a.peace_rank_gpi_2025 ?? 999) - (b.peace_rank_gpi_2025 ?? 999)),
  [all, strength, region, sort])

  if (error) return <p className="empty">Couldn’t load countries.json ({error}).</p>
  if (!data) return <p className="empty">Loading…</p>

  return (
    <section aria-labelledby="ctry-h">
      <header className="masthead masthead-single">
        <div>
          <p className="eyebrow">Funded master’s by emailing professors · {all.length} countries · checked {new Date(data.generated + 'T00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' })}</p>
          <h1 id="ctry-h">Where cold emails work</h1>
          <p className="sub">
            Countries where a professor can fund your master’s (research or teaching assistantship, or an acceptance letter that unlocks a scholarship),
            with how peaceful each is, the post-study work visa and the route to settling there.
          </p>
        </div>
      </header>

      <div className="legend">
        {Object.entries(STRENGTH).map(([k, [label, text]]) => (
          <p key={k}><span className={`pill str-${k}`}>{label}</span> {text}</p>
        ))}
        <p className="muted small">Peace rank = Global Peace Index 2025 (1 = most peaceful){data.gpi_source && <> · <a href={data.gpi_source} target="_blank" rel="noreferrer">source ↗</a></>}</p>
      </div>

      <div className="filters">
        <label>Cold emails
          <select value={strength} onChange={(e) => setStrength(e.target.value)}>
            <option value="all">Any</option>
            {Object.entries(STRENGTH).map(([k, [label]]) => <option key={k} value={k}>{label}</option>)}
          </select>
        </label>
        <label>Region
          <select value={region} onChange={(e) => setRegion(e.target.value)}>
            <option value="all">Any</option>
            {regions.map((r) => <option key={r}>{r}</option>)}
          </select>
        </label>
        <label>Sort
          <select value={sort} onChange={(e) => setSort(e.target.value)}>
            <option value="verdict">Best for you first</option>
            <option value="peace">Most peaceful first</option>
          </select>
        </label>
      </div>

      <div className="countries">
        {rows.map((c) => (
          <article key={c.country} className="country">
            <header>
              <h3>{c.country}</h3>
              <span className={`pill str-${c.cold_email}`}>Cold emails: {STRENGTH[c.cold_email]?.[0] ?? c.cold_email}</span>
            </header>
            <p className="meta">
              <span className={`verdict v-${(c.verdict || '').split(' ')[0]}`}>{c.verdict}</span>
              <span>Peace rank {c.peace_rank_gpi_2025 ?? 'n/a'}</span>
              <span className="muted">{c.region}</span>
            </p>
            <dl>
              <Field label="How it works">{c.how_it_works}</Field>
              <Field label="Typical funding">{c.typical_funding}</Field>
              <Field label="Best route">{c.best_programme_types}</Field>
              <Field label="Work after study">{c.post_study_work}</Field>
              <Field label="Settlement">{c.settlement_path}</Field>
              <Field label="Worth it?">{c.worth_it}</Field>
              <Field label="Local language">{c.language_for_life}</Field>
            </dl>
            {c.sources?.length > 0 && (
              <details className="sources">
                <summary>Sources ({c.sources.length})</summary>
                {c.sources.map((u) => <a key={u} href={u} target="_blank" rel="noreferrer">{u.replace(/^https?:\/\/(www\.)?/, '')}</a>)}
              </details>
            )}
          </article>
        ))}
        {rows.length === 0 && <p className="empty">No countries match these filters.</p>}
      </div>
    </section>
  )
}
