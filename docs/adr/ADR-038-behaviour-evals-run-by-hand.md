# ADR-038: Behaviour Evals, Run by Hand Before a Release

**Status:** Proposed

**Date:** 2026-12-09

**Deciders:** ReStack maintainers

**Technical Story:** a spike, 2026-12-08, prompted by `pstack`'s `no-prose`
(`cursor/plugins`, MIT), which tests agent-facing instructions by running
them. Four runs of `claude plugin eval` against invented journeys, $2.07 in
all.

**Implementation Status:** implemented

**Implemented Date:** 2026-12-09

**Implemented By:** ReStack maintainers

**Review Date:** 2027-06-09

## Context

ReStack is prose read by a model. `tests/` proves the scripts behave
(`journey.py`, `matrix.py`, `trace.py`), and `check_skills.py` proves paths
resolve and generated files are untouched. Nothing proves a skill does what its
text says.

Every behaviour bug of autumn 2026 was in that gap, and each was found by the
architect in a live engagement:

- `where` asked filler questions while the journey waited (ADR-033);
- a stale position and a recorded wait contradicted each other (ADR-033's
  amendment);
- briefs were packed into the question card and drawn half-width (ADR-034);
- an interrupted brief could not be re-issued, because nothing kept it
  (ADR-037, found by the spike itself).

`claude plugin eval` runs a prompt against a plugin in an isolated session,
with only that plugin loaded, and grades the run: tool calls with their
arguments, the final message, files left in the working folder, and an LLM
judge.

### What the spike found

- **It catches this class of bug.** "Asked nothing", "wrote nothing", "no
  `Next:` line" and "names who it waits on" are mechanical graders, and the
  `where` case passed all nine on the current skill.
- **ReStack isn't a plugin.** The eval targets a plugin root, and ReStack
  installs loose skills (ADR-019). A wrapper has to be built.
- **Each run starts in an empty folder.** A scaffold script lays the journey
  down; it has to date the files, or `where` reads them as changed since the
  position and runs the full assessment.
- **`AskUserQuestion` is removed in an eval run**, even when allowed. Skills
  fall back to the lettered options in `decision-brief.md`. The call's shape
  can't be graded, and nothing after an answer can be run.
- **On Windows the agent gets no shell**, so the skills' helper scripts don't
  run inside a case. The scaffold needs Git's bash ahead of WSL's launcher.
- **Runs cost $0.31 to $0.77** on the default model. An LLM judge reading the
  final message costs about $0.01; reading the whole trace, $0.27.
- **The judge reads criteria literally.** A reply that repeated the
  position's own "when an answer arrives, run `where`" failed a judge told
  "proposes no other command", until the criteria said what is not a fail.

## Decision

### 1. Behaviour evals live in `evals/`

One folder per case: `case.yaml` in the eval schema (1.1), `skills.txt` naming
the skills it loads, and `project/` holding the files the run starts from.
Fixtures are invented, as everywhere here. Three cases to start:
`where-waiting`, `where-open-brief` and `where-stale`, one per behaviour the
autumn's fixes established.

### 2. A runner builds the plugin

`scripts/run_evals.py` builds one plugin per case in a temporary folder, with
only the case's skills, so a hand-off at the end of a command stops instead of
running a second skill. It generates the scaffold, which copies `project/` and
dates every file to the journey's last recorded date. It always passes:
`--no-publish`, `--ablation none`, a per-case cost cap, and the Sonnet judge.
On Windows it puts Git's bash first on PATH; elsewhere it allows Bash, so the
helper scripts run. `--dry-run` builds and prints without spending.

The repository doesn't become a plugin: a committed `plugin.json` would make it
installable as one, change how its commands are named, and sit beside the
copy-only install (ADR-019) as a second way in.

### 3. Run by hand, before a release that changes behaviour

An eval run is a real session on the maintainer's login and costs money. It
doesn't run in CI: that needs an API key stored in GitHub and spends on every
push. `tests/test_evals.py` runs in CI instead and spends nothing: it checks
every case loads, its journey is canonical and in the state the case claims,
and the generated scaffold reproduces it.

### 4. Cases grade what a reader could check

Mechanical graders first. An LLM judge only for what a pattern can't see, on
the final message unless the trace is needed, with criteria that say what does
not fail as well as what does.

## Consequences

### Positive

- The behaviours the last four fixes established have a test that runs the
  skill, not just its scripts.
- A behaviour fix can now start from a failing case, as a script fix starts
  from a failing unit test.
- It finds bugs on its first runs. The spike found that an interrupted brief
  could not be re-issued (ADR-037). The first run of `where-stale` found
  `where` asking a question before writing a stale position, leaving the
  stale one on disk (ADR-033, decision 6).

### Negative

- Each full run costs roughly $3 to $7, and it's easy to forget. A release
  that skips it ships behaviour nobody ran.
- The question card itself stays untested: the half of ADR-034 that fixed the
  half-width card has no case.
- On Windows the cases test the skills' by-hand path, not the helper path an
  architect with a shell gets.
- A case can pass by luck: three runs is a small sample, and the judge is a
  model too.

### Neutral

- Results stay local, under `evals/results/`, ignored by git.
- Running in CI stays open. It needs a key, a budget and an owner; until
  then, the release checklist carries it.

## Knock-on changes

| Document | What this decision invalidates | Done in the same step |
|---|---|---|
| `evals/` | — | added: three cases, README |
| `scripts/run_evals.py` | — | added |
| `tests/test_evals.py` | — | added |
| CLAUDE.md | the structure, the build commands | updated |
| `skills/restack-journey/SKILL.md.tmpl`, ADR-033 | `where` asked before writing a stale position | updated: decision 6, write before you ask |
| CHANGELOG | — | updated |

## Alternatives considered

### Run the evals in CI

- **Pros:** nobody has to remember them.
- **Cons:** an API key as a repository secret on a public repository, and a
  cost on every push, for cases that change rarely.
- **Why rejected:** not yet. It is a decision about a credential and a budget,
  and it can be made on its own.

### Make the repository a plugin

- **Pros:** `claude plugin eval .` with no runner.
- **Cons:** it changes how the commands are named for anyone who installs it
  that way, and opens a second install path beside ADR-019's.
- **Why rejected:** the runner's wrapper costs a page of code and changes
  nothing for users.

### Keep finding these bugs in live engagements

- **Pros:** free.
- **Cons:** each one cost an architect a confusing session before it was
  reported, and four of them in one autumn is a pattern.
- **Why rejected:** that is the status quo this replaces.

## References

- ADR-019: copy-only install
- ADR-032, ADR-033, ADR-034, ADR-037: the behaviours the first cases hold
- `evals/README.md`
- `pstack/skills/no-prose/SKILL.md`, `cursor/plugins`, MIT licence
