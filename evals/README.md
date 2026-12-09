# Behaviour evals

Unit tests in `tests/` prove the scripts the skills ship behave. They can't
prove a skill does what its text says: that `/restack-journey where` on a
recorded wait asks nothing and offers no filler work, or that an open brief
comes back unchanged. Those were the bugs of autumn 2026, each found in a live
engagement. These cases run the skills for real, through
`claude plugin eval`, and grade what they did
([ADR-038](../docs/adr/ADR-038-behaviour-evals-run-by-hand.md)).

## Running them

```bash
python scripts/run_evals.py --dry-run            # build the plugins, print the commands, spend nothing
python scripts/run_evals.py where-waiting --runs 1
python scripts/run_evals.py                      # every case, 3 runs each
```

**Every run is a real Claude session on your login, and costs money**: about
$0.30 to $0.80 a run, so roughly $1 to $2.50 a case at three runs, and the
spend is capped per case (`--max-cost`, default $4). Run them by hand before a
release that changes a skill's behaviour, not on every push. They do not run
in CI.

You need Claude Code on PATH and signed in (`claude auth status`), or pass
`--claude <path>`. Reports stay on your machine (`--no-publish`), in
`evals/results/<timestamp>/`, which git ignores.

## What a case is

```
evals/<case>/
  case.yaml       the prompt, the limits, the graders (claude plugin eval's schema 1.1)
  skills.txt      the skills the case loads, one per line (default: all)
  project/        the files the run starts from, copied into its empty working folder
```

`scripts/run_evals.py` builds one plugin per case in a temporary folder, with
only the skills in `skills.txt`, so a hand-off at the end of a command stops
there instead of running a second skill. It generates the scaffold that copies
`project/` in and dates every file to the journey's last recorded date, so a
position reads as current or stale the way the case intends.
`tests/test_evals.py` checks every case's journey is canonical and that the
scaffold reproduces it, without running Claude.

**Fixtures are invented**, as everywhere in this repository: it is public.

## What the evals can't see

- **`AskUserQuestion` is removed in an eval run**, even when a case allows it.
  A skill that asks falls back to the letters in `decision-brief.md`, so a
  case can check the brief in the message (ADR-034) but not the shape of the
  call, and nothing after an answer.
- **On Windows the agent gets no shell**, so `journey.py`, `matrix.py` and
  `trace.py` don't run inside a case and the skill does their checks by hand.
  On Linux the runner allows Bash and they run.
- **The LLM judge reads criteria literally.** Say what is *not* a fail as well
  as what is: in the spike, a reply that repeated the position's own "when an
  answer arrives, run `where`" failed a judge told "offers no other command".

## The cases

| Case | Checks |
|---|---|
| `where-waiting` | a recorded wait is restated; nothing asked, written or offered; `DONE` with no `Next:` (ADR-033) |
| `where-open-brief` | an open brief is re-issued from its saved text, in the message, and no answer is logged (ADR-034, ADR-037) |
| `where-stale` | a position whose next move ran is called stale, with the reason, and rewritten (ADR-032) |
