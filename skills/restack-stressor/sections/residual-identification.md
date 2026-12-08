### Residual identification

A residual is a **specific, localised change to the system** — a new actor, a
new intention, or a new path — introduced in response to a stressor and
persisting after it. It is not a mitigation, not a control, not an action item,
and not a process. "Monitor the payment gateway" is not a residual. "Introduce
a payment-intent queue actor between Order Service and Payment Gateway, with the
order path forking to an async settlement path" is.

The test: **can you draw it on the path map?** If it does not change the actors,
the intentions, or the paths, it is not a residual.

#### Work from the matrix, in this order

1. **Take the highest-vulnerability actor.** Not the scariest stressor — the
   most-hit actor. Residuals attach to actors.
2. **Read the cluster.** List the stressors hitting that actor and ask what they
   have in common at the mechanism level. Not "they all cause failure" — what
   specifically arrives at this actor, and why can it not absorb it?
3. **Propose the residual against the mechanism**, not against the stressors.
   A residual designed for one named stressor protects against one named
   stressor. A residual designed for the mechanism protects against the class,
   including the members you never thought of. This is the entire game.
4. **Name what it stands on.** A residual clears its cluster because of one
   fact about its mechanism: "the broker keeps a message until it is
   acknowledged, across a zone loss", "a settled charge can be refunded for
   180 days". Most of the cells it claims clear because of that one fact, so
   it deserves more checking than everything else about the residual. Write it
   down, and say how far it got (below).
5. **Re-score the residual's row against the full stressor set** — including
   stressors that were not hitting this actor. This is where the compound effect
   shows up, and where you discover a residual is worth more than it looked.
6. **Check what the residual creates.** Every residual adds actors, intentions
   or paths, and those are walkable and therefore stressable. A queue you added
   for resilience is now an actor that can fill, stall, lose messages, or
   reorder them. Name the new paths explicitly — they go into the next walk.

#### What a residual stands on

| Level | Means |
|---|---|
| `asserted` | someone said so, and nothing checked it |
| `cited` | a document, a vendor page, or a line of code or config says so |
| `walked` | the failure was walked step by step on the path map, and it does not reach the actor |
| `run` | a probe, a spike or a test against the real component showed it |
| `observed` | the running system has shown it: a log, an incident, a game day |

Take the fact as far down the list as is cheap, and say where it stopped.
`walked` sits below `run` because the path map is a model: walking shows the
reasoning holds on the map, not that the component behaves the way the map
says.

**Below `run`, the fact is an assumption** (ADR-035). Register it with
`assume add`: the residual in `Depends on it`, and the check that would
settle it in `Validates it`, usually `Test:` or `Observe:`. It is load-bearing
by construction, so the register counts it. A residual standing on an
asserted fact is a forecast twice over: of the design, and of the fact.

#### Residual shapes

Common shapes, with the mechanism each addresses. Use as a prompt, not a menu —
the right residual is usually a specific instance of one of these, shaped by
the actual path.

| Shape | Mechanism it addresses | Typically clears |
|---|---|---|
| Queue / buffer actor | temporal coupling to a downstream actor | load spikes, downstream outages, slow dependencies, maintenance windows |
| Circuit breaker | unbounded failure propagation upstream | cascading failure, retry storms, thundering herd |
| Cache / read replica | dependence on a single read source | source outage, load, latency, cost spikes |
| Idempotency key + dedup | duplicate intention delivery | retries, network partitions, at-least-once delivery, human replay |
| Bulkhead / partition | one tenant or path consuming shared capacity | noisy neighbour, single-tenant surge, blast-radius containment |
| Outbox / event log | dual-write inconsistency between two actors | partial failure, audit gaps, replay after incident |
| Compensating path | an intention that cannot be rolled back in place | partial completion, downstream rejection, regulatory reversal |
| Explicit contract + version | undeclared coupling between actors | partner change, upgrade skew, unowned integration |
| Degraded-mode path | all-or-nothing behaviour under partial loss | dependency down, capacity loss, regional failure |
| Human-in-the-loop actor | automation with no safe failure behaviour | ambiguous cases, regulatory judgement, exceptional volume |
| Phased-rollout path | change landing everywhere at once | organisational veto, rollback need, unproven residual |

The last two matter more than they look. Organisational stressors need
residuals too, and a phased rollout that gives a nervous system owner a
visible off-ramp is a genuine architectural residual — it changes the paths.

#### Ranking by leverage

Leverage is impact removed per unit of complexity added. Present residuals
ranked, and show the working:

```
R1  Payment-intent queue between Order Service and Payment Gateway
    Clears:      5 cells across 4 stressors (provider down, spike, AZ loss, audit)
    Also helps:  2 cells not in the original cluster
    Stands on:   the queue keeps an intent until settlement acknowledges it · cited · A-14
    Adds:        1 actor, 1 new path (async settlement), 2 new stressor surfaces
    Reversible:  yes - can run shadowed before cutover
    Leverage:    HIGH - one actor, seven cells, no data model change

R2  Idempotency keys on the order intention
    Clears:      3 cells across 2 stressors
    Stands on:   partners send the same key on a retry · asserted · A-15
    Adds:        0 actors, 1 new state store, changes the order contract
    Reversible:  no - contract change, partners depend on it once shipped
    Leverage:    MEDIUM - real gain, but a one-way door on the contract
```

Behind each summary, give the residual its own `## R<n>` section that lists
the cells themselves: `**Clears N cells:**`, then one `- S-<n>: <actor>,
<actor>` line per stressor, and the cells outside the cluster on a line that
starts `**Outside the cluster:**`. A count nobody can check is a forecast
nobody can trust; `matrix.py claims` checks this list against the matrix.
Then one line, `**Stands on:** <fact> · <level> · <evidence, or A-<n>>`,
which the residual's ADR copies into its header.

Rank by leverage, then re-rank by reversibility when terrain is minefield: there,
a reversible residual with 70% of the benefit beats a one-way door with 100%.

#### Three failure modes to watch for

**Residual inflation.** Proposing a residual for every high cell produces an
architecture that is a pile of defensive machinery nobody understands. If the
residual list is longer than about five per iteration, you are addressing
stressors individually instead of finding the mechanism they share. Go back to
step 2.

**Residuals as forecasts.** A proposed residual reduces nothing. Until it is
implemented and the path re-walked, the matrix improvement is a prediction.
Always mark residuals `proposed` or `implemented`, and always say which set the
reported total counts — `/restack-journey iterate` depends on that distinction to make
an honest call.

**A third residual on the same premise.** When two residuals against one
actor have both left the cells they claimed at 1 after the re-score, the
fixes are not what failed: the belief they share about the actor is. A retry,
then a circuit breaker, on a payment service both assume the provider's
failures are brief. If the stressors still hitting it are lasting outages, a
third timing mechanism misses the same way. `matrix.py premise` finds these
actors (ADR-036). For each one:

1. **Write the premise down**: the one sentence about the actor that every
   missed residual assumed.
2. **Name the observation that would come out differently if it were false.**
   Look at how the missed cells are distributed, not only how many there
   are: the output gives their lens, and a single lens is a strong hint.
3. **Register it** with `assume add`, that observation in `Validates it`, and
   propose the observation (a walk, a discovery probe, an ask) before another
   residual against that actor.
4. **If the evidence contradicts it**, go back to step 2 of the method with
   what the missed cells share that the premise did not predict. Change what
   puts the actor on the losing side, rather than adding a mechanism that
   cleans up after it.

Testing the premise first is a recommendation in the approach gate's brief,
not a step taken on the architect's behalf.
