# ADR-037: An Open Brief Is Saved When It Is Issued

**Status:** Proposed

**Date:** 2026-12-08

**Deciders:** ReStack maintainers

**Technical Story:** an eval spike, 2026-12-08. `/restack-journey where` on an
invented journey with an open brief (D5) found it could not do what
`decision-brief.md` asks: re-issue an interrupted brief unchanged. The log
held only D5's title. The run said so and offered to answer, withdraw or
leave D5 open, rather than invent options.

**Implementation Status:** implemented

**Implemented Date:** 2026-12-08

**Implemented By:** ReStack maintainers

**Review Date:** 2027-06-08

## Context

A brief takes its number when it is issued: `journey.py decision open` writes
the entry with `Answer: (open)` (ADR-023). If the session ends before the
architect answers, `decision-brief.md` says the brief is "not an answer" and
must be re-issued unchanged, the brief and the call, on resumption.

The brief itself lived only in the conversation. The log entry has the
one-line question, the gate and empty fields; the aspiration, the ELI10, the
options with their ✅ and ❌, the recommendation and the net line are gone
with the session. So the rule promised something the files could not
provide. A resumed session could only:

- rebuild the brief and present it as the original, which it is not;
- or, as the spike's run did, say it can't and ask whether to answer,
  withdraw or wait. That is honest, but the architect then answers without
  the options they were first shown, and an unanswered gate stays unanswered.

The longer a journey runs, the more often this happens: a gate opened before a
weekend, a host restart, a brief issued while asks were out.

## Decision

### 1. A brief is saved before its call

After `decision open` and before the `AskUserQuestion` call, the brief is
written to a scratch file and saved with
`journey.py decision brief D<n> --file <path>`. The helper copies it to
`docs/journey/briefs/D<n>.md` and adds `- **Brief:** briefs/D<n>.md` to the
entry, after `Gate`. It refuses:

- a file whose headings do not name `D<n>`: a brief saved under the wrong
  number is re-issued as the wrong decision;
- an entry already answered: a brief is saved when it is issued;
- a different text for a `D<n>` that already has one: a re-issue is
  unchanged, and a changed question is a new decision that supersedes it.

Saving the same text again is a no-op, so a re-issue can run the same step.

### 2. A re-issue reads the saved brief

On resumption the brief is re-issued from `briefs/D<n>.md`. With no saved
brief (an entry from before this, or written without the helper), it is
rebuilt from the question and the journey as it now stands, headed
`(rebuilt <date>; the original was not saved)`, with one line saying its
options may differ from the first ones. Then it is saved and issued.

### 3. `check` and `where` surface open decisions

`journey.py check` lists each open decision and whether its brief is saved.
`/restack-journey where` re-issues an open brief after restating the position,
even when the position is current (ADR-033), and stops on it instead of
ending `DONE`. An unanswered question is not part of the position, and a
`where` that restates the wait while a gate sits open hides the gate.

### 4. The brief stays as the record

After the answer, the file stays and the `Brief` line stays. The entry then
carries the answer and the options it was chosen from.

## Consequences

### Positive

- The rule in `decision-brief.md` can be honoured: an interrupted brief comes
  back exactly as it was asked.
- An answered decision keeps the options and tradeoffs it was chosen from,
  which the one-line rationale never held.
- An open gate can't disappear behind a `where` that only restates the wait.

### Negative

- One more step per brief: a scratch file and a command, every time.
- A new folder in `docs/journey/`. Engagements that copy the journey folder
  by hand need to copy it too.
- Briefs issued before this have nothing saved; they are rebuilt, and say so.

### Neutral

- Nothing changes a status or a decision. `decision brief` writes a file and
  one field, and refuses on an answered entry.
- The restack-view mod and trace read the log as before: both ignore field
  lines they don't know.

## Knock-on changes

| Document | What this decision invalidates | Done in the same step |
|---|---|---|
| `skills/restack-journey/scripts/journey.py` | the decision commands; `check` | updated: `decision brief`, `open:` lines in `check` |
| `scripts/preamble/decision-brief.md` | "re-issue it unchanged" with nothing to re-issue from | updated: save before the call; re-issue from the file, or rebuild and say so |
| `scripts/preamble/journey-files.md`, `journey-state.md` | the command table; the journey files | updated |
| `templates/decisions-log-template.md` | the entry fields | updated: `Brief` |
| `skills/restack-journey/SKILL.md.tmpl` | `where` step 1 | updated: an open decision is re-issued, then STOP |
| `tests/test_journey.py` | — | added: save, link, no-op, refusals, `check` |
| QUICKREF, CLAUDE.md, CHANGELOG | the helper's commands | updated |

## Alternatives considered

### Keep the brief inside the log entry

- **Pros:** one file; nothing new to copy.
- **Cons:** briefs run to forty lines with their own `###` headings, and the
  log is read top to bottom by people and by two parsers. Forty entries'
  worth of briefs turns the log into the archive of every option ever shown.
- **Why rejected:** the log stays the index, and the brief sits beside it.

### Change the rule: rebuild every interrupted brief

- **Pros:** no new step and no new files.
- **Cons:** a rebuilt brief offers what the model thinks now, not what the
  architect was shown, and a rebuilt brief presented as the original is the
  failure the "re-issue unchanged" rule exists to stop.
- **Why rejected:** kept only as the fallback, labelled as rebuilt.

### Ask instead of re-issuing (what the spike's run did)

- **Pros:** honest without any new machinery.
- **Cons:** the architect answers without the options, or the gate waits
  for a brief nobody can produce.
- **Why rejected:** it is the right behaviour when nothing is saved, and the
  wrong default.

## References

- ADR-023: journey files written by a helper
- ADR-033: a wait is a next move
- ADR-034: briefs written in the message
- `scripts/preamble/decision-brief.md`, *If a brief is interrupted or rejected*
