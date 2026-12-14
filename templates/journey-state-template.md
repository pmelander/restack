# Journey State

**Last Updated:** [YYYY-MM-DD HH:MM]
**Terrain Type:** [Greenfield | Brownfield | Minefield | Ongoing Evolution]
**Current Phase:** [Discovery | Stressor Analysis | Design Decisions | Documentation & Review | Ongoing]
**Implementation status:** [Design-only — nothing implemented | Partly implemented: <what> | Implemented]
**Design boundary:** [the team boundary this design stops at; what lies beyond it becomes a handoff ask, not an investigation]

---

## Aspiration

[Clear statement of what this system should achieve — the "why" that guides all decisions]

---

## Implementation

[Only once something is built. One line per piece of the build, current state
only: what changed and when is in the Journey History. The header's
`Implementation status` stays one line that sums this up.]

- **[Slice or component]:** [current state: merged, in test, dormant in production behind a guard] ([PRs, story])

---

## Current Position

**Where we are:** [Current skill/phase being executed]

**What we've completed:**
- ✅ [Skill/activity] — [key outcome/insight]
- ✅ [Skill/activity] — [key outcome/insight]
- ✅ [Skill/activity] — [key outcome/insight]

**What's next:** [Next recommended skill with rationale — why this skill now?]

**Confidence level:** [High | Medium | Low] — [brief explanation]

---

## Iteration Log

**Stressor Analysis Iterations:**

### Iteration 1 — [YYYY-MM-DD] — scored at D[n]
- **Scoring baseline:** [highest D<n> in the decisions log when scored; add "scored pre-D<m>" when a later decision changes the actor set]
- **Paths walked:** [list of paths]
- **Actors evaluated:** [count/key actors]
- **Total impact score:** [number] ([High/Medium/Low] vulnerability)
- **Critical vulnerabilities:** [which actors had highest impact]
- **Residuals identified:** [count] — [list key residuals]
- **Decision:** Iterate / Proceed / Accept — [rationale]

### Iteration 2 — [YYYY-MM-DD]
- **Changes since last iteration:** [what residuals were implemented]
- **Paths re-walked:** [list]
- **Total impact score:** [number] (was [previous], change: [+/-X])
- **Impact reduction:** [X%] in [specific areas]
- **New vulnerabilities discovered:** [any new findings]
- **Residuals identified:** [count] — [list]
- **Decision:** Iterate / Proceed / Accept — [rationale]

### Iteration N — [YYYY-MM-DD]
- ...

**Last iterate decision:** [Iterate / Proceed / Accept] — [Full rationale for why we're moving forward or continuing]

---

## Artifacts Produced

**Discovery outputs:**
- [ ] Path maps — [link to docs/discovery/paths.md or inline]
- [ ] Actor investigations — [list of actors investigated, links to docs]
- [ ] Intention traces — [links]
- [ ] Organisation map — [link to docs/discovery/organisation.md]

**Stressor analysis:**
- [ ] Stressor lists — [link to docs/stressor/stressors.md]
- [ ] Impact matrices — [links to each iteration's matrix]
- [ ] Residuals list — [link to docs/stressor/residuals.md]

**Decision records:**
- [ ] ADR-XXX: [Title] — [link to docs/adr/ADR-XXX.md]
- [ ] ADR-YYY: [Title] — [link]
- ...

**Solution documentation:**
- [ ] HLD — [link to docs/solution-doc/hld.md]
- [ ] Deployment guide — [link to docs/solution-doc/deployment.md]
- [ ] Operational runbook — [link]

**Reviews:**
- [ ] Design review — [date] — [link to docs/reviews/design-review-YYYY-MM-DD.md]
- [ ] Architecture health check — [date] — [link]

---

## Known Gaps & Assumptions

**Gaps (things we don't know yet):**
- ⚠️ [Gap description] — **Impact:** [High/Medium/Low] — **Mitigation:** [what we're doing about it]
- ⚠️ [Gap description] — **Impact:** [High/Medium/Low] — **Mitigation:** [plan]

**Assumptions being carried forward:** live in `docs/journey/assumptions-register.md`, one canonical table. List only the IDs that block the next gate here:
- 🔍 A-[n] — [why it blocks]

**Unwalked human actors:** [on-call, approver, break-glass holder: each one walked, or accepted unwalked at D<n>]

**Derived details awaiting confirmation:** [ADR-NNN: detail — from the ADRs' Derived details tables]

**What's been skipped and why:**
- ❌ [Skipped activity] — **Rationale:** [why we skipped] — **Risk:** [acceptable/must address later]

---

## Team Context

**Constraints:**
- ⏱️ **Time:** [delivery date, milestone constraints]
- 💰 **Budget:** [financial constraints, approval gates]
- 👥 **People:** [team size, capability gaps, availability]
- 🏛️ **Organisational:** [approval requirements, political landscape, vendor restrictions]
- 🔧 **Technical:** [technology constraints, legacy systems, integration requirements]

**Stakeholders:**
- [Name/Role] — **Interest:** [what they care about] — **Influence:** [High/Medium/Low] — **Stance:** [Supportive/Neutral/Resistant]

**Team capability maturity:** [Level 1-5] — [Brief assessment of team's architectural capability]

**Political landscape:** [Any resistance patterns, approval bottlenecks, competing interests that affect the journey]

---

## Health Assessment

**Last review date:** [YYYY-MM-DD]

**Journey health:** [Strong | Adequate | At Risk | Failing]

**Strengths:**
- ✅ [What's going well]
- ✅ [What's going well]

**Risks:**
- ⚠️ [Risk description] — **Severity:** [High/Medium/Low] — **Corrective action:** [what to do]
- ⚠️ [Risk description] — **Severity:** [High/Medium/Low] — **Corrective action:** [what to do]

**Corrective actions required:** [Priority order]
1. [Action] — **By when:** [date] — **Owner:** [who]
2. [Action] — **By when:** [date] — **Owner:** [who]

---

## Notes & Reflections

**Key insights gained:**
- 💡 [Insight that changed our thinking]
- 💡 [Learning that will inform future decisions]

**Patterns observed:**
- 📊 [Pattern in the system or organisation]

**Questions still open:**
- ❓ [Unresolved question]
- ❓ [Unresolved question]

---

## Next Session Prep

**When resuming this journey:**
1. Read this file first
2. Review [specific artifact] to understand [context]
3. Consider whether [open question] needs addressing before proceeding
4. Next command: [recommended command with rationale]

---

## Journey History

Append-only, and always the last section in the file. One line per command or
decision, newest at the end. Never rewrite an earlier line and never turn this
into a table. A new entry is one line appended to the end of the file
(`journey.py history add` writes it):

`- YYYY-MM-DD · <command> · <outcome in one line> · <D<n> if a gate was passed>`

- YYYY-MM-DD · `/restack-journey start` · terrain [type], route [phases], first move [skill] · D1
