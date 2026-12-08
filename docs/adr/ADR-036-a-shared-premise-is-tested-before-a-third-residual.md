# ADR-036: A Shared Premise Is Tested Before a Third Residual

**Status:** Proposed

**Date:** 2026-12-08

**Deciders:** ReStack maintainers

**Technical Story:** a review of the `pstack` skill pack
(`cursor/plugins`, MIT), 2026-12-08. Its `attack-the-premise` principle:
when two or more fixes that share one premise have failed the same gate,
suspect the premise, write it down, and test it before the next fix.

**Implementation Status:** implemented

**Implemented Date:** 2026-12-08

**Implemented By:** ReStack maintainers

**Review Date:** 2027-06-08

## Context

The stressor loop has a failure the iterate gate cannot see. A residual is
proposed against an actor's cluster; the re-score still has some of its
claimed cells at 1; the next iteration proposes another residual against the
same cluster. Both residuals were designed from the same diagnosis of the
actor's mechanism. If that diagnosis is wrong, the second residual misses
the same cells for the same reason, and so will the third.

A payment service hit by "provider outage" and "provider declines under
load" gets a retry with backoff. The re-score still has both cells. The next
iteration adds a circuit breaker. Both assume the provider's failures are
brief; the stressors still hitting are lasting outages and provider-side
policy. A third timing mechanism will not clear them either.

The tools see each piece and never the pattern:

- `matrix.py claims --after` reports, per residual, the claimed cells still
  1 after the re-score;
- `compare` shows the actor's column barely moved;
- the iterate gate's signal table reads "impact fell; critical-path actors
  still highly vulnerable" as **Iterate**, which proposes the third fix.

Nothing connects two residuals' misses on one actor, and nothing proposes
testing the diagnosis rather than adding to it.

## Decision

### 1. `matrix.py premise` finds the actors

`premise MATRIX MATRIX [MATRIX...] --claims RESIDUALS [RESIDUALS...]` takes
the iterations' matrices in order and one residuals file per round. A
residual **misses** a cell when the cell was 1 before it and the re-score
still has it at 1, with the stressor and the actor both still there. A
**premise candidate** is an actor where two or more distinct residuals
missed cells that are still 1 in the last matrix. Two residuals of the same
round count, as two fixes from one diagnosis. A miss a later round cleared is
reported as settled, not as a candidate.

For each candidate it lists the cells, which residuals missed each, and the
lens of the cells still hit. The distribution is the clue the premise
principle asks for: misses all on one lens say more than the count.

It finds where. It never states the premise: naming the belief two
residuals shared is the architect's diagnosis, as naming a cluster's
mechanism already is (ADR-025).

### 2. The premise is written down and registered

For each candidate, residual identification's third failure mode, *a third
residual on the same premise*, asks for the premise in one sentence, the
observation that would come out differently if it were false, and a
register row with that observation in `Validates it`. The register is where
an unverified belief already goes; a premise is one.

### 3. The iterate gate offers to test it

The gate gains step 10. From the second iteration on it runs `premise`, and
for each candidate adds **test the premise** to the brief: a walk, a
discovery probe or an ask, before another residual against that actor. The
signal table gains a row: the same cells surviving two residuals on one actor
leans **test the premise**. Choosing it is the architect's call.

## Consequences

### Positive

- The loop stops proposing a third fix on a diagnosis two fixes have
  already disproved, which is the most expensive way to iterate.
- A wrong diagnosis becomes a registered assumption with a check, so the
  next residual is designed from evidence.
- The misses are listed by round, which shows when a diagnosis went wrong.

### Negative

- A candidate can be noise: a cell left at 1 because the re-score was
  cautious, or two residuals that address different mechanisms on one actor.
  The output is a worklist and the brief has to say which.
- It needs every round's residuals file in the `**Clears N cells:**` format.
  An engagement that wrote residuals as prose gets nothing from it.
- One more step in the iterate gate, which is already the longest command.

### Neutral

- Read-only, like every other `matrix.py` command. No score changes.
- The original matrix fixtures produce no candidate, so the check is quiet
  where nothing failed twice.

## Knock-on changes

| Document | What this decision invalidates | Done in the same step |
|---|---|---|
| `skills/restack-stressor/scripts/matrix.py` | the command list | updated: `premise` |
| `skills/restack-stressor/sections/residual-identification.md` | "Two failure modes" | updated: a third |
| `skills/restack-stressor/SKILL.md.tmpl` | the command table, `residues`, `iterate`, Done when | updated |
| `skills/restack-journey/SKILL.md.tmpl` | iterate steps 10 to 13; the signal table | updated |
| `tests/test_matrix.py`, `tests/fixtures/matrix/premise-*` | — | added |
| QUICKREF, CLAUDE.md, README, CHANGELOG | the command list | updated |

## Alternatives considered

### Flag every residual whose claimed cells stayed at 1

- **Pros:** simpler; `claims --after` already does it per residual.
- **Cons:** one miss is a residual that did less than forecast, which the
  iterate gate already weighs. The premise signal is the repeat: two fixes
  failing the same way.
- **Why rejected:** it exists, and it is not this signal.

### Group by stressor instead of by actor

- **Pros:** a stressor that survives every residual is interesting too.
- **Cons:** residuals attach to actors, and the diagnosis that can be wrong
  is about an actor's mechanism. A stressor surviving residuals on different
  actors is a different finding, about the stressor.
- **Why rejected:** the premise lives on the actor.

### Have the script propose the premise

- **Pros:** less work at the gate.
- **Cons:** the premise is a diagnosis, and a model writing it from the cell
  list pattern-matches to the familiar fix, the failure residual
  identification already warns about.
- **Why rejected:** the script finds where; the architect names what.

## References

- ADR-025: matrix arithmetic by script
- ADR-028: residuals challenged by removal
- ADR-031: assumptions drained where the work settles them
- `pstack/skills/principle-attack-the-premise/SKILL.md`, `cursor/plugins`, MIT licence
