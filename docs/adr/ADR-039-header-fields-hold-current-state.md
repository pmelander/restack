# ADR-039: Header Fields Hold Current State, in One Line

**Status:** Proposed

**Date:** 2026-12-14

**Deciders:** ReStack maintainers

**Technical Story:** the maintainer's screenshot of the journey pane on a
long engagement, 2026-12-14: "implementation status is currently just a dense
block of text".

**Implementation Status:** implemented

**Implemented Date:** 2026-12-14

**Implemented By:** ReStack maintainers

**Review Date:** 2027-06-14

## Context

`journey-state.md` opens with header fields: `Implementation status`,
`Design boundary`, `Terrain Type`, `Current Phase`. The template gives each one
line: `Implementation status: Design-only — nothing implemented | Partly
implemented: <what> | Implemented`. Nothing said how a field changes as the
engagement moves on.

On an engagement in its code phase, every `where` that touched the field kept
the old text and added to it: `(amended 2026-10-22, /restack-journey where:
slice four added)`, a `was: "..."` quote, a strikethrough over what stopped
being true. Nine slices later the field was a paragraph of about 2,400
characters. The current state was scattered through it, the amendments were
interleaved with it, sometimes mid-sentence, and the field's oldest notes
("Design-only. Nothing implemented") sat at its end. The journey pane draws
header fields as written, so it drew the paragraph.

The habit is a good one applied in the wrong place. ReStack keeps history
everywhere it matters: ADRs are superseded, not edited; the register's
status lines are append-only; the Journey History records every command. A
header field is the one place meant to answer "what is true now" in a line,
and the history of it is already in the Journey History entries.

## Decision

### 1. A header field is one line of what is true now

The rule lives in the tier-3 journey-state contract. When a field changes, it
is replaced. It never carries an `(amended ...)` note.

### 2. `journey.py state field` replaces it and keeps the old text

`state field "<Label>" --value "..."` writes the new value and moves the old
one, word for word, into `## Earlier values`, just above the Journey History:
`- <date> · **<Label>:** <old value>`. It refuses a value with an `(amended`
note, or over 300 characters, saying where the detail goes. The same value is
a no-op; a missing field is added. Nothing is lost, and nothing a person
wrote is rewritten by the script: the new line is the caller's.

### 3. Detail goes in a section

What won't fit one line goes in a section of its own. For a build:
`## Implementation`, one current-state line per piece
(`- **Slice two, offline unlock codes:** merged (PR 4122); dormant in
production`). The header line sums it up.

### 4. `check` notes an overgrown field, `where` rewrites it

`journey.py check` notes a header field with an amendment note, or past 300
characters. `/restack-journey where` step 6 rewrites every field it changed and
every one `check` notes, with `state field`. It is a note, not a canonical
problem: an overgrown field is still readable, and nothing should refuse to
write around it.

### 5. The pane folds what it finds

The restack-view mod folds an overgrown field to its first sentence and says
how much it left out (`folded: 9 amendments; /restack-journey where rewrites
this field`). It lists `## Implementation` as its own section on the Position
tab. The file is untouched: the view reads and never writes (ADR-029).

## Consequences

### Positive

- The pane, the band and anyone opening the file read the current state in a
  line.
- The history of a field is kept, in one place, in date order, instead of
  being spliced into its current value.
- A build in progress has a place for per-slice state that can grow without
  burying the header.

### Negative

- Existing engagements carry overgrown fields until a `where` rewrites them.
  The pane folds them meanwhile.
- `Earlier values` is a new section. A reader looking for what a field used to
  say has to know to look there; the Journey History says when it changed.
- The 300-character limit is a judgement. A field just under it can still be
  hard to read.

### Neutral

- Nothing changes a status, a decision or a date: `state field` replaces the
  one line its caller gives and moves the old text unchanged.

## Knock-on changes

| Document | What this decision invalidates | Done in the same step |
|---|---|---|
| `skills/restack-journey/scripts/journey.py` | `check`; no way to replace a field | updated: the note, `state field` |
| `scripts/preamble/journey-state.md`, `journey-files.md` | the contract; the command table | updated |
| `templates/journey-state-template.md` | no place for per-piece build state | updated: `## Implementation` |
| `skills/restack-journey/SKILL.md.tmpl` | `where` step 6 | updated: rewrite changed and overgrown fields (2.10.0) |
| `mods/restack-view/hooks/journey.ts`, `types/index.d.ts` | the header drawn as written | updated: the fold, the Implementation section |
| `tests/fixtures/journey/overgrown/`, `built/`, `tests/test_journey.py`, the mod's tests | — | added |
| `docs/VIEW.md`, the mod's README, QUICKREF, CLAUDE.md, CHANGELOG | the Position tab; the helper's commands | updated |

## Alternatives considered

### Fold it in the view only

- **Pros:** no format change, nothing for existing journeys to do.
- **Cons:** the file stays a jumble for every other reader, including the
  skills, which read the field before every probe.
- **Why rejected:** kept as the fallback for journeys not yet rewritten.

### Keep amendments, but at the end of the field

- **Pros:** the current state comes first.
- **Cons:** the field still grows without bound, and its history sits in two
  places: the field and the Journey History.
- **Why rejected:** the history already has a home.

### Let `journey.py migrate` rewrite overgrown fields

- **Pros:** one command for every existing journey.
- **Cons:** the new line is a summary, and a summary is judgement. `migrate`
  changes structure only, never content (ADR-023).
- **Why rejected:** the script moves the old text; the new line comes from
  `where`, with the architect watching.

## References

- ADR-023: journey files written by a helper
- ADR-029: a journey view as a mod
- ADR-032, ADR-033: the position, rewritten only by `where`
