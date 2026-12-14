// What the band shows, read from the journey files (ADR-029). Nothing here is
// written back: the mod is a view, and journey.py is the only writer (ADR-023).

export type Journey = {
  kind: 'journey'
  terrain?: string
  phase?: string
  confidence?: string
  // The next ReStack command from Current Position, e.g. `/restack-stressor analyze`.
  next?: string
  // Who the position waits on, when its next move is a wait (ADR-033).
  waiting?: string
  // When the position was written, and what happened after it (ADR-032).
  age?: PositionAge
  // Undefined when the file is missing, so the band leaves the count out.
  asks?: number
  open?: number
  decisions?: number
}

// The newest Current Position against the history and the log written after
// it, as journey.py's position_age reads them (ADR-032).
export type PositionAge = {
  date: string
  // History entries after the position.
  since: number
  // The date the recorded next move first ran after the position.
  done?: string
  // Decisions answered on a later date than the position, as `D<n>`.
  decided: string[]
  // The move ran, or a decision was answered since: `/restack-journey where` rewrites it.
  isStale: boolean
}

export type NotCanonical = {
  kind: 'not-canonical'
  // The journey file that is not in the shape journey.py writes.
  file: string
}

export type View = Journey | NotCanonical

// What the pane lists, read from the same files at the same time as the View.

export type Ask = {
  id: string
  recipient: string
  need: string
  status: string
  // `never asked`, or the last recorded send: `asked <whom> <date>`.
  sent: string
  // The row's first status line: when it was registered (YYYY-MM-DD).
  registered?: string
  // The last recorded send, after any `unasked` (YYYY-MM-DD).
  sentOn?: string
}

export type OpenRow = {
  id: string
  status: string
  assumption: string
  validates: string
}

export type Decision = {
  id: string
  date: string
  question: string
  gate?: string
}

// One journey history line (ADR-030, view 4), as rhythm.ts reads it.
export type HistoryEntry = { date: string; command: string; family: string; isGate: boolean; isIterate: boolean }

export type Detail = {
  // The header fields, first line only, label then value. A field grown into
  // its own history is folded to its first sentence (ADR-039).
  header: Array<[string, string]>
  // `## Implementation`: one item per piece of the build, label then state.
  implementation: Array<[string, string]>
  // The newest Current Position subsection, as markdown.
  position: string
  asks: Ask[]
  open: OpenRow[]
  decisions: Decision[]
  // Every row of the register by status, in the vocabulary's order.
  statuses: Array<[string, number]>
  // The journey history, oldest first.
  history: HistoryEntry[]
}

export type Tab = 'position' | 'asks' | 'assumptions' | 'decisions' | 'matrix'

// The Matrix tab (ADR-030, view 1).

export type MatrixFile = { name: string; date: string; iter?: number }

// One residual's claimed cells, as [stressor, actor].
export type Claim = { id: string; title: string; cells: Array<[string, string]> }

export type MatrixRow = {
  id: string
  lens?: string
  // 0 empty, 1 hit, 2 unknown (which counts as 1 in every total).
  cells: number[]
  total: number
}

export type MatrixGrid = {
  file: string
  actors: string[]
  rows: MatrixRow[]
  colTotals: number[]
  total: number
  unknown: number
  claims: Claim[]
  residualsFile?: string
  // trace.py's BASE: the declared baseline, the actor-set changes since that
  // the matrix is not marked for, and the `scored pre-D<n>` marks it carries.
  baseline?: number
  stale: number[]
  marked: number[]
}

// What rests on a belief (ADR-030, view 3).

export type LookupItem = { id: string; isFound: boolean; title?: string; where?: string }

export type Lookup =
  | { kind: 'error'; message: string }
  | {
      kind: 'found'
      id: string
      status: string
      assumption: string
      validates: string
      groups: Array<{ label: string; items: LookupItem[] }>
      // Names in the cell that are not IDs, as written.
      other: string[]
      // Open rows whose own cell names this one.
      restsOnIt: string[]
    }

export type MatrixState = {
  files: MatrixFile[]
  // The file shown: the newest, or the one picked.
  file?: string
  grid?: MatrixGrid
  // A matrix matrix.py would reject: the first problem, and no grid.
  problem?: string
}

declare module 'claude-code' {
  interface PluginState {
    'restack-view': {
      view: View | null
      detail: Detail | null
      isBandOn: boolean
      // Whether the pane is up, so the band's button reads Open or Close view.
      isViewOpen: boolean
      tab: Tab
      matrix: MatrixState | null
      // The matrix picked in the tab's Select; null is the newest.
      matrixPick: string | null
      // '*' every residual's claims dimmed, '-' none, or one residual's id.
      residualPick: string
      isSortedByTotal: boolean
      // The first stressor of the Matrix tab's window.
      matrixOffset: number
      // The Assumptions tab's lookup: the last result, or none yet.
      lookup: Lookup | null
    }
  }
}
