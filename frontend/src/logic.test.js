// node src/logic.test.js — same cases as backend/test_core.py
import assert from 'node:assert/strict'
import { status, nextUp, daysLeft, sortItems } from './logic.js'

const T = new Date(2026, 11, 19)
const mk = (k) => ({ name: k.id || 'x', category: 'masters', fit: 'high', ...k })

assert.equal(status(mk({ deadline: '2026-12-01', deadline_precision: 'exact' }), T), 'closed')
assert.equal(status(mk({ deadline: '2027-01-10', deadline_precision: 'exact' }), T), 'closing')
assert.equal(status(mk({ deadline: '2027-03-10', deadline_precision: 'exact' }), T), 'open')
assert.equal(status(mk({ deadline: '2027-03-10', deadline_precision: 'exact', opens: '2027-01-05' }), T), 'upcoming')
assert.equal(status(mk({ deadline: '2027-10-31', deadline_precision: 'estimated' }), T), 'expected')
assert.equal(status(mk({ deadline: null, deadline_precision: 'rolling' }), T), 'rolling')
assert.equal(daysLeft(mk({ deadline: '2026-12-19' }), T), 0)
assert.equal(daysLeft(mk({ deadline: '2027-04-01' }), T), 103) // across DST/month boundaries

const items = [
  mk({ id: 'late', deadline: '2027-03-01', deadline_precision: 'exact' }),
  mk({ id: 'soon', deadline: '2027-01-05', deadline_precision: 'exact' }),
  mk({ id: 'low', deadline: '2027-01-01', deadline_precision: 'exact', fit: 'low' }),
  mk({ id: 'past', deadline: '2026-12-01', deadline_precision: 'exact' }),
  mk({ id: 'est', deadline: '2027-02-01', deadline_precision: 'estimated' }),
  mk({ id: 'none', deadline: null, deadline_precision: 'unknown' }),
]
assert.deepEqual(nextUp(items, 5, T).map((s) => s.id), ['soon', 'late'])
assert.deepEqual(sortItems(items, 'deadline', 'asc').map((s) => s.id), ['past', 'low', 'soon', 'est', 'late', 'none'])
assert.deepEqual(sortItems(items, 'deadline', 'desc').map((s) => s.id), ['late', 'est', 'soon', 'low', 'past', 'none'])
console.log('ok')
