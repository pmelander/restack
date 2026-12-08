# Decisions Log

Every gate and every brief, numbered journey-wide. A brief takes its number
when it is issued: `journey.py decision open` writes its entry with
`**Answer:** (open)`, and `journey.py decision answer` fills it in when the
architect answers. `journey.py decision brief` saves the brief as issued in
`briefs/D<n>.md` and adds the `Brief` line. An entry still `(open)` is a
brief that was interrupted: it is re-issued from that file, unchanged, under
the same number, never answered on the architect's behalf. Numbers are never
reused.

Append-only. Each entry is a level-2 heading, newest at the end. Once
answered, an entry is not edited: a decision that reverses it is a new entry
that names the one it supersedes. Entries without a `D<n>` (events that were
not briefs) are allowed and are not numbered.

## D1 · YYYY-MM-DD · [one-line question]

- **Gate:** [terrain | confidence | iterate | approach | brief]
- **Brief:** [briefs/D<n>.md — the brief as issued; absent on entries opened before briefs were kept]
- **Answer:** [the option chosen, in the architect's words]
- **Rationale:** [one or two lines]
- **Changes the actor set:** [no | yes: added/removed <actor>. Matrices scored before this are `scored pre-D1`]
- **Assumptions:** [none | settles A-<n>, ...; changes A-<n>; raises A-<n>]
- **Supersedes:** [— | D<n>]

`Assumptions` says what the decision did to the register (ADR-031): rows it
answers (`settles`), rows whose meaning or footing it alters (`changes`), and
rows registered because of it (`raises`). It records the claim. Each settled
row's status is still the architect's, written with `assume status`.
