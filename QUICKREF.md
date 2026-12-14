# ReStack — Quick Reference

Every command, in journey order. Type `/restack` in Claude Code to see them all.

```bash
git clone --depth 1 https://github.com/pmelander/restack.git restack-install
cd restack-install && ./setup          # Windows: .\setup.ps1
```

The install is a copy in `~/.claude/skills`; the clone can be deleted.
`./setup --dry-run` shows what would change · `/restack-upgrade` to update
later, no clone needed. A one-line notice appears at most once a
day when a newer version is out; `/restack-upgrade off` turns it off.
`./setup --mods` adds the journey band above the prompt and the `/restack-view`
pane: position and rhythm, waiting asks, the register and what rests on an
assumption, decisions, and the impact matrix; `/restack-view band off` hides the band. See
[The journey view](docs/VIEW.md) and [INSTALL.md](INSTALL.md).

---

## The shape of an engagement

```
/restack-journey start           classify terrain, map the route
        ↓
/restack-discover ...            brownfield & minefield only
        ↓
   ═══ CONFIDENCE GATE ═══       do we know this system well enough to stress it?
        ↓
/restack-stressor walk           ┐
/restack-stressor generate       │
/restack-stressor analyze        │  the loop
/restack-stressor residues       │
        ↓                        │
   ═══ ITERATE GATE ═══          ┘  is impact low enough, or do we loop?
        ↓
/restack-adr create              document each residual as a decision
/restack-solution-doc hld        capture the design
/restack-design-review complete  validate it
        ↓
/restack-journey cadence         the rhythm once it is live
```

### The three gates

The workflow **stops** at each of these and waits for you. They are not
recommendations you can read past.

| Gate | Where | Settles |
|---|---|---|
| **Confidence** | `/restack-discover confidence` | do we understand the system well enough to stress it? |
| **Iterate** | `/restack-journey iterate` | is impact low enough to proceed, or do we loop? |
| **Approach** | wherever two viable designs exist | which way, and is it a one-way door? |

A gate reached with **low confidence on an irreversible decision** routes
backwards to discovery, not forwards to a choice.

### The next move

A command that leads somewhere names `Next:` and runs it, without asking. The
chain pauses only for questions (gates, confirms, a close call between two
moves that each change what the next gate needs), each asked as a choice.
Interrupt to redirect. When the next step waits on people outside the design,
the run says who, leads with the asks not yet sent, and stops: a wait is a
next move.

---

## Orchestration

```bash
/restack-journey start           # classify terrain, map the route, name the first move
/restack-journey where           # mid-journey: where am I, what was skipped, what next
/restack-journey iterate         # THE ITERATE GATE — loop or proceed
/restack-journey review          # health check against the thirteen journey failures
/restack-journey cadence         # ongoing rhythm for a live system
/restack-journey migrate         # old-shape journey files to the canonical one (dry run first)
/restack-journey asks [who]      # you answer what you can; the rest, one section per team
/restack-journey settle [scope]  # rows that look answered, put to you one at a time
```

State lives in `docs/journey/` — position, iteration history, decisions,
assumptions. Read at the start of every command, written at the end, through
`journey.py` (ships in `/restack-journey`), which keeps each file in its one
canonical shape:

```bash
journey.py decision open "<question>"     # a brief takes its number when issued
journey.py decision brief D7 --file <f>   # save it as issued, for a re-issue (briefs/D7.md)
journey.py state field "<Label>" --value "..."   # one line of current state; the old kept under Earlier values
journey.py decision answer D7 --answer "..." --rationale "..." --actors no --assumptions none
journey.py assume add "<belief>" --source S --validates V --depends D
journey.py assume status A-12 "Partly resolved" --why "..."   # --why from the record
journey.py assume sync A-12 | --all       # row cells from the last status line
journey.py decision note D7 --actors no   # an answered decision that never said (or --assumptions)
journey.py assume add "..." ... --ask BI  # an ask: only someone outside the design can settle it
journey.py assume route A-12 "BI"         # route an existing row (after the architect confirms)
journey.py assume asked A-12 A-14 --to BI # they went out; statuses unchanged
journey.py assume unasked A-12 --why "..." # that send never happened; cancels it
journey.py asks [BI]                      # open asks by recipient, last asked when (read-only)
journey.py assume add "..." ... --kind test # decide | test | observe: where the row drains
journey.py assume kind A-12 decide        # set a row's kind (after the architect confirms)
journey.py assume touching D12 ADR-31     # not-closed rows naming what the work touched (read-only)
journey.py assume show A-12               # a row and its own history (read-only)
journey.py register                       # exposure, load-bearing, age, four worklists (read-only)
journey.py history add --command "/restack-adr update 0007" --outcome "..."   # every command; notes a stale position
journey.py check | migrate [--write]     # is it canonical, how old is the position; convert an old shape
```

## Discovery — brownfield and minefield

```bash
/restack-discover paths          # map what is actually there; settle the boundary
/restack-discover actor <name>   # what an actor really does, vs what docs claim
/restack-discover intentions     # trace one intention until it resolves or dies
/restack-discover gaps           # prioritise unknowns: impact × likelihood × cost to close
/restack-discover organisation   # map resistance, translate it into stressors
/restack-discover confidence     # THE CONFIDENCE GATE — ready to walk?
```

Confidence thresholds rise with terrain. In brownfield an unknown becomes a
registered assumption; in a **minefield an unknown on a critical path blocks**.

## Stressor analysis

```bash
/restack-stressor walk [path] ["stressor"]   # traverse a path, actor by actor
/restack-stressor generate [count]           # 20-30 across 7 categories, incl. absurd
/restack-stressor analyze                    # build the impact matrix
/restack-stressor vulnerabilities            # concentration, clusters, flatness, zeros
/restack-stressor residues                   # residuals by mechanism, ranked by leverage
/restack-stressor iterate                    # re-walk, per-actor before/after
/restack-stressor ablate [target]            # challenge a residual by removing it on paper
/restack-stressor workshop                   # facilitate with a group
/restack-stressor compliance <pack>          # inject a regulatory stressor pack
/restack-stressor import <file> [sheet]      # import an existing matrix
```

The arithmetic is `matrix.py` (ships in `/restack-stressor`); the skill runs it,
and it never scores a cell. A `?` counts as 1.

```bash
matrix.py totals <matrix> [--write]                # margins, unknowns, reading aids
matrix.py compare <before> <after>                 # per-actor table, both totals
matrix.py claims <residuals> <before> [--after <after>]   # each claimed cell checked
matrix.py rollup <matrix> --groups <file>          # columns summed by shared substrate
matrix.py ablate <matrix> --remove <COLS> ...      # a removal scored from your row classes
matrix.py premise <m1> <m2> [<m3>...] --claims <r1> [<r2>...]   # actors two residuals missed on
```

## Event statements as stressors

```bash
/restack-events batch [n]                    # sample, render, validate - default 30
/restack-events specs [n]                    # draw specs only, no renders
/restack-events validate <statements> <specs>
/restack-events tune                         # retune taxonomy weights
```

Randomness lives in the sampler, not the model. `grounding` decides how much
of the system each renderer sees: `aimed` stressors find cracks in known
structure, `uncoupled` ones - drawn blind of the system entirely - find the
cracks nobody was looking for. A batch carries both by construction.

Expect uncoupled rows to score zero against every actor. That is a finding
about the system's coupling to the world, not waste - do not drop them.

Scoring is **binary** — 1 if the stressor reaches the actor, 0 if not. Not a
simplification: severity scales let uncomfortable stressors get argued down, and
what you want is breadth of exposure, not depth of any one failure.

`/restack-stressor compliance list` shows available packs. GDPR ships as a
worked example.

**Outside opinion.** `generate` and `residues` offer a cross-model second read —
Codex if installed, otherwise a fresh subagent. It asks first, and asks *what
may leave*: anonymised is the default, because the method works on mechanism and
needs no real names. Stressors it returns are tagged `external`. Offered on a
one-way-door design review too; never at a gate, where an outside model knows
less about your system than you do.

## Decide and record

```bash
/restack-adr create <title>      # with reversibility + the residual it implements
/restack-adr list                # flags ADRs past their review date
/restack-adr update <number>     # account point by point, then supersede rather than rewrite
/restack-adr review <number>     # outcome review: predicted vs happened
/restack-adr search <term>       # searches alternatives too — finds what you rejected
/restack-adr template

/restack-tech-stack recommend                    # a stack, seven dimensions each
/restack-tech-stack evaluate <tech>              # incl. "what would make this wrong?"
/restack-tech-stack compare <a> vs <b>           # weighted before scoring
/restack-tech-stack migrate from <old> to <new>  # starts from "probably don't"
/restack-tech-stack report
/restack-tech-stack retro <tech>                 # how did that choice play out?

/restack-solution-doc hld                # actors, paths, and what each residual defends against
/restack-solution-doc lld [component]    # only where an LLD is warranted
/restack-solution-doc deployment         # incl. what CANNOT be rolled back
/restack-solution-doc runbook            # incl. what NOT to do at 3am
/restack-solution-doc complete
/restack-solution-doc update <type>
/restack-solution-doc review <type>

/restack-design-review architecture      # boundaries, coupling, state, blast radius
/restack-design-review data              # ownership, dual writes, consistency, recovery
/restack-design-review api               # contract, evolution, error semantics
/restack-design-review security          # threat model first, not a control list
/restack-design-review performance       # shape, not speed
/restack-design-review consistency       # do the documents still agree with each other?
/restack-design-review complete          # all five, then consistency
/restack-design-review self-check        # author's review: you review, it challenges and adds
```

Every design review triages findings first — *system* findings classify against
the matrix as **A** matrix caught it, residual missing · **B** residual present
but not working · **C** matrix should have caught it · **D** genuinely new;
*artifact* findings (documents disagreeing with each other) are reported
separately. Mostly **C** is a discovery problem wearing a review's clothes;
mostly artifact means the analysis is sound and the docs are not keeping up.

## Build it

```bash
/restack-cloud design <architecture>     # primitives named as the residuals they are
/restack-cloud iac <provider>            # terraform | cloudformation | bicep | cdk
/restack-cloud review                    # six pillars, then what they cannot reach
/restack-cloud cost <analysis>           # checks the matrix before removing anything
/restack-cloud migrate <to-cloud>        # six R's; Retire checked first
/restack-cloud dr                        # tier derived from stressors, not picked

/restack-capacity estimate               # arithmetic shown, assumptions inline
/restack-capacity scale <strategy>       # horizontal|vertical|auto|database|cache|cdn
/restack-capacity bottleneck             # ceilings, not utilisation; names the second one
/restack-capacity load-test              # validates residuals, not just throughput
/restack-capacity forecast               # a trigger and a lead time, not a line
/restack-capacity right-size             # separates over-provisioning from headroom
```

## Get better at it

```bash
/restack-arch-learning analyze           # predicted vs happened; diagnose each miss
/restack-arch-learning outcomes          # which decisions have no recorded outcome
/restack-arch-learning retrospective     # facilitated, evidence circulated first
/restack-arch-learning lessons           # routed to where they act, not to a document
/restack-arch-learning patterns          # candidates for extraction
/restack-arch-learning trends            # miss types, estimate bias, iteration counts

/restack-patterns extract                # three independent instances or it is not one
/restack-patterns catalog                # indexed BY PROBLEM
/restack-patterns suggest <scenario>     # checks the context boundary against your case
/restack-patterns effectiveness          # incl. abandonments — the strongest signal
/restack-patterns anti-patterns          # incl. why people keep choosing it
/restack-patterns evolve                 # promote, amend, deprecate — never delete

/restack-evolve assess                   # change cost measured with real changes
/restack-evolve fitness-functions        # automated checks that residuals still hold
/restack-evolve brittleness              # what stops the stressor loop converging
/restack-evolve increment                # seam first; cleanup is a step, not an intention
/restack-evolve health                   # a muted fitness function is a failed control
/restack-evolve coach                    # asks; does not answer

/restack-capability-assessor assess      # practice under deadline, not knowledge
/restack-capability-assessor gaps        # what it costs now, not the lowest score
/restack-capability-assessor roadmap     # attached to live work or it will not happen
/restack-capability-assessor track       # "what got in the way?", not "why didn't you"
/restack-capability-assessor exercises   # deliberate practice with a feedback loop
/restack-capability-assessor compare     # practices, never scores
```

## Utility and maintenance

```bash
/restack-upgrade                         # pull, reinstall, show what changed
                                         #   also repairs a broken install
/restack-upgrade check                   # verify every indexed section is installed
/restack-upgrade snooze [days]           # hide the daily update notice (default 7 days)
/restack-upgrade off                     # turn the update check off; `on` to undo
/restack-upgrade retire-local            # move old ReStack copies out of this project's .claude
/restack-upgrade retire-local --profile  # the same for ~/.claude (pre-prefix installs)

/restack-excel read <file> [sheet]       # to a markdown table
/restack-excel preview <file> [rows]     # check the shape first
/restack-excel sheets <file>
/restack-excel convert <file> [sheet]    # write to a file instead of the chat

/restack-trace [docs]                    # where the documents drift: a worklist to confirm
/restack-trace only KO,AM [docs]         # some checks: REF REG KO AM SUP BASE MX ALERT PH PDF STAND
/restack-trace terms <term>...           # after an amendment: unmarked uses of the replaced terms
/restack-trace refs ADR-12               # every citation, marked or unmarked
```

`/restack-design-review consistency`, `/restack-journey review`, `/restack-adr
update` and `/restack-solution-doc update` run trace themselves. Its items are
places to look, never findings: confirm each in the document.

---

## Vocabulary

Used precisely by every skill. Full definitions in [RESIDUALITY.md](RESIDUALITY.md).

| | |
|---|---|
| **Aspiration** | what the system should achieve — every decision is measured against it |
| **Intention** | a signal defining what happens next; connects actors |
| **Actor** | anything that acts on an intention — service, module, queue, person |
| **Path** | a sequence of actors connected by intentions. Paths never fork; a fork is a new path |
| **Stressor** | a fact or force outside your current understanding |
| **Residual** | a discrete change — new actor, intention, or path — that persists after the stressor |
| **Walk** | traversing a path to see what each actor does as an intention propagates |
| **Terrain** | greenfield / brownfield / oilfield / minefield — sets thresholds and route |

---

## Where things are written

```
docs/journey/          journey-state, iteration history, decisions log, assumptions
docs/discovery/        path maps, actor profiles
docs/stressor-analysis/ stressor sets, matrices, residuals
docs/adr/              decisions
docs/architecture/     HLD, LLDs, evolvability assessments
docs/deployment/       deployment guide
docs/operations/       runbook
docs/reviews/          design review reports
docs/patterns/         pattern catalog, indexed by problem
docs/learning/         outcome analyses, retrospectives
```

---

## Everyday recipes

| I want to... | Run |
|---|---|
| Start anything | `/restack-journey start` |
| Pick up someone else's engagement | `/restack-journey where` |
| Understand a system before changing it | `/restack-discover paths` → `actor` → `confidence` |
| Find out what will break it | `/restack-stressor walk` → `generate` → `analyze` |
| Get stressors nobody would have thought of | `/restack-events batch` |
| Decide whether to keep iterating | `/restack-journey iterate` |
| Check whether something should come out | `/restack-stressor ablate` |
| Send what we need from other teams | `/restack-journey asks` |
| Know what the design actually rests on | `/restack-journey settle` |
| Record a decision properly | `/restack-adr create` |
| Check a design before building | `/restack-design-review complete` |
| Find where the documents disagree, fast | `/restack-trace` |
| Work out how big it needs to be | `/restack-capacity estimate` |
| Know why every change is expensive | `/restack-evolve brittleness` |
| Find out if we are getting better | `/restack-arch-learning trends` |
| Handle a regulation | `/restack-stressor compliance <pack>` |
