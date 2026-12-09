<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/restack-lockup-on-dark.svg">
  <img src="assets/restack-lockup-on-light.svg" alt="ReStack" height="64">
</picture>

# ReStack

**Architecture skills for Claude Code, built on Residuality Theory.**\
**The spec in spec-driven development, stressed before anything is built from it.**

Seventeen skills — fourteen that do the work of designing systems which
survive things nobody predicted, and three utilities: spreadsheets in, document
drift found, updates installed. The skills run the method and keep the record:
discovery, stressor analysis, decisions, documentation, and the consistency of
a long engagement. You make the calls.

An optional view keeps the engagement on screen: one line above the prompt
that says where the journey stands, and a pane that draws the matrix, the
waiting and the weight a belief carries ([The journey view](docs/VIEW.md)).

---

## Spec-driven development needs a spec worth driving from

Spec-driven development makes the specification the source of truth: write it
first, then let agents plan, break down and implement against it. The idea is
right. It moves the hard thinking ahead of the code, and it gives an agent
something better to follow than a chat history.

It also moves the risk there. An agent implements a spec faithfully, including
every assumption nobody checked and every failure nobody pictured. A spec
written from the happy path becomes a happy-path system, built faster and
trusted more than before.

ReStack does the spec half, and does it properly. Before anything is built from
it, the design is:

- **Grounded.** Every claim about the existing system carries a source. The
  ones that do not are registered as assumptions, with what would settle them.
- **Stressed.** It is walked path by path against stressors chosen to reach
  past what its authors imagined, and changed until the impact is low enough.
- **Decided.** Every call that shapes it is a recorded decision, with its
  reversibility and the stressors it clears.
- **Kept consistent.** The documents are traced for drift, so the spec an
  agent reads in week six still says what was decided in week two.

What comes out is plain markdown in your repository:

| The spec | Where | Written by |
|---|---|---|
| Paths, actors and intentions of the system as it really is | `docs/discovery/` | `/restack-discover` |
| Stressors, the impact matrix, residuals | `docs/stressor-analysis/` | `/restack-stressor` |
| Decisions, with reversibility and the residual each implements | `docs/adr/` | `/restack-adr` |
| HLD and component designs | `docs/architecture/` | `/restack-solution-doc` |
| Deployment and operations | `docs/deployment/`, `docs/operations/` | `/restack-solution-doc` |
| What the design rests on, and what was decided at each gate | `docs/journey/` | `/restack-journey` |

Then it hands over. Whatever turns a spec into tasks and code (Spec Kit, Kiro,
gstack, or a team) reads those files. ReStack has no integration with any of
them, needs none, and is not affiliated with them.

The spec does not go stale at handover, either. Each ADR records what it
predicts, `/restack-evolve` writes the fitness functions that keep a residual
true, automated where possible, and `/restack-arch-learning` compares what the
spec predicted against what actually happened.

---

## The problem this addresses

Risk registers enumerate the threats you already imagined. Compliance
checklists codify harms that happened to somebody else. Both produce confidence
proportional to how much you wrote down, rather than to how exposed you
actually are.

The failures that hurt are the ones nobody listed.

ReStack takes the opposite approach, from
[Barry O'Reilly's Residuality Theory](RESIDUALITY.md): stress a design against
scenarios so varied that some of them are absurd, find which components keep
getting hit, and change the architecture so whole *classes* of surprise stop
mattering. You are not defending against a list. You are making the system
structurally harder to hurt.

---

## What that looks like

You walk a path through the system, actor by actor, and watch what an intention
does as it propagates:

```
/restack-stressor walk checkout

  Browser → API Gateway → Auth → Order Service → Inventory DB
          → Payment Gateway → Notification Queue → Email Service

  Under "payment provider goes offline":
    Order Service blocks at the Payment Gateway hop — no timeout configured
    Intention dies at hop 5; the customer sees a spinner, then a 502
```

Then you generate stressors — deliberately including ones that sound
unserious — and score which actors each one reaches:

```
                           | API GW | Auth | Order | Inventory | Payment | Notify |
---------------------------|--------|------|-------|-----------|---------|--------|
Payment provider down      |   0    |  0   |   1   |     0     |    1    |   1    | = 3
Region-wide AZ failure     |   1    |  1   |   1   |     1     |    1    |   1    | = 6
Auth token clock skew      |   1    |  1   |   1   |     0     |    0    |   0    | = 3
Black Friday 40x spike     |   1    |  0   |   1   |     1     |    1    |   1    | = 5
Regulator audit mid-outage |   0    |  0   |   1   |     0     |    1    |   0    | = 2
Fire-breathing lizards     |   0    |  0   |   0   |     1     |    0    |   0    | = 1
---------------------------|--------|------|-------|-----------|---------|--------|
Vulnerability              |   3    |  2   |   5   |     3     |    4    |   3    | Total: 20
```

Order Service is carrying the most exposure. Four of the stressors hitting it
share one mechanism — nothing on that path degrades when a downstream
dependency slows. So you add **one** residual, a payment-intent queue with an
async settlement path, and re-walk:

```
Actor          | Iter 1 | Iter 2 | Delta | Residual applied
---------------|--------|--------|-------|------------------------------
Order Service  |   5    |   2    |  -3   | async payment queue + timeout
Payment GW     |   4    |   2    |  -2   | async payment queue
Total          |  20    |  13    |  -7   | 1 residual, 2 actors changed
```

One change, seven points, against stressors that had nothing to do with each
other. That compounding is the whole argument — and it is why the lizards stay
in. An absurd stressor is a mechanism in a costume, and teams will reason
seriously about "sudden total loss of a facility with no warning" when it
arrives as a lizard, then wave the identical scenario away as unrealistic when
it arrives as a datacentre fire.

---

## Install

**Easiest — have Claude Code install it.** Paste this into a session:

> install ReStack from https://github.com/pmelander/restack

It follows [INSTALL.md](INSTALL.md): tells you what it is about to do, shows
you a dry run first, and asks before writing anything into `~/.claude/skills/`.
It will not touch skills that are not ReStack's, and it will not install the
optional extras without asking.

**Or do it yourself:**

```bash
git clone --depth 1 https://github.com/pmelander/restack.git restack-install
cd restack-install && ./setup    # Windows: .\setup.ps1
```

The install is a copy in your user profile, so the clone can be deleted
afterwards. Either way: type `/restack` in Claude Code to see the seventeen
skills, and `/restack-upgrade` when you want to update. It needs no clone. You do not have to remember: once
a day, at the start of a journey or a discovery session, ReStack prints one
line if a newer version is out. It never upgrades itself, and
`/restack-upgrade off` turns the check off
([INSTALL.md](INSTALL.md#update-check-and-opt-out)).

### Optional extras

None is required — sixteen of the seventeen skills work without any of them,
and `setup` tells you which are present.

```bash
pip install -r requirements.txt   # openpyxl — /restack-excel reads .xlsx
npm i -g @openai/codex            # Codex CLI — a genuine outside voice
codex login
./setup --mods                    # the journey band and pane (Windows: .\setup.ps1 -Mods)
```

**The journey band and pane** are the journey view, below
([See where the journey stands](#see-where-the-journey-stands)). Install it
unless you work only in the VS Code chat panel or `claude -p`, where it does
not draw.

**Codex is what makes the second opinion worth having.** Without it the outside
opinion still runs, using a fresh subagent — which removes conversation bias but
shares training, and therefore shares blind spots. In this toolkit's own terms
it is a weaker residual: it defends against fewer stressor classes. Its
disagreement still counts; its agreement is close to worthless.

Every skill is prefixed so ReStack coexists with other suites — an unprefixed
`design-review` or `patterns` silently overwrites whatever was installed there
first. [Installation](docs/INSTALLATION.md) covers developing ReStack,
upgrading from an unprefixed install, and troubleshooting.

---

## Start here

```
/restack-journey start
```

Describe the system, what you are trying to achieve, and what already exists.
It classifies the terrain and maps the route from there — because the route
genuinely differs:

| Terrain | You are | First move |
|---|---|---|
| **Greenfield** | designing paths that do not exist yet | design, then stress before building |
| **Brownfield** | changing a system you partly understand | discover before you touch anything |
| **Minefield** | changing a fragile system with real blast radius | discover extensively; gaps block, they do not become assumptions |

At the centre of every route is a loop, not a line:

```
walk paths → generate stressors → build matrix → find residuals
     ↑                                                  ↓
  re-walk ←← implement residuals ←← impact low enough? ←←
```

You iterate until vulnerability is low enough — not zero, but low enough given
the aspiration and what further reduction would cost. That judgement stays
yours; the toolkit's job is to make you make it deliberately, with the matrix
in front of you, rather than by drifting onward.

→ **[Getting Started](GETTING_STARTED.md)** · **[All commands](QUICKREF.md)** · **[The theory](RESIDUALITY.md)**

---

## See where the journey stands

An engagement runs for weeks, and its state is on disk in `docs/journey/`:
complete, and spread over three files. "What were we doing, and what's open?"
is the first question of almost every session, and asking it costs a turn.

The journey view answers it before you type. It is a read-only mod
(`./setup --mods`) that keeps one line above the prompt and refreshes it after
every turn:

```text
restack Brownfield · Stressor Analysis · Medium · next /restack-stressor analyze · 2 asks · 3 open · 1 decision
```

Terrain, phase and confidence; the next command the journey recorded; then
the open asks to other teams, open assumptions and open decisions. When the
recorded move has already run, the line says the position is stale instead
of offering it.

`/restack-view` opens a pane that draws what the text hides:

```text
  RS   ■■·■·■■·■■■■■·■■···■·■·■■■■·■··■·■■■·■■·   25
  LC   ·■··■····■·■··■·■····■········■····■··■·   10
  CA   ■■■·■···■··········■■·····■········■····    9
  NS   ··■·■■···■■·■·■··■···■····■■····■··■·■··   14
  PG   ···················■■···················    2
  DC   ········································    0
```

- **Matrix**: the impact matrix on its side, one lane per actor, one
  character per stressor. A busy lane is where vulnerability concentrates;
  marks lined up across lanes are stressors that share a mechanism; an empty
  lane is a path nobody walked.
- **Asks**: a bar per team you are waiting on, coloured by how long. An unsent
  ask on the critical path stops being invisible.
- **Assumptions**: type an assumption's number and see every ADR, residual,
  decision and stressor that rests on it.
- **Position**: the journey's rhythm, a day per cell, with the parked weeks
  left blank; and a button that puts the next command in the prompt for you
  to send.

It never writes, decides or submits, and it gives counts and colours, never a
verdict. No skill depends on it: every view has a command that answers the
same where it is not loaded.

→ **[The journey view](docs/VIEW.md)**: every tab, every key, and what it
deliberately does not do

---

## What makes these skills behave differently

**They stop and make you decide.** Every point where judgement is genuinely
yours becomes a structured brief — not a recommendation buried in prose. It
carries the aspiration the decision serves, plain-English stakes, a
recommendation, and two ratings that matter more than a confidence score:

```
D3 — Iterate the stressor loop, or proceed to design?
Aspiration: originate a mortgage in under a day with no rekeying
Confidence: Medium — impact numbers assume the queue residual is implemented,
            and it is currently proposed only
Reversibility: Reversible — proceeding does not close off another iteration
```

`Confidence: Low` on a **one-way door** routes you back to discovery instead of
forward to a choice.

**They refuse to proceed on beliefs.** A claim about how an existing system
behaves needs a source. Code, logs, a live probe, or a person who operates it —
documentation rates *low* and inference from a component's name is not evidence
at all. Anything unverified gets registered as an assumption with what would
settle it.

**They gate.** Three points where the workflow halts rather than drifting past:
*have we discovered enough to stress this?* (the threshold rises in dangerous
terrain), *is impact low enough to stop iterating?*, and *which approach, and is
it reversible?*

**They run the next command.** A run that leads somewhere names it with
`Next:` and one line on why, then runs it. The workflow pauses only for
questions, and every question is a choice
([ADR-020](docs/adr/ADR-020-follow-up-commands-run-without-pause.md)).

**They remember.** Journey state lives on disk in `docs/journey/`, so an
engagement survives weeks, breaks, and handoffs — with an audit trail of what
was decided and why.

**They ask someone else.** A single model generates from its own distribution,
which is a problem when the whole method depends on reaching outside one. At
stressor generation and residual identification you can pull in a second model —
Codex if it is installed, a fresh subagent otherwise — and the ask is what makes
it work: not "what do you think?" but *"give me ten stressors that are NOT on
this list, and that its authors would most likely have missed."*

Before anything is sent it asks what may leave. Anonymised is the default, and
it costs nothing: the method works on mechanism, so "Payment Gateway" carries
every bit of the analytical weight a real vendor name does.

**They take things out, too.** Each iteration adds residuals, and each
residual brings stressors of its own. The iterate gate watches for a design
that is defending its own defences, and offers to remove a residual on paper
and score what comes back
([ADR-028](docs/adr/ADR-028-residuals-challenged-by-removal.md)). A residual
that survives keeps a tested reason in its ADR.

**They say what a residual stands on.** A residual clears its stressors
because of one fact about its mechanism, and the toolkit asks for that fact
and how far it got: asserted, cited, walked, run, or observed in the running
system. Below run it is a register row, and an accepted decision resting on an
open row shows up in `/restack-trace`
([ADR-035](docs/adr/ADR-035-residuals-name-the-fact-they-stand-on.md)). When
two residuals on one actor both miss the cells they claimed, the iterate gate
asks for the belief they shared to be tested before a third is proposed
([ADR-036](docs/adr/ADR-036-a-shared-premise-is-tested-before-a-third-residual.md)).

**They close what they open.** Every unverified belief goes into a register,
and a register that only grows stops saying what the design rests on. Each
decision says which rows it settles, the steps that settle rows look for them,
and `where` and the iterate gate show what is still open, how old it is and
what rests on it
([ADR-031](docs/adr/ADR-031-assumptions-drained-where-the-work-settles-them.md)).

**They compound.** Residuals that recur across engagements become patterns.
Decisions carry predictions, which makes them falsifiable, which is what lets
the next analysis be better than the last.

---

## The skills

Fourteen for the work, organised by where you are rather than by what they
are called — plus three utilities.

**Orchestration**

| | |
|---|---|
| [`/restack-journey`](skills/restack-journey/SKILL.md) | classify terrain, map the route, run the iterate gate, keep state, write the asks to other teams, settle what the design rests on |

**Understand what is there** — brownfield and minefield

| | |
|---|---|
| [`/restack-discover`](skills/restack-discover/SKILL.md) | map paths and actors, trace intentions, rate confidence honestly, own the confidence gate |

**Find what will break**

| | |
|---|---|
| [`/restack-stressor`](skills/restack-stressor/SKILL.md) | walk paths, generate stressors, build the matrix, identify residuals by mechanism, and challenge adopted ones by removal |
| [`/restack-events`](skills/restack-events/SKILL.md) | batches of event statements as stressors, distribution fixed by a seeded sampler rather than by the model |

**Decide and record**

| | |
|---|---|
| [`/restack-adr`](skills/restack-adr/SKILL.md) | decisions with reversibility and the residual they implement |
| [`/restack-tech-stack`](skills/restack-tech-stack/SKILL.md) | technology against seven dimensions, including which residuals it must express |
| [`/restack-solution-doc`](skills/restack-solution-doc/SKILL.md) | HLD, LLD, deployment, runbook — in actors, intentions and paths |
| [`/restack-design-review`](skills/restack-design-review/SKILL.md) | review that also asks why the matrix did not catch each finding, and whether the documents still agree |

**Build it**

| | |
|---|---|
| [`/restack-cloud`](skills/restack-cloud/SKILL.md) | cloud design, IaC, Well-Architected, migration, DR — primitives treated as residuals |
| [`/restack-capacity`](skills/restack-capacity/SKILL.md) | sizing with the arithmetic shown, bottlenecks as stressors, load tests that validate residuals |

**Get better at it** — the compounding layer

| | |
|---|---|
| [`/restack-arch-learning`](skills/restack-arch-learning/SKILL.md) | compare what you predicted against what happened; correct the method |
| [`/restack-patterns`](skills/restack-patterns/SKILL.md) | recurring residuals become patterns; recurring failures become anti-patterns |
| [`/restack-evolve`](skills/restack-evolve/SKILL.md) | brittleness, incremental change, fitness functions that stop residuals eroding |
| [`/restack-capability-assessor`](skills/restack-capability-assessor/SKILL.md) | team capability rated on practice under deadline, not on knowledge |

**Utility and maintenance**

| | |
|---|---|
| [`/restack-excel`](skills/restack-excel/SKILL.md) | spreadsheets into the markdown workflow |
| [`/restack-trace`](skills/restack-trace/SKILL.md) | where the documents drift — undefined IDs, register rows a later line contradicts, Knock-on changes not made, footnote amendments, superseded ADRs still cited, matrix totals. A worklist to confirm, never a verdict |
| [`/restack-upgrade`](skills/restack-upgrade/SKILL.md) | pull, reinstall, show what changed — also repairs a broken install, snoozes or turns off the daily update notice, and retires old ReStack copies a project or profile still carries |

### Where this sits

ReStack stops where implementation starts. It produces a design, the decisions
behind it, and the residuals that make it survivable — then hands over. It does
not review diffs, run tests, or ship anything. In spec-driven terms it writes
and stresses the spec; something else builds from it
([Spec-driven development](#spec-driven-development-needs-a-spec-worth-driving-from)).

That makes it the layer upstream of a delivery toolkit like
[gstack](https://github.com/garrytan/gstack), which picks up at the point
ReStack puts down: planning the work, reviewing the code, shipping it. The two
compose, and they were built to different purposes by different people.

**ReStack is not affiliated with or endorsed by Garry Tan or gstack.** It
borrowed some skill-authoring mechanics, with thanks — see
[Acknowledgements](#acknowledgements).

### Two things deliberately absent

There is no risk assessor and no compliance checker, and that is a position
rather than a gap.

Risk registers train architects to think in enumerated threats, which is the
habit this toolkit exists to break — stressor analysis covers risk and reaches
further ([ADR-006](docs/adr/ADR-006-exclude-risk-assessor-skill.md)).
Compliance enters as **stressor packs**
(`/restack-stressor compliance gdpr`), so a regulation's requirements arrive as
scenarios to walk, and the residuals that emerge address the underlying harm
structurally rather than satisfying a control on paper
([ADR-007](docs/adr/ADR-007-compliance-via-stressor-packs.md)).

---

## Status

ReStack is at **v2.22.1**. All seventeen skills are generated from templates with
a shared behavioural preamble. CI checks on every push that no generated file has
drifted from its source and that the skills tree is valid.

**Partly proven.** The consistency review and the outside opinion have been run
against a real engagement — a fourteen-day architecture built with an earlier
version, 42 ADRs deep. They found things: a decision recorded everywhere except
in the ADR that owns it, a design whose residuals appear in no design document,
and four stressor classes uncovered by any of those 42 decisions, the sharpest
being a data contract that validates on shape while its meaning moves underneath.

The full journey — terrain classification through iterate gate — has not been
run end to end in this form. If you use it in anger, the most useful thing you
could report is which gate you wanted to skip, and why.

See the [Roadmap](ROADMAP.md) for what is next, and the
[ADRs](docs/adr/) for the decisions behind the design — including the ones
about what deliberately does *not* exist.

---

## Contributing

`SKILL.md` files are **generated**. Edit `skills/<name>/SKILL.md.tmpl` and run
`python scripts/gen_skills.py`; CI rejects drift.

Most wanted:

- **Compliance packs** — HIPAA, PCI DSS, ISO 27001, SOC 2. GDPR exists as a
  worked example. Each stressor must be a concrete scenario you could walk, not
  a restated control.
- **Real-world reports** — where a gate helped, and where it got in the way.
- **Skills that fit the theory.** A skill that trains architects to work from
  checklists or registers will be turned down, however useful it looks.

See [Contributing](CONTRIBUTING.md).

---

## Documentation

| | |
|---|---|
| [RESIDUALITY.md](RESIDUALITY.md) | the theory, and the vocabulary every skill uses |
| [GETTING_STARTED.md](GETTING_STARTED.md) | first engagement, start to finish |
| [QUICKREF.md](QUICKREF.md) | every command, and the gates |
| [docs/VIEW.md](docs/VIEW.md) | the journey view: the band above the prompt and the `/restack-view` pane |
| [docs/USAGE.md](docs/USAGE.md) | worked examples per skill |
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | install, upgrade, troubleshoot |
| [INSTALL.md](INSTALL.md) | install methods, and instructions an agent can follow |
| [CHANGELOG.md](CHANGELOG.md) | what changed, by version |
| [CLAUDE.md](CLAUDE.md) | architecture of the toolkit itself |
| [docs/adr/](docs/adr/) | decisions made while building it |

---

## Acknowledgements

The skill-authoring mechanics — generated skills, the tiered preamble,
on-demand sections, and structured decision briefs — were adapted from
[gstack](https://github.com/garrytan/gstack) by Garry Tan. The residuality
method, and everything the skills actually do, is our own.
[ADR-008](docs/adr/ADR-008-generated-skills-with-tiered-preamble.md) records
what was taken, what was changed, and what was deliberately left behind.

**This project is not affiliated with, endorsed by, or connected to Garry Tan
or gstack in any way.** The borrowing is one-directional and unsolicited: we
read a public repository, took some good ideas about how to structure a skill,
and credited them. Any faults here are ours, and gstack should not be judged
by them.

Residuality Theory is the work of **Barry O'Reilly**. See
[RESIDUALITY.md](RESIDUALITY.md).

---

MIT licensed. Built for Solution Architects using Claude Code.
