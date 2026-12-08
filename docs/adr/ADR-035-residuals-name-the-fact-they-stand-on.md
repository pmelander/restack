# ADR-035: Residuals Name the Fact They Stand On

**Status:** Proposed

**Date:** 2026-12-08

**Deciders:** ReStack maintainers

**Technical Story:** a review of the `pstack` skill pack
(`cursor/plugins`, MIT), 2026-12-08. Its `blast-radius` skill holds that a
change which looks risky is usually safe because of one fact, and asks for
that fact to be proven by running code rather than argued in a write-up.

**Implementation Status:** implemented

**Implemented Date:** 2026-12-08

**Implemented By:** ReStack maintainers

**Review Date:** 2027-06-08

## Context

The toolkit asks for evidence for claims about the **existing** system.
`evidence.md` grades every claim about an actor, an integration or a path by
its source, and `/restack-discover` rates path and intent confidence before
the confidence gate.

A residual is a claim about the **future** system, and nothing grades it. The
matrix credits it with clearing cells, `matrix.py claims` checks that those
cells were 1 and went to 0 on the re-score, and the ADR records which
stressors it addresses. Every one of those checks takes the mechanism on
trust. A payment-intent queue clears "provider down", "spike" and "AZ loss"
because the queue keeps an intent until settlement acknowledges it. If the
queue in question drops unacknowledged messages after a broker failover, all
three cells come back at once, and the re-score never saw it, because the
re-score walks the map, and the map says the queue keeps messages.

The fact is usually one sentence, and it carries most of the residual's
credit. It is also the thing an inheritor most needs: when it stops being
true (a broker is swapped, a retention setting changes), the residual has
stopped working, whatever the matrix says. Today that sentence lives in the
architect's head, or in Context prose if it was written at all.

## Decision

### 1. A residual names the one fact it stands on

Residual identification gains a step: after proposing the residual against
the mechanism, write down the fact about that mechanism that makes it clear
the cluster. It is recorded in the residuals file as
`**Stands on:** <fact> · <level> · <evidence, or A-<n>>`, and the residual's
ADR copies it into its header.

### 2. The level says how far the fact got

Five levels, adapted from `blast-radius`:

| Level | Means |
|---|---|
| `asserted` | someone said so, and nothing checked it |
| `cited` | a document, a vendor page, or a line of code or config says so |
| `walked` | the failure was walked on the path map, and it does not reach the actor |
| `run` | a probe, a spike or a test against the real component showed it |
| `observed` | the running system has shown it |

The fact is taken as far down the list as is cheap, and the level says where
it stopped. `walked` is below `run` because the path map is a model.

### 3. Below `run`, the fact is an assumption

It goes into the register with `assume add`: the residual in `Depends on it`,
the check that would settle it in `Validates it`. That uses the machinery
ADR-031 already built: the row is load-bearing by construction, the ADR's
`Assumptions` line rests on it, and the work that settles it closes it. No
second register, no second vocabulary.

### 4. trace lists what a reader should open

`trace.py` gains `STAND`, a worklist like every other check (ADR-021):

- a residual-driven ADR with no `Stands on` line, counted from the first
  residual ADR that has one, so an engagement that predates the field is not
  buried in items;
- a fact below `run` that names no register row;
- `run` or `observed` with no evidence named;
- an **Accepted** ADR standing on a row still Open or Partly resolved. A
  Proposed one may: proposing on an unchecked fact is normal, deciding on one
  is the item.

The iterate gate runs `--only STAND` and names the residuals whose reduction
rests on a fact below `run`. `/restack-journey review` gains a thirteenth
failure, *Residuals on unchecked facts*.

## Consequences

### Positive

- The single most valuable sentence about a residual is written down, where
  an inheritor will look first, with how much anyone should trust it.
- An implemented residual's reduction can be weighed honestly at the iterate
  gate: a fact at `asserted` makes the forecast doubly a forecast.
- The register's load-bearing count now includes the facts the design's
  reductions rest on, which is where the real exposure sits.

### Negative

- One more line per residual and per residual ADR, and up to one register row
  each. At five residuals an iteration that is five rows, all of them
  worth having.
- The level is the architect's word. trace checks the shape and the register
  status, never whether a `run` was really run.
- An engagement adopting the field mid-way gets `STAND` items for every
  residual ADR after the first one that carries it.

### Neutral

- Nothing changes a status or a score. The register row is added by the same
  `assume add` the toolkit already uses, and closed the same way.

## Knock-on changes

| Document | What this decision invalidates | Done in the same step |
|---|---|---|
| `skills/restack-stressor/sections/residual-identification.md` | the five-step method; the R<n> format | updated: step 4, the level table, the `Stands on` line |
| `skills/restack-stressor/SKILL.md.tmpl` | `residues`, Done when | updated |
| `skills/restack-adr/sections/adr-format.md`, `SKILL.md.tmpl` | the header fields, `create` steps 3 and 10, Done when | updated |
| `skills/restack-journey/SKILL.md.tmpl` | iterate step 3; review's twelve failures | updated |
| `skills/restack-trace/scripts/trace.py`, `scripts/shared/trace.md` | the check list | updated: `STAND` |
| `tests/test_trace.py`, `tests/fixtures/trace/` | the planted defects | updated: ADR-0008, ADR-0010, ADR-0011, A-4 |
| README, QUICKREF, CLAUDE.md, CHANGELOG | the check codes, the failure count | updated |

## Alternatives considered

### Reuse the evidence table from `evidence.md`

- **Pros:** one vocabulary for all claims.
- **Cons:** its levels are sources (code read, a person asked, documentation),
  and a residual's fact is often about a component not built yet. "Walked on
  the map" and "run against the real component" are the distinction that
  matters for a future system, and the source table has neither.
- **Why rejected:** the levels answer a different question.

### Grade the residual, not a fact

- **Pros:** shorter; no new sentence.
- **Cons:** a grade on a whole residual averages the parts that are obviously
  true with the one that carries the credit. The point of `blast-radius` is
  that one fact usually decides it, and that fact is what gets checked.
- **Why rejected:** it hides the thing worth checking.

### Require `run` before an ADR can be Accepted

- **Pros:** strongest guarantee.
- **Cons:** in a design-only engagement nothing can be run yet, and the
  toolkit does not gate the architect's decisions on its own rules.
- **Why rejected:** decisions stay with the architect. trace lists the
  Accepted-on-open case; it does not block it.

## References

- ADR-021: trace checks as a worklist
- ADR-025: matrix arithmetic by script
- ADR-031: assumptions drained where the work settles them
- `pstack/skills/blast-radius/SKILL.md`, `cursor/plugins`, MIT licence
