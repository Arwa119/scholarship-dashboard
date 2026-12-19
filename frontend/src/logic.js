// Mirrors backend/core.py — keep the two in sync.
const DAY = 86400000
const FIT_RANK = { high: 0, medium: 1, low: 2 }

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
  if (s.deadline_precision === 'estimated') return 'expected'
  if (s.opens && parseDate(s.opens) > today) return 'upcoming'
  return d <= 30 ? 'closing' : 'open'
}

export function nextUp(items, n = 5, today = startOfToday()) {
  return items
    .filter((s) => ['open', 'closing', 'upcoming'].includes(status(s, today)) && s.fit !== 'low')
    .sort((a, b) => a.deadline.localeCompare(b.deadline) || (FIT_RANK[a.fit] ?? 3) - (FIT_RANK[b.fit] ?? 3))
    .slice(0, n)
}

export function sortItems(items, key, order) {
  const val = {
    deadline: (s) => s.deadline,
    name: (s) => s.name.toLowerCase(),
    fit: (s) => String(FIT_RANK[s.fit] ?? 3) + (s.deadline || '9999'),
  }[key]
  const dated = items.filter((s) => val(s))
  const undated = items.filter((s) => !val(s))
  dated.sort((a, b) => val(a).localeCompare(val(b)) * (order === 'desc' ? -1 : 1))
  return [...dated, ...undated] // undated always last
}
