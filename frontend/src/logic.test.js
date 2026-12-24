// node src/logic.test.js — same cases as backend/test_core.py
import assert from 'node:assert/strict'
import { status, nextUp, daysLeft, sortItems, matches, langMatch, langHint, feeMatch } from './logic.js'

const T = new Date(2026, 11, 19)
const mk = (k) => ({ name: k.id || 'x', provider: '', country: '', tags: [], category: 'masters', fit: 'high', ...k })

assert.equal(status(mk({ deadline: '2026-12-01', deadline_precision: 'exact' }), T), 'closed')
assert.equal(status(mk({ deadline: '2027-01-10', deadline_precision: 'exact' }), T), 'closing')
assert.equal(status(mk({ deadline: '2027-03-10', deadline_precision: 'exact' }), T), 'open')
assert.equal(status(mk({ deadline: '2027-03-10', deadline_precision: 'exact', opens: '2027-01-05' }), T), 'upcoming')
assert.equal(status(mk({ deadline: '2027-02-20', deadline_precision: 'estimated' }), T), 'estimated')
assert.equal(status(mk({ deadline: '2027-10-31', deadline_precision: 'estimated' }), T), 'expected')
assert.equal(status(mk({ deadline: null, deadline_precision: 'rolling' }), T), 'rolling')
assert.equal(daysLeft(mk({ deadline: '2026-12-19' }), T), 0)
assert.equal(daysLeft(mk({ deadline: '2027-04-01' }), T), 103) // across DST/month boundaries

const items = [
  mk({ id: 'late', deadline: '2027-03-01', deadline_precision: 'exact' }),
  mk({ id: 'soon', deadline: '2027-01-05', deadline_precision: 'exact' }),
  mk({ id: 'twin', deadline: '2027-01-05', deadline_precision: 'exact', same_application_as: 'soon' }),
  mk({ id: 'med', deadline: '2027-01-02', deadline_precision: 'exact', fit: 'medium' }),
  mk({ id: 'low', deadline: '2027-01-01', deadline_precision: 'exact', fit: 'low' }),
  mk({ id: 'past', deadline: '2026-12-01', deadline_precision: 'exact' }),
  mk({ id: 'est', deadline: '2027-02-01', deadline_precision: 'estimated' }),
  mk({ id: 'far', deadline: '2027-10-01', deadline_precision: 'estimated' }),
  mk({ id: 'none', deadline: null, deadline_precision: 'unknown' }),
]
assert.deepEqual(nextUp(items, 5, T).map((s) => s.id), ['med', 'soon', 'est', 'late'])
assert.deepEqual(nextUp(items, 2, T).map((s) => s.id), ['soon', 'est'])

const ids = (k, o) => sortItems(items, k, o, T).map((s) => s.id)
assert.deepEqual(ids('deadline', 'asc'), ['low', 'med', 'soon', 'twin', 'est', 'late', 'far', 'past', 'none'])
assert.deepEqual(ids('deadline', 'desc'), ['far', 'late', 'est', 'soon', 'twin', 'med', 'low', 'past', 'none'])
assert.deepEqual(ids('fit', 'desc').slice(0, 2), ['low', 'med']) // low first, but…
assert.deepEqual(ids('fit', 'asc').slice(0, 3), ['soon', 'twin', 'est']) // …deadlines stay ascending

assert.ok(matches(mk({ name: 'Türkiye Bursları' }), 'turkiye'))
assert.ok(matches(mk({ name: 'MSc in AI and Data' }), 'ai data'))
assert.ok(!matches(mk({ name: 'Maintenance engineering' }), 'ai'))
const L = (language) => mk({ language })
const strict = L({ required: 'yes', when: 'at_application', tests: ['IELTS', 'TOEFL'], moi_accepted: false })
const det = L({ required: 'yes', when: 'after_selection', tests: ['IELTS', 'TOEFL', 'Duolingo'], duolingo: '110', moi_accepted: null })
const moi = L({ required: 'waivable', when: 'at_application', tests: ['IELTS', 'MOI'], moi_accepted: true })
const none = L({ required: 'no', when: 'not_required', tests: [] })
assert.ok(langMatch(strict, 'strict') && !langMatch(det, 'strict') && !langMatch(moi, 'strict'))
assert.ok(langMatch(det, 'duolingo') && langMatch(det, 'later') && !langMatch(strict, 'later'))
assert.ok(langMatch(moi, 'moi') && langMatch(none, 'none') && langMatch(mk({}), 'unknown') && !langMatch(strict, 'unknown'))
assert.equal(langHint(strict), 'test score needed by the deadline')
assert.equal(langHint(det), 'Duolingo 110, test can follow the offer')
assert.equal(langHint(moi), 'English-medium letter accepted')
assert.equal(langHint(none), 'No English test needed')
const fr = L({ required: 'no', when: 'not_required', tests: [], taught_in: 'French' })
assert.ok(!langMatch(fr, 'none') && langHint(fr).startsWith('Taught in French'))
assert.ok(!langMatch(L({ required: 'waivable', tests: ['IELTS', 'TOEFL'] }), 'strict'))
assert.equal(langHint(L({ required: 'yes', when: 'unknown', tests: ['IELTS', 'TOEFL', 'PTE'] })), 'IELTS / TOEFL required')
assert.equal(langHint(L({ required: 'yes', when: 'after_selection', tests: ['Duolingo'], duolingo: '125 (115 each)' })), 'Duolingo 125, test can follow the offer')
const F = (application_fee) => mk({ application_fee })
assert.ok(feeMatch(F({ required: false }), 'free') && !feeMatch(F({ required: false }), 'paid'))
assert.ok(feeMatch(F({ required: true, waiver: 'x' }), 'paid'))
assert.ok(feeMatch(mk({}), 'unknown') && feeMatch(F({ required: null }), 'unknown') && !feeMatch(F({ required: false }), 'unknown'))
assert.equal(langHint(L({ required: 'yes', when: 'unknown', tests: ['IELTS', 'Cambridge', 'TOEFL'], ielts: '7.5', toefl: '110' })), 'IELTS / TOEFL required')
console.log('ok')
