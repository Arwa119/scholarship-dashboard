// Mirrors backend/core.py — keep the two in sync.
const DAY = 86400000
const FIT_RANK = { high: 0, medium: 1, low: 2 }
const NEAR_ESTIMATE_DAYS = 120

export const parseDate = (iso) => {
  const [y, m, d] = iso.split('-').map(Number)
  return new Date(y, m - 1, d)
}

export const startOfToday = () => {
  const n = new Date()
  return new Date(n.getFullYear(), n.getMonth(), n.getDate())
}

export function daysLeft(s, today = startOfToday()) {
  if (!s.deadline) return null
  return Math.round((parseDate(s.deadline) - today) / DAY)
}

export function status(s, today = startOfToday()) {
  const d = daysLeft(s, today)
  if (d === null) return s.deadline_precision === 'rolling' ? 'rolling' : 'unknown'
  if (d < 0) return 'closed'
  if (s.deadline_precision === 'estimated') return d <= NEAR_ESTIMATE_DAYS ? 'estimated' : 'expected'
  if (s.opens && parseDate(s.opens) > today) return 'upcoming'
  return d <= 30 ? 'closing' : 'open'
}

export function nextUp(items, n = 5, today = startOfToday()) {
  const live = items
    .filter((s) => ['open', 'closing', 'upcoming', 'estimated'].includes(status(s, today)) && !s.same_application_as)
    .sort((a, b) => a.deadline.localeCompare(b.deadline))
  const high = live.filter((s) => s.fit === 'high').slice(0, n)
  const rest = live.filter((s) => s.fit === 'medium').slice(0, n - high.length)
  return [...high, ...rest].sort((a, b) => a.deadline.localeCompare(b.deadline))
}

// Closed and undated rows always go last; fit sort keeps deadlines ascending inside each fit level.
export function sortItems(items, key, order, today = startOfToday()) {
  const dir = order === 'desc' ? -1 : 1
  const tail = (s) => (status(s, today) === 'closed' ? 1 : 0) + (s.deadline ? 0 : 2)
  const cmp = {
    deadline: (a, b) => dir * (a.deadline || '').localeCompare(b.deadline || ''),
    name: (a, b) => dir * a.name.localeCompare(b.name),
    fit: (a, b) => dir * ((FIT_RANK[a.fit] ?? 3) - (FIT_RANK[b.fit] ?? 3)) || (a.deadline || '9').localeCompare(b.deadline || '9'),
  }[key]
  return [...items].sort((a, b) => (key === 'name' ? 0 : tail(a) - tail(b)) || cmp(a, b))
}

// Accent-insensitive, whole-word-prefix search: "turkiye" finds Türkiye, "AI" doesn't match "maintain".
const fold = (t) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
export function matches(s, q) {
  const words = fold(q).split(/\s+/).filter(Boolean)
  if (!words.length) return true
  const hay = fold(`${s.name} ${s.provider} ${s.country} ${s.tags.join(' ')}`)
  return words.every((w) => new RegExp(`(^|[^a-z0-9])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}`).test(hay))
}
