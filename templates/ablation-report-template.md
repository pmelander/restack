# Ablation: [what is challenged] ([date])

**Baseline:** [matrix file], scored at D[n]. [Decisions since that changed the actor set: D[n], D[m] — or "none: the matrix is current".]
**How it came up:** [a rollup group, a topology read, generation depth, an iterate-gate trigger, or the architect's question — and what they saw]
**Keep rule** (written [date], before scoring; confirmed by the architect): keep if the net is +[n] or more, or anything re-opens on [aspiration column]; cut if the net is +[m] or less and nothing lands on [aspiration column]; between, no lean. [If it changed after scoring: the original, the new rule, and why.]
**What this is:** a paper challenge. Every figure is a forecast; new rows from a substitute are named, not walked. **No ADR or matrix was changed.**

---

## 1. The question

[One paragraph: remove what, and judged against which aspiration. Quote the aspiration's first axis.]

## 2. What it carries

| Column | Actor | Intention it carries | Cells | Residual / ADR |
|---|---|---|---|---|
| [COL] | [actor] | [what enters and leaves it on the path maps] | [n] | [R-n, ADR-n] |
| | | | **[total]** | |

**Jobs nobody designed it for:** [time source, audit history, an off-ramp when another store is down — each with the ADR that relies on it, or "none found: searched the ADRs for the actor's name"]

## 3. The subtree

```
G0  [the target residual]
 │
G1  [what it created, and the residuals built on it]
 │
G2  [...]
```

**Circular credit:** [rows a residual in the subtree is credited with clearing, whose stressor exists only because of the subtree — or "none"]

## 4. Scenario [A]: [name]

**Removed:** [columns], [residuals]. **Kept:** [what stays that a reader might assume goes].
**Substitute:** [actor | none]. Checked against: [each decision or ADR alternative that rejected it, and what has changed since — or "no earlier decision rejects it"].

### 4.1 Rows

| Class | Rows | Cells leaving | Back on the substitute |
|---|---|---|---|
| vanish | [S-n, S-m] | [n] (whole rows) | — |
| inherit | [S-n] | [n] | [n] |
| morph | [S-n] — re-score | [n] | [n] |

Classes file: `[ablation-<date>-<slug>-<scenario>.classes.md]`, confirmed by the architect on [date].

### 4.2 What re-opens

**Re-open set** ([n]): [S-n × COL, ...] — cells the removed residuals cleared that no remaining residual claims.

**Claimed, and not re-opened:**
- [S-n × COL]: [also claimed by R-m | the row vanishes (circular credit) | the actor is not in this matrix | already 1]

### 4.3 What the substitute brings (named, not walked)

| # | Stressor | Lens | Lands on | Cells (range) |
|---|---|---|---|---|
| N1 | [scenario] | [lens] | [columns] | [low–high] |

### 4.4 Net

**[low] to [high] cells** ([matrix.py ablate net] plus the new rows' range).
- **By lens:** [lens ±n, ...]
- **On [aspiration column]:** [±n]. [One line on whether the exposure moves onto the aspiration's first axis.]
- **Against the keep rule:** [keep | cut | between | inconclusive: the range [low] to [high] crosses +[n] or +[m]]

### 4.5 What the matrix can't hold

- **Risks:** [accepted risks that close or open]
- **Identities, pipelines, agents:** [that go or arrive]
- **Policies:** [weakened by a later decision, restored by the cut]
- **Documents:** [n] would change (from `trace refs`). [Implemented: yes/no. Nothing built means the cut costs documents only.]

## 5. Scenario [B]: [name]

[Same shape as §4.]

## 6. What the ablation found about the analysis

[Findings that hold whatever the architect decides: credit overlap in the ADRs' claims, circular credit, a hub the matrix's columns split, a stale baseline.]

## 7. Open for the architect

1. [Scenario A: keep, cut or substitute? Against the keep rule: [result]. The gate: D[n].]
2. [...]

**Not done:** [new rows not walked; no matrix produced; what else was left out]
