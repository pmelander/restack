// The parser against the journeys journey.py is tested against. The expected
// counts are journey.py's own: rows whose status is in ASK_OPEN, asks among
// them by split_ask, and decisions whose answer is `(open)`.

import { expect, test } from 'claude-code/testing'

import {
  BUDGET,
  askBars,
  bandText,
  bucketOf,
  daysSince,
  foldField,
  budget,
  positionAge,
  positionNote,
  ran,
  readDetail,
  readJourney,
  readLog,
  readRegister,
  stateProblem,
  sectionsOf,
} from '../hooks/journey'
import { FIXTURES } from './fixtures'
import type { JourneyName } from './fixtures'
import { at } from './kit'

// A journey's three files; `stale` and `waiting` have no register.
const filesOf = (name: JourneyName) => {
  const files: Readonly<Record<string, string>> = FIXTURES[name]

  return {
    state: files['journey-state.md'],
    register: files['assumptions-register.md'],
    log: files['decisions-log.md'],
  }
}

test('a full journey: header fields, next command, and the three counts', () => {
  expect(readJourney(filesOf('band'))).toEqual({
    kind: 'journey',
    terrain: 'Brownfield',
    phase: 'Stressor Analysis',
    confidence: 'Medium',
    next: '/restack-stressor analyze',
    age: { date: '2026-04-20', since: 0, done: undefined, decided: [], isStale: false },
    asks: 2,
    open: 3,
    decisions: 1,
  })
})

test('the band line reads in order, with plurals', () => {
  const view = readJourney(filesOf('band'))
  expect(view).toBeDefined()
  expect(bandText(view!)).toBe(
    'Brownfield · Stressor Analysis · Medium · next /restack-stressor analyze · 2 asks · 3 open · 1 decision',
  )
})

test('counts match journey.py on the asks journey', () => {
  expect(readRegister(FIXTURES.asks['assumptions-register.md'])).toEqual({ open: 5, asks: 3 })
  expect(readLog(FIXTURES.asks['decisions-log.md'])).toBe(0)
})

test('a canonical journey without the header fields shows only the counts', () => {
  const view = readJourney(filesOf('canonical'))
  expect(view).toMatchObject({ kind: 'journey', asks: 0, open: 2, decisions: 0 })
  expect(bandText(view!)).toBe('0 asks · 2 open · 0 decisions')
})

test('a legacy journey is named, never guessed at', () => {
  expect(stateProblem(FIXTURES.legacy['journey-state.md'])).toBeDefined()
  expect(typeof readRegister(FIXTURES.legacy['assumptions-register.md'])).toBe('string')
  expect(typeof readLog(FIXTURES.legacy['decisions-log.md'])).toBe('string')
  const view = readJourney(filesOf('legacy'))
  expect(view).toEqual({ kind: 'not-canonical', file: 'journey-state.md' })
  expect(bandText(view!)).toBe('journey-state.md is not canonical: /restack-journey migrate')
})

test('a missing register or log leaves its count out', () => {
  const view = readJourney({ state: FIXTURES.band['journey-state.md'] })
  expect(view).toMatchObject({ kind: 'journey', terrain: 'Brownfield' })
  expect(bandText(view!)).toBe('Brownfield · Stressor Analysis · Medium · next /restack-stressor analyze')
})

test('no journey-state.md is no journey', () => {
  expect(readJourney({ register: FIXTURES.band['assumptions-register.md'] })).toBe(null)
})

test('a template placeholder is no value', () => {
  const state = FIXTURES.band['journey-state.md'].replace('**Terrain Type:** Brownfield', '**Terrain Type:** [Greenfield | Brownfield]')
  expect(readJourney({ state })).toMatchObject({ terrain: undefined, phase: 'Stressor Analysis' })
})

// The shape a long engagement leaves, from a field report of the first live
// run: the terrain a sentence, the phase label qualified, the position dated.
test('a lived-in journey: terms, first clauses, and only the newest position', () => {
  const view = readJourney(filesOf('lived'))
  expect(view).toMatchObject({
    kind: 'journey',
    terrain: 'Greenfield/Brownfield',
    phase: 'Documentation/Review',
    next: '/restack-design-review complete',
  })
  // The superseded subsection's `What's next` and `Confidence level` are not read.
  expect(view).toMatchObject({ confidence: undefined })
  expect(bandText(view!)).toBe(
    'Greenfield/Brownfield · Documentation/Review · next /restack-design-review complete · 2 asks · 3 open · 1 decision',
  )
})

test('a terrain with no template term is cut to its first clause', () => {
  const state = FIXTURES.band['journey-state.md'].replace(
    '**Terrain Type:** Brownfield',
    '**Terrain Type:** A replatform of the depot estate, with a vendor-run controller fleet underneath',
  )
  expect(readJourney({ state })).toMatchObject({ terrain: 'A replatform of the depot estate' })
})

test('a long first clause is capped', () => {
  const state = FIXTURES.band['journey-state.md'].replace(
    '**Current Phase:** Stressor Analysis',
    '**Current Phase:** Stressor analysis of the offline unlock path across every depot',
  )
  const phase = (readJourney({ state }) as { phase?: string }).phase ?? ''
  expect(phase.length).toBe(32)
  expect(phase.endsWith('…')).toBe(true)
})

test('a phase line further down is never read as the phase', () => {
  const state = FIXTURES.lived['journey-state.md'].replace(/^\*\*Current Phase.*$/m, '')
  expect(readJourney({ state })).toMatchObject({ phase: undefined })
})

test('CRLF files read the same as LF', () => {
  const crlf = (s: string | undefined) => s?.replace(/\n/g, '\r\n')
  const files = filesOf('band')
  expect(readJourney({ state: crlf(files.state), register: crlf(files.register), log: crlf(files.log) })).toEqual(
    readJourney(files),
  )
})

// --- the pane's lists ---------------------------------------------------------

test('the pane lists what the band counts', () => {
  const detail = readDetail(filesOf('band'))
  expect(detail).toBeDefined()
  expect(detail!.asks.map(a => [a.id, a.recipient, a.sent])).toEqual([
    ['A-1', 'Depot operations', 'never asked'],
    ['A-2', 'Locker vendor', 'never asked'],
  ])
  expect(detail!.open.map(r => r.id)).toEqual(['A-1', 'A-2', 'A-3'])
  expect(detail!.decisions).toEqual([
    { id: 'D3', date: '2026-04-18', question: 'Offline unlock: local codes or a cached allow-list?', gate: 'brief' },
  ])
  expect(detail!.header.map(([label]) => label)).toContain('Terrain Type')
})

test('a send is the last one recorded, and unasked cancels it, as journey.py reads them', () => {
  const sent = Object.fromEntries(readDetail(filesOf('asks'))!.asks.map(a => [a.id, a.sent]))
  expect(sent).toEqual({
    'A-1': 'never asked',
    'A-2': 'asked Locker vendor 2026-04-02',
    'A-3': 'asked Locker vendor team 2026-04-15',
  })
  const register =
    FIXTURES.asks['assumptions-register.md'] + '- A-2 · Open · 2026-04-03 · unasked Locker vendor: recorded in error\n'
  const again = readDetail({ ...filesOf('asks'), register })!
  expect(again.asks.find(a => a.id === 'A-2')!.sent).toBe('never asked')
})

test('the position tab is the newest subsection, never a superseded one', () => {
  const where = sectionsOf(readDetail(filesOf('lived'))!, 'position').find(s => s.key === 'where')!
  expect(where.markdown).toContain('**Next move:** `/restack-design-review complete`')
  expect(where.markdown).not.toContain('(superseded)')
  expect(where.markdown).not.toContain('Previous phase line')
  expect(where.markdown!.trimEnd().endsWith('---')).toBe(false)
})

// How old the position is (ADR-032): the numbers tests/test_journey.py's
// Position case expects of journey.py, on the same fixture.
const RAN = '- 2026-04-20 · `/restack-design-review complete` · not ready to build: SYS-1 and SYS-2\n'
const WRITER = '- 2026-04-20 · `/restack-journey where` · parked at D3; next: the complete review while the asks are out\n'
const ageOf = (state: string, log?: string) => positionAge(state, log, '/restack-design-review complete')!

test('a position whose move ran, with a decision after it, is stale', () => {
  const view = readJourney(filesOf('stale'))
  if (view?.kind !== 'journey') throw new Error('expected a journey')
  expect(view.next).toBe('/restack-design-review complete')
  // complete, asks and the adr update: not the consistency review before
  // `where`, and not the iteration filed out of order.
  expect(view.age).toEqual({ date: '2026-04-20', since: 3, done: '2026-04-20', decided: ['D4'], isStale: true })
  expect(positionNote(view)).toBe(
    'Current Position of 2026-04-20: 3 history entries since; 1 decision answered since (D4); ' +
      'its next move, /restack-design-review complete, ran 2026-04-20. Stale: `/restack-journey where` rewrites it',
  )
})

test('a decision alone makes it stale; other work alone is only counted', () => {
  const state = FIXTURES.stale['journey-state.md'].replace(RAN, '')
  expect(ageOf(state, FIXTURES.stale['decisions-log.md'])).toMatchObject({ since: 2, done: undefined, isStale: true })
  expect(ageOf(state)).toMatchObject({ since: 2, done: undefined, isStale: false })
})

test('without the day’s where, the same-day entries are left out', () => {
  expect(ageOf(FIXTURES.stale['journey-state.md'].replace(WRITER, ''))).toMatchObject({ since: 1, done: undefined })
})

test('a position with no dated subsection is dated by Last Updated', () => {
  const state = FIXTURES.stale['journey-state.md']
    .replace('### 2026-04-20 (`/restack-journey where`), supersedes the 2026-03-20 position below\n\n', '')
    .replace("### 2026-03-20 (superseded)\n\n- **What's next:** `/restack-stressor walk courier-fill`\n\n", '')
    .replace('**Last Updated:** 2026-04-20', '**Last Updated:** 2026-04-19')
  expect(ageOf(state)).toMatchObject({ date: '2026-04-19', since: 5 })
})

test('a fresh position says so, and the band keeps its move', () => {
  const view = readJourney(filesOf('lived'))
  if (view?.kind !== 'journey') throw new Error('expected a journey')
  expect(view.age).toMatchObject({ since: 0, isStale: false })
  expect(positionNote(view)).toBe('Current Position of 2026-04-20: nothing in the history since')
  expect(bandText(view)).toContain('next /restack-design-review complete')
})

// The `waiting` fixture: a position whose next move is a wait (ADR-033), as
// the Waiting case expects of journey.py.
const D5_OPEN = "## D5 · 2026-04-22 · Who holds the vendor's support contract?\n\n- **Gate:** brief\n- **Answer:** (open)"
const D5_ANSWERED = "## D5 · 2026-04-23 · Who holds the vendor's support contract?\n\n- **Gate:** brief\n- **Answer:** depot operations"

test('a recorded wait says who, and the band offers no command', () => {
  const view = readJourney(filesOf('waiting'))
  if (view?.kind !== 'journey') throw new Error('expected a journey')
  expect(view.waiting).toBe('depot operations and the locker vendor')
  expect(view.next).toBe('/restack-journey where')
  expect(view.age).toMatchObject({ since: 0, isStale: false })
  expect(positionNote(view)).toBe(
    'Current Position of 2026-04-22, waiting on depot operations and the locker vendor: nothing in the history since',
  )
  expect(bandText(view)).toBe(
    'Greenfield · Documentation/Review · waiting on depot operations and the locker vendor · 1 decision',
  )
})

test('a decision after the wait makes it stale, and the band offers where', () => {
  const files = filesOf('waiting')
  expect(files.log).toContain(D5_OPEN)
  const view = readJourney({ ...files, log: files.log?.replace(D5_OPEN, D5_ANSWERED) })
  if (view?.kind !== 'journey') throw new Error('expected a journey')
  expect(view.age).toMatchObject({ decided: ['D5'], isStale: true })
  expect(bandText(view)).toBe('Greenfield · Documentation/Review · position stale since 2026-04-22 · next /restack-journey where · 0 decisions')
})

test('ran is the command and its arguments, not a longer word', () => {
  expect(ran('/stressor walk courier-fill', '/restack-stressor walk')).toBe(true)
  expect(ran('`/restack-adr update 0007` (SYS-1)', '/restack-adr update 0007')).toBe(true)
  expect(ran('/restack-adr update 00071', '/restack-adr update 0007')).toBe(false)
  expect(ran('/restack-design-review consistency', '/restack-design-review complete')).toBe(false)
})

test('the header fields are a two-column list, the history line excluded', () => {
  const journey = sectionsOf(readDetail(filesOf('band'))!, 'position').find(s => s.key === 'journey')!
  expect(journey.fields).toContainEqual(['Terrain Type', 'Brownfield'])
  expect(journey.fields!.map(([label]) => label)).not.toContain('Previous phase line')
})

test('a field grown into its own history is folded to its first sentence (ADR-039)', () => {
  const journey = sectionsOf(readDetail(filesOf('overgrown'))!, 'position').find(s => s.key === 'journey')!
  const status = journey.fields!.find(([label]) => label === 'Implementation status')![1]
  expect(status).toBe('Code phase since 2026-05-04 (D6). *(folded: 3 amendments; `/restack-journey where` rewrites this field)*')
  expect(journey.fields).toContainEqual(['Terrain Type', 'Greenfield'])
})

test('a field is folded on length alone, and a short one is left as written', () => {
  expect(foldField('Design-only — nothing implemented')).toBe('Design-only — nothing implemented')
  const long = `Slice one merged and dormant in production ${'with more detail '.repeat(20)}`.trim()
  expect(foldField(long)).toMatch(/^Slice one merged and dormant in production with more detail .* …/)
  expect(foldField(long)).toContain(`(folded: ${long.length} characters;`)
  expect(foldField(long).split('(folded')[0]!.length).toBeLessThanOrEqual(166)
})

test('the Implementation section is its own list, after the header fields', () => {
  const sections = sectionsOf(readDetail(filesOf('built'))!, 'position')
  expect(sections.map(s => s.key)).toEqual(['journey', 'implementation', 'where'])
  expect(sections[1]!.fields).toEqual([
    ['Slice one, the reservation API', 'merged (PR 4101); dormant in production behind the depot gateway'],
    ['Slice two, offline unlock codes', 'merged (PR 4122, 4130); dormant in production'],
    ['Slice three, the reservation-list cache', 'in test; the replay job built, not yet reviewed'],
  ])
  const status = sections[0]!.fields!.find(([label]) => label === 'Implementation status')![1]
  expect(status).not.toContain('folded')
  expect(sectionsOf(readDetail(filesOf('overgrown'))!, 'position').map(s => s.key)).toEqual(['journey', 'where'])
})

test('each tab is headed sections of items, and says when there is nothing', () => {
  const detail = readDetail(filesOf('band'))!
  const asks = sectionsOf(detail, 'asks')
  expect(asks.map(s => [s.title, s.count])).toEqual([
    ['Depot operations', 1],
    ['Locker vendor', 1],
  ])
  expect(at(asks, 1).items).toEqual([{ id: 'A-2', meta: 'Partly resolved · never asked', lines: ['the UPS hold-up time'] }])
  const open = at(sectionsOf(detail, 'assumptions'), 0)
  expect([open.title, open.count]).toEqual(['Open assumptions', 3])
  expect(open.items!.find(i => i.id === 'A-3')).toEqual({
    id: 'A-3',
    meta: 'Open',
    lines: ['Reservation lookups stay under 50 ms', '*settles it:* a load test against the staging API'],
  })
  expect(at(sectionsOf(detail, 'decisions'), 0).items).toEqual([
    { id: 'D3', meta: '2026-04-18 · gate: brief', lines: ['Offline unlock: local codes or a cached allow-list?'] },
  ])
  const none = readDetail(filesOf('canonical'))!
  expect(sectionsOf(none, 'asks')).toEqual([{ key: 'asks', title: 'Open asks', count: 0, empty: 'No open asks.' }])
  expect(at(sectionsOf(none, 'decisions'), 0).empty).toBe('No open decisions.')
  expect(sectionsOf(none, 'matrix')).toEqual([])
})

test('a long list stops at sixty items and says where the rest is', () => {
  const detail = readDetail(filesOf('band'))!
  const many = { ...detail, open: Array.from({ length: 75 }, (_, i) => ({ id: `A-${i + 1}`, status: 'Open', assumption: 'x', validates: 'y' })) }
  const open = at(sectionsOf(many, 'assumptions'), 0)
  expect(open.items!.length).toBe(60)
  expect(open.count).toBe(75)
  expect(open.more).toBe('… 15 more: docs/journey/assumptions-register.md')
})

test('a tab stays under the element limit and says where the rest is', () => {
  const rows = Array.from({ length: 400 }, (_, i) => `- **A-${i + 1}** · Open — ${'x'.repeat(60)}`)
  const text = budget(rows, '/restack-journey asks')
  expect(text.length).toBeLessThan(BUDGET)
  expect(text).toMatch(/… \d+ more: \/restack-journey asks$/)
  expect(budget(['one', 'two'], 'elsewhere')).toBe('one\ntwo')
})

// --- waiting (ADR-030, view 2) ---------------------------------------------

const NOW = Date.parse('2026-04-20T12:00:00Z')

test('each open ask is aged from its last send, or from registration when never sent', () => {
  const bars = askBars(readDetail(filesOf('asks'))!, NOW)
  expect(bars.map(b => [b.recipient, b.cells.map(c => [c.id, c.isSent, c.days, c.bucket])])).toEqual([
    ['Depot operations', [['A-1', false, 41, 2]]],
    ['Locker vendor', [['A-2', true, 18, 1]]],
    ['Locker vendor team', [['A-3', true, 5, 0]]],
  ])
  expect(bars[0]).toMatchObject({ never: 1, sent: 0, oldest: 41 })
})

test('a cancelled send ages the ask from its registration again', () => {
  const register =
    FIXTURES.asks['assumptions-register.md'] + '- A-2 · Open · 2026-04-03 · unasked Locker vendor: recorded in error\n'
  const bar = askBars(readDetail({ ...filesOf('asks'), register })!, NOW).find(b => b.recipient === 'Locker vendor')!
  expect(bar.cells).toEqual([{ id: 'A-2', isSent: false, days: 31, bucket: 2 }])
})

test('without status lines, the status date is the registration', () => {
  const register = FIXTURES.band['assumptions-register.md'].split('## Status lines')[0]
  const bar = askBars(readDetail({ ...filesOf('band'), register })!, NOW).find(b => b.recipient === 'Depot operations')!
  expect(bar.cells[0]).toMatchObject({ id: 'A-1', isSent: false, days: 41 })
})

test('the age buckets are 0-6, 7-29 and 30 days and more; unknown is the oldest', () => {
  expect([6, 7, 29, 30, undefined].map(bucketOf)).toEqual([0, 1, 1, 2, 2])
  expect(daysSince('2026-04-20', NOW)).toBe(0)
  expect(daysSince('2026-04-21', NOW)).toBe(0)
  expect(daysSince('not a date', NOW)).toBeUndefined()
})

test('the register by status, in the vocabulary order, every row counted', () => {
  expect(readDetail(filesOf('asks'))!.statuses).toEqual([
    ['Open', 4],
    ['Partly resolved', 1],
    ['Resolved by design (test pending)', 1],
    ['Resolved', 1],
  ])
  const register = FIXTURES.band['assumptions-register.md'].replace('| Resolved | 2026-04-01 |', '| Superseded by D2 | 2026-04-01 |')
  expect(readDetail({ ...filesOf('band'), register })!.statuses).toContainEqual(['Superseded', 1])
})
