#!/usr/bin/env python3
"""The impact matrix's arithmetic: margins, reading aids, iteration comparison, residual claims.

The architect scores the matrix; this script never does. It does the parts a
person or a model gets wrong by hand over a 150-row matrix: the row and column
totals, the comparison between iterations against the right stressor set, and
whether every cell a residual claims to clear was a 1 to begin with (ADR-025).
For a challenge by removal it does the arithmetic and leaves the judgement in
the files the architect writes: which actors share a substrate, and what
happens to each row when an actor goes (ADR-028). Across iterations it lists
the actors where two residuals missed the cells they claimed, so the premise
they shared is tested before a third is proposed (ADR-036).

    python matrix.py totals MATRIX [--write]
        margins checked (or filled with --write), unknown cells, reading aids
    python matrix.py compare BEFORE AFTER
        per-actor before/after, cells cleared and added, both totals
    python matrix.py claims RESIDUALS BEFORE [--after AFTER]
        each residual's claimed cells checked against the matrix
    python matrix.py rollup MATRIX --groups GROUPS
        columns summed by the substrate they share, ranked against single actors
    python matrix.py ablate MATRIX --remove COLS [--residuals R,R --claims FILE...]
                                   [--classify FILE] [--substitute ACTOR|none] [--aspiration COL]
        a removal scored: what vanishes, what moves, what re-opens, the net (ADR-028)
    python matrix.py premise MATRIX MATRIX [MATRIX...] --claims RESIDUALS [RESIDUALS...]
        actors where two or more residuals missed claimed cells still hit (ADR-036)

Reads any layout the toolkit has produced: `| Stressor | Lens | A | B | Σ |`,
`| # | Stressor | A | B | TOTAL |`, dots or zeros for empty cells. A cell is
0, 1, `1?` or `?` (unknown, which counts as 1: unknown exposure is exposure).
Anything above 1 is reported, never summed silently: scoring is binary.

Standard library only, no network. Exit status: 0 nothing to report,
1 something to look at, 2 usage error.
"""

from __future__ import annotations

import argparse
import collections
import re
import sys
from pathlib import Path

LABEL_HEADERS = {"#", "id", "stressor", "lens", "class", "category", "type", "description",
                 "source", "tags", "notes", "stressor description", "tag"}
TOTAL_HEADER = re.compile(r"^(σ|sum|total|impact|= ?)$", re.IGNORECASE)
MARGIN_ROW = re.compile(r"^(total|σ|vulnerab|actor vulnerab)", re.IGNORECASE)
STRESSOR_ID = re.compile(r"\bS-\d+[a-z]?\b")


class UsageError(Exception):
    pass


def strip_md(text: str) -> str:
    return re.sub(r"\*+|`|(?<!\w)_+|_+(?!\w)", "", text).strip()


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in body.split("|")]


def score(cell: str) -> tuple[int, bool] | None:
    """(value, unknown) for a matrix cell, or None if it is not a score."""
    text = strip_md(cell)
    if text in ("", "·", ".", "-", "–", "0"):
        return 0, False
    if text == "?":
        return 1, True
    m = re.fullmatch(r"(\d+)(\?)?", text)
    if m:
        return int(m.group(1)), bool(m.group(2))
    return None


class Matrix:
    """The first table in a file with a total column and binary-looking actor columns."""

    def __init__(self, path: Path):
        self.path = path
        self.lines = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n")
        self.header_line = None
        for start, block in self._tables():
            header = [strip_md(c) for c in split_row(block[0][1])]
            totals = [k for k, h in enumerate(header) if TOTAL_HEADER.match(h)]
            if not totals:
                continue
            body = [(i, split_row(l)) for i, l in block[1:] if len(split_row(l)) == len(header)]
            data = [(i, c) for i, c in body if not MARGIN_ROW.match(strip_md(c[0]))]
            cols = []
            for k in range(totals[-1]):
                if header[k].lower() in LABEL_HEADERS or not data:
                    continue
                if sum(score(c[k]) is not None for _, c in data) / len(data) >= 0.8:
                    cols.append(k)
            if not cols:
                continue
            self.header_line, self.header, self.total_col = start, header, totals[-1]
            self.cols = cols
            self.actors = [header[k] for k in cols]
            self.label_cols = [k for k in range(totals[-1]) if k not in cols]
            self.rows = data
            self.margins = [(i, c) for i, c in body if MARGIN_ROW.match(strip_md(c[0]))]
            break
        if self.header_line is None:
            raise UsageError(f"{path}: no impact matrix found (a table with actor columns and a "
                             f"Σ / Total column)")

    def _tables(self):
        block, start = [], None
        for i, line in enumerate(self.lines):
            if line.strip().startswith("|"):
                if start is None:
                    start = i
                if not re.fullmatch(r"\|?[\s:|-]+\|?", line.strip()):
                    block.append((i, line))
            elif block:
                yield start, block
                block, start = [], None
        if block:
            yield start, block

    def key(self, cells: list[str]) -> str:
        """A row's stressor ID (S-12), or its first label cell's text."""
        for k in self.label_cols:
            m = STRESSOR_ID.search(strip_md(cells[k]))
            if m:
                return m.group(0)
        return strip_md(cells[self.label_cols[0]]) if self.label_cols else strip_md(cells[0])

    def cells(self) -> dict[str, dict[str, tuple[int, bool] | None]]:
        return {self.key(c): {self.header[k]: score(c[k]) for k in self.cols} for _, c in self.rows}


# --------------------------------------------------------------------------
# totals


def totals(path: Path, do_write: bool) -> tuple[list[str], bool]:
    m = Matrix(path)
    out, problems = [], 0
    grid = m.cells()
    col_sum = collections.Counter()
    unknown, severity, wrong = [], [], []
    row_sums = {}
    for i, c in m.rows:
        key = m.key(c)
        got = 0
        for k in m.cols:
            v = score(c[k])
            if v is None:
                severity.append(f"line {i + 1}: {key} × {m.header[k]} = '{strip_md(c[k])}' is not a score")
                continue
            value, unk = v
            if value > 1:
                severity.append(f"line {i + 1}: {key} × {m.header[k]} = {value}")
            if unk:
                unknown.append(f"{key} × {m.header[k]}")
            got += value
            col_sum[m.header[k]] += value
        row_sums[i] = got
        stated = re.search(r"\d+", strip_md(c[m.total_col]))
        if stated and int(stated.group()) != got:
            wrong.append(f"line {i + 1}: {key} cells sum to {got}, the row says {stated.group()}")
        elif not stated:
            wrong.append(f"line {i + 1}: {key} has no row total (cells sum to {got})")
    total = sum(col_sum.values())
    for i, c in m.margins:
        for k in m.cols:
            stated = re.search(r"\d+", strip_md(c[k]))
            if stated and int(stated.group()) != col_sum[m.header[k]]:
                wrong.append(f"line {i + 1}: column {m.header[k]} sums to {col_sum[m.header[k]]}, "
                             f"the totals row says {stated.group()}")
        stated = re.search(r"\d+", strip_md(c[m.total_col]))
        if stated and int(stated.group()) != total:
            wrong.append(f"line {i + 1}: the matrix sums to {total}, the totals row says {stated.group()}")
    if not m.margins:
        wrong.append("no totals row: the matrix without its margins is a table, not a diagnosis")

    out.append(f"{path.name}: {len(m.rows)} stressors × {len(m.actors)} actors, total system impact "
               f"{total}{f' ({len(unknown)} unknown cells counted as 1)' if unknown else ''}")
    if severity:
        problems += len(severity)
        out.append(f"\nNot binary ({len(severity)}): scoring is 0 or 1; a severity scale lets a "
                   f"stressor be argued down. Counted as written in the totals above:")
        out += [f"  - {s}" for s in severity[:12]]
    if wrong:
        problems += len(wrong)
        out.append(f"\nMargins ({len(wrong)}):")
        out += [f"  - {w}" for w in wrong[:12]]
    if unknown:
        out.append(f"\nUnknown cells ({len(unknown)}), each to be registered as an assumption: "
                   + ", ".join(unknown[:20]) + (" ..." if len(unknown) > 20 else ""))

    out += reading_aids(m, grid, col_sum, total)

    if do_write:
        if severity:
            out.append("\nNot written: fix the non-binary cells first; the margins of a matrix "
                       "that is not binary mean nothing.")
            return out, True
        write_margins(m, row_sums, col_sum, total)
        out.append(f"\nWritten: row totals and the totals row in {path.name}. No score was changed.")
        return out, bool(severity)
    return out, bool(problems)


def reading_aids(m: Matrix, grid: dict, col_sum: collections.Counter, total: int) -> list[str]:
    """The four checks of "Reading the matrix", as numbers. The diagnosis stays with the reader."""
    out = ["\nReading aids (the method's four checks; naming the mechanism is yours):"]
    if not total:
        return out + ["  - the matrix is empty"]
    ranked = sorted(m.actors, key=lambda a: -col_sum[a])
    top = ranked[:3]
    share = sum(col_sum[a] for a in top) / total
    out.append("  1. Concentration: " + ", ".join(f"{a} {col_sum[a]}" for a in top)
               + f" carry {share:.0%} of the total")
    sets: dict[frozenset, list[str]] = collections.defaultdict(list)
    for key, row in grid.items():
        hit = frozenset(a for a, v in row.items() if v and v[0] >= 1)
        if len(hit) >= 2:
            sets[hit].append(key)
    clusters = sorted(((ks, a) for a, ks in sets.items() if len(ks) >= 2), key=lambda x: -len(x[0]))
    if clusters:
        out.append("  2. Clusters (stressors hitting the identical actor set):")
        for keys, actors in clusters[:6]:
            out.append(f"     - {', '.join(keys[:8])}{' ...' if len(keys) > 8 else ''} "
                       f"→ {', '.join(sorted(actors))}")
    else:
        out.append("  2. Clusters: no two stressors hit the identical actor set; look for near matches")
    mean = total / len(m.actors)
    spread = (sum((col_sum[a] - mean) ** 2 for a in m.actors) / len(m.actors)) ** 0.5
    cv = spread / mean if mean else 0
    out.append(f"  3. Flatness: column totals vary by {cv:.2f} of their mean"
               + (" (flat: the stressors may be too generic)" if cv < 0.25 else ""))
    zeros = [a for a in m.actors if col_sum[a] == 0]
    out.append("  4. Zero columns: " + (", ".join(zeros) + " (stateless, or not understood?)"
                                        if zeros else "none"))
    return out


def write_margins(m: Matrix, row_sums: dict, col_sum: collections.Counter, total: int) -> None:
    lines = list(m.lines)

    def bold(cell: str, value: int) -> str:
        return f"**{value}**" if cell.startswith("**") or not cell else str(value)

    for i, c in m.rows:
        c = list(c)
        c[m.total_col] = bold(c[m.total_col], row_sums[i])
        lines[i] = "| " + " | ".join(c) + " |"
    margin = ["" for _ in m.header]
    margin[0] = "**Total**"
    for k in m.cols:
        margin[k] = f"**{col_sum[m.header[k]]}**"
    margin[m.total_col] = f"**{total}**"
    row = "| " + " | ".join(margin) + " |"
    if m.margins:
        lines[m.margins[0][0]] = row
    else:
        last = max(i for i, _ in m.rows)
        lines.insert(last + 1, row)
    text = "\n".join(lines)
    m.path.write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8", newline="\n")


# --------------------------------------------------------------------------
# compare


def compare(before: Path, after: Path) -> tuple[list[str], bool]:
    a, b = Matrix(before), Matrix(after)
    ga, gb = a.cells(), b.cells()
    common = [k for k in ga if k in gb]
    added_rows = [k for k in gb if k not in ga]
    removed_rows = [k for k in ga if k not in gb]
    actors = list(dict.fromkeys(a.actors + b.actors))
    added_cols = [x for x in b.actors if x not in a.actors]
    removed_cols = [x for x in a.actors if x not in b.actors]

    def val(grid, row, actor):
        v = grid.get(row, {}).get(actor)
        return v[0] if v else 0

    out = [f"{before.name} → {after.name}"]
    out.append(f"\nStressor set: {len(common)} shared"
               + (f", {len(added_rows)} added ({', '.join(added_rows[:8])}{' ...' if len(added_rows) > 8 else ''})"
                  if added_rows else "")
               + (f", {len(removed_rows)} removed ({', '.join(removed_rows[:8])})" if removed_rows else ""))
    if added_cols or removed_cols:
        out.append("Actor set: " + (f"added {', '.join(added_cols)}" if added_cols else "")
                   + ("; " if added_cols and removed_cols else "")
                   + (f"removed {', '.join(removed_cols)}" if removed_cols else ""))
    total_a = sum(val(ga, r, x) for r in common for x in actors)
    total_b = sum(val(gb, r, x) for r in common for x in actors)
    total_b_all = sum(val(gb, r, x) for r in gb for x in actors)
    out.append(f"\nTotal against the shared stressor set: {total_a} → {total_b} ({total_b - total_a:+d})")
    gone = sum(val(ga, r, x) for r in common for x in removed_cols)
    new = sum(val(gb, r, x) for r in common for x in added_cols)
    if gone or new:
        out.append(f"  of which {gone} left with removed actors and {new} arrived with added ones; "
                   f"on the actors in both, {total_a - gone} → {total_b - new} "
                   f"({(total_b - new) - (total_a - gone):+d})")
    if added_rows:
        out.append(f"Total against the expanded set: {total_b_all} "
                   f"(the {len(added_rows)} added stressors carry {total_b_all - total_b}). "
                   f"Comparing {sum(val(ga, r, x) for r in ga for x in actors)} with {total_b_all} "
                   f"would mix two stressor sets.")

    out.append("\n| Actor | Before | After | Delta | Residual applied |")
    out.append("|---|---|---|---|---|")
    for x in actors:
        before_x = sum(val(ga, r, x) for r in common)
        after_x = sum(val(gb, r, x) for r in common)
        note = " (added)" if x in added_cols else " (removed)" if x in removed_cols else ""
        out.append(f"| {x}{note} | {before_x if x in a.actors else '—'} | "
                   f"{after_x if x in b.actors else '—'} | {after_x - before_x:+d} |  |")
    out.append(f"| **Total** | **{total_a}** | **{total_b}** | **{total_b - total_a:+d}** |  |")
    out.append("\nThe last column is yours: which residual removed which cells.")

    both = [x for x in actors if x in a.actors and x in b.actors]
    cleared = [f"{r} × {x}" for r in common for x in both if val(ga, r, x) and not val(gb, r, x)]
    raised = [f"{r} × {x}" for r in common for x in both if not val(ga, r, x) and val(gb, r, x)]
    dropped = sum(val(ga, r, x) for r in common for x in removed_cols)
    out.append(f"\nCells cleared on shared stressors and actors ({len(cleared)}): "
               + (", ".join(cleared[:30]) + (" ..." if len(cleared) > 30 else "") if cleared else "none"))
    if dropped:
        out.append(f"Cells that left with a removed actor ({dropped}): not cleared, the column is gone "
                   f"({', '.join(removed_cols)}).")
    if raised:
        out.append(f"Cells that became 1 on shared stressors ({len(raised)}), worth a look: "
                   + ", ".join(raised[:30]))
    return out, bool(raised)


# --------------------------------------------------------------------------
# claims


RESIDUAL_HEADING = re.compile(r"^#{2,4}\s+(R-?[\w.]+)\b(.*)$")
CLAIM_LINE = re.compile(r"(S-\d+[a-z]?)\s*(?::\s*|\(\s*)([A-Za-z][\w/]*(?:\s*,\s*[A-Za-z][\w/]*)*)")
ACTOR_CODE = re.compile(r"[A-Z][A-Z0-9]{0,5}")


def parse_claims(path: Path, actors: list[str], keep_unknown: bool = False) -> dict[str, dict]:
    """Residual -> {stated: N or None, cells: [(S, actor)], outside: [(S, actor)]}.

    With keep_unknown, a claim on an actor code this matrix doesn't have is kept
    too: an actor removed since the claim was written is a fact about the claim."""
    known = set(actors)
    out: dict[str, dict] = {}
    current = None
    in_clears = False
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        h = RESIDUAL_HEADING.match(line)
        if h:
            current = h.group(1)
            title = strip_md(h.group(2)).lstrip(":—–- ").strip()
            out[current] = {"stated": None, "cells": [], "outside": [],
                            "title": (title[:60] + "…") if len(title) > 60 else title}
            in_clears = False
            continue
        if current is None:
            continue
        m = re.search(r"\*\*Clears (\d+) cells?", line, re.IGNORECASE)
        if m:
            out[current]["stated"] = int(m.group(1))
            in_clears = True
            continue
        if in_clears and line.startswith("**") and not re.search(r"outside", line, re.I):
            in_clears = False
        if not in_clears or not line.strip().startswith(("-", "*")):
            if in_clears and line.strip() and not line.strip().startswith(("-", "*")):
                in_clears = False
            continue
        outside = bool(re.search(r"outside the cluster", line, re.IGNORECASE))
        for s, cols in CLAIM_LINE.findall(line):
            for col in (c.strip() for c in cols.split(",")):
                if col in known or (keep_unknown and ACTOR_CODE.fullmatch(col)):
                    out[current]["outside" if outside else "cells"].append((s, col))
    return {k: v for k, v in out.items() if v["stated"] is not None or v["cells"] or v["outside"]}


def claims(residuals: Path, before: Path, after: Path | None) -> tuple[list[str], bool]:
    a = Matrix(before)
    ga = a.cells()
    b = Matrix(after) if after else None
    gb = b.cells() if b else None
    parsed = parse_claims(residuals, a.actors)
    if not parsed:
        raise UsageError(f"{residuals}: no residual with a `**Clears N cells:**` list was found")
    out = [f"{residuals.name} against {before.name}" + (f" and {after.name}" if after else "")]
    flagged = False
    owner: dict[tuple, list[str]] = collections.defaultdict(list)
    for name, r in parsed.items():
        cells = r["cells"] + r["outside"]
        for c in cells:
            owner[c].append(name)
        not_one = [f"{s} × {x}" for s, x in cells
                   if not (ga.get(s, {}).get(x) or (0, False))[0]]
        missing_row = sorted({s for s, _ in cells if s not in ga})
        listed = len(cells)
        line = f"\n{name}{' (' + r['title'] + ')' if r['title'] else ''}: claims {listed} cell(s)"
        line += f" ({len(r['outside'])} outside the cluster)" if r["outside"] else ""
        if r["stated"] is not None and r["stated"] != listed:
            line += f"; the text says {r['stated']}, the list has {listed}"
            flagged = True
        out.append(line)
        if missing_row:
            flagged = True
            out.append(f"  - stressors not in {before.name}: {', '.join(missing_row)}")
        if [c for c in not_one if c.split(' × ')[0] not in missing_row]:
            flagged = True
            out.append("  - claimed but not 1 before the residual (nothing to clear): "
                       + ", ".join(c for c in not_one if c.split(' × ')[0] not in missing_row))
        if gb is not None:
            gone = [f"{s} × {x}" for s, x in cells if x not in b.actors]
            still = [f"{s} × {x}" for s, x in cells
                     if x in b.actors and (gb.get(s, {}).get(x) or (0, False))[0]]
            if still:
                flagged = True
                out.append(f"  - still 1 in {after.name}: {', '.join(still)}")
            else:
                out.append(f"  - every claimed cell is 0 in {after.name}"
                           + (f", except {len(gone)} whose actor was removed: {', '.join(gone)}"
                              if gone else ""))
    shared = {c: n for c, n in owner.items() if len(n) > 1}
    distinct = len(owner)
    out.append(f"\nDistinct cells claimed across residuals: {distinct}"
               + (f" ({sum(len(v['cells']) + len(v['outside']) for v in parsed.values())} listed, "
                  f"{len(shared)} claimed by more than one)" if shared else ""))
    for (s, x), names in sorted(shared.items()):
        out.append(f"  - {s} × {x}: {', '.join(names)}")
    out.append("A compound forecast counts each cell once: " + str(distinct) + ".")
    if gb is not None:
        # Cleared between the iterations, on stressors in both, by nothing claimed:
        # either a residual's effect nobody wrote down, or a re-score to explain.
        unclaimed = [f"{s} × {x}" for s, row in ga.items() if s in gb
                     for x, v in row.items()
                     if v and v[0] and x in b.actors
                     and not (gb[s].get(x) or (0, False))[0] and (s, x) not in owner]
        if unclaimed:
            flagged = True
            out.append(f"\nCleared with no residual claiming them ({len(unclaimed)}): "
                       + ", ".join(unclaimed) + ". Name what cleared each one: an effect no "
                       "residual recorded, or a re-score that needs its reason.")
    return out, flagged


# --------------------------------------------------------------------------
# rollup


GROUP_LINE = re.compile(r"^\s*(?:[-*]\s+)?([^:|]+?)\s*:\s*(.+?)\s*$")


def parse_groups(path: Path, actors: list[str]) -> dict[str, list[str]]:
    """`name: A, B, C` per line, or a two-column table `| name | A, B, C |`.

    A line is a group only if every member looks like an actor (a column of the
    matrix, or an actor code), so prose around the groups is ignored. A code
    that isn't in the matrix is kept, and refused by the caller."""
    known = set(actors)
    groups: dict[str, list[str]] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        text = strip_md(line)
        if not text or text.startswith("#"):
            continue
        if text.startswith("|"):
            cells = split_row(text)
            if len(cells) != 2:
                continue
            name, cols = cells
        else:
            m = GROUP_LINE.match(text)
            if not m:
                continue
            name, cols = m.group(1), m.group(2)
        members = [c for c in re.split(r"[,\s]+", cols.strip().rstrip(".")) if c]
        if members and all(c in known or ACTOR_CODE.fullmatch(c) for c in members):
            groups[name.strip()] = members
    return groups


def rollup(path: Path, groups_path: Path) -> tuple[list[str], bool]:
    m = Matrix(path)
    grid = m.cells()
    groups = parse_groups(groups_path, m.actors)
    if not groups:
        raise UsageError(f"{groups_path}: no group found (one `name: A, B, C` per line)")
    unknown = sorted({a for cols in groups.values() for a in cols if a not in m.actors})
    if unknown:
        raise UsageError(f"{groups_path}: not actors in {path.name}: {', '.join(unknown)}")

    def hit(row: dict, actor: str) -> bool:
        v = row.get(actor)
        return bool(v and v[0])

    col_sum = {a: sum(hit(r, a) for r in grid.values()) for a in m.actors}
    ranked = sorted(m.actors, key=lambda a: -col_sum[a])
    out = [f"{path.name}: {len(grid)} stressors × {len(m.actors)} actors, total "
           f"{sum(col_sum.values())}; {len(groups)} group(s) from {groups_path.name}",
           "Most-hit single actors: " + ", ".join(f"{a} {col_sum[a]}" for a in ranked[:5])]
    out.append("\n| Group | Actors | Cells | Rows | Most-hit actor outside it | Outranks it |")
    out.append("|---|---|---|---|---|---|")
    flagged = False
    crossing: dict[str, list[str]] = {}
    member_of: dict[str, list[str]] = collections.defaultdict(list)
    for name, cols in groups.items():
        for a in cols:
            member_of[a].append(name)
        rows = [k for k, r in grid.items() if any(hit(r, a) for a in cols)]
        crossing[name] = [f"{k} ({', '.join(a for a in cols if hit(r, a))})"
                          for k, r in grid.items() if sum(hit(r, a) for a in cols) >= 2]
        outside = [a for a in ranked if a not in cols]
        top = outside[0] if outside else None
        beats = bool(top) and len(rows) > col_sum[top]
        flagged |= beats
        out.append(f"| {name} | {', '.join(f'{a} {col_sum[a]}' for a in cols)} | "
                   f"{sum(col_sum[a] for a in cols)} | {len(rows)} | "
                   f"{f'{top} {col_sum[top]}' if top else '—'} | {'**yes**' if beats else 'no'} |")
    out.append("\nRows, not cells, are the comparison: a single actor's cells are its rows, "
               "and a group's cells count a row once per member it hits.")
    for name, rows in crossing.items():
        if rows:
            out.append(f"\n{name}: rows crossing two or more of its actors ({len(rows)}), the "
                       f"common-mode candidates the columns hide:")
            out += [f"  - {r}" for r in rows[:20]] + (["  - ..."] if len(rows) > 20 else [])
    shared = {a: g for a, g in member_of.items() if len(g) > 1}
    if shared:
        out.append("\nIn more than one group: "
                   + "; ".join(f"{a} ({', '.join(g)})" for a, g in shared.items()))
    out.append("\nA group that outranks the most-hit actor is a candidate for `ablate` (ADR-028). "
               "The grouping is yours: a substrate nobody declared stays hidden.")
    return out, flagged


# --------------------------------------------------------------------------
# ablate


CLASS_LINE = re.compile(r"^\s*(?:[-*]\s+|\|\s*)?([^\s:|]+)\s*[:|]\s*(vanish|inherit|morph)\b"
                        r"[\s|:—–-]*(.*?)[\s|]*$", re.IGNORECASE)


def parse_classes(path: Path) -> dict[str, tuple[str, str]]:
    """Row -> (vanish | inherit | morph, reason): `S-8: inherit — why` per line,
    or a table row `| S-8 | inherit | why |`."""
    out = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        m = CLASS_LINE.match(strip_md(line))
        if m:
            out[m.group(1)] = (m.group(2).lower(), m.group(3).strip())
    return out


def lens_of(m: Matrix, cells: list[str]) -> str:
    for k in m.label_cols:
        if m.header[k].lower() == "lens":
            return re.sub(r"\s*[,/]\s*", "/", strip_md(cells[k])) or "—"
    return "—"


def ablate(path: Path, remove: list[str], residuals: list[str], claim_files: list[Path],
           classify: Path | None, substitute: str | None,
           aspiration: str | None) -> tuple[list[str], bool]:
    m = Matrix(path)
    grid = m.cells()
    lens = {m.key(c): lens_of(m, c) for _, c in m.rows}
    order = {k: n for n, k in enumerate(grid)}
    bad = [c for c in remove + ([aspiration] if aspiration else []) if c not in m.actors]
    if bad:
        raise UsageError(f"not actors in {path.name}: {', '.join(bad)}")
    if substitute in remove:
        raise UsageError(f"the substitute {substitute} is one of the actors being removed")
    if bool(residuals) != bool(claim_files):
        raise UsageError("--residuals and --claims go together: the residuals being removed, "
                         "and the files that record what every residual clears")

    def v(row: str, actor: str | None) -> int:
        x = grid.get(row, {}).get(actor) if actor else None
        return 1 if x and x[0] else 0

    total = sum(v(r, a) for r in grid for a in m.actors)
    classes = parse_classes(classify) if classify else {}
    touching = [r for r in grid if any(v(r, a) for a in remove)]
    rows = [r for r in grid if r in touching or r in classes]
    unclassified = [r for r in touching if r not in classes]
    stray = [r for r in classes if r not in grid]
    vanish = {r for r in rows if classes.get(r, ("",))[0] == "vanish"}
    dropped = substitute == "none"
    existing = substitute in m.actors
    flagged = bool(unclassified or stray)

    out = [f"Ablation of {', '.join(remove)} on {path.name}: {len(grid)} stressors × "
           f"{len(m.actors)} actors, total {total}"]
    base = next((re.match(r"(.*?scoring baseline\W*[^.]*\.?)", strip_md(l), re.I).group(1)
                 for l in m.lines if re.search(r"scoring baseline", l, re.I)), None)
    pre = sorted(set(re.findall(r"scored pre-D\d+", strip_md("\n".join(m.lines)))),
                 key=lambda s: int(s.split("D")[-1]))
    out.append(f"Baseline: {base}" if base else
               f"Baseline: not stated in {path.name}. Name the decisions taken since it was "
               f"scored before quoting the net (ADR-028 §6).")
    if pre:
        out.append(f"  the file also says: {', '.join(pre)}")
    if residuals:
        out.append(f"Residuals removed: {', '.join(residuals)} (claims from "
                   f"{', '.join(f.name for f in claim_files)})")
    if dropped:
        out.append("Substitute: none. The intentions these actors carried are dropped, "
                   "and the brief must say so.")
    elif substitute:
        out.append(f"Substitute: {substitute} ({'an actor in the matrix' if existing else 'a new actor'})")
    else:
        flagged = True
        out.append("Substitute: not named. Every intention needs a carrier, or `--substitute none` "
                   "to say it is dropped (ADR-028 §2). Nothing is counted as moving.")

    removed: collections.Counter = collections.Counter()
    back: collections.Counter = collections.Counter()
    asp = 0
    rescore = []
    out.append(f"\n| Row | Lens | Class | Cells leaving | Back on {substitute or 'the substitute'} | Why |")
    out.append("|---|---|---|---|---|---|")
    for r in rows:
        cls, why = classes.get(r, ("", ""))
        here = sum(v(r, a) for a in remove)
        if cls == "vanish":
            gone = sum(v(r, a) for a in m.actors)
            asp -= v(r, aspiration)
            leaving, returning = f"{gone} (the row)", "—"
        else:
            gone = here
            if aspiration in remove:
                asp -= v(r, aspiration)
            leaving, returning = str(gone), "—"
            if cls in ("inherit", "morph") and here and substitute and not dropped:
                add = 0 if existing and v(r, substitute) else 1
                back[lens[r]] += add
                asp += add if aspiration == substitute else 0
                returning = str(add) + (f" ({substitute} already 1)" if not add else "")
            if cls == "morph":
                rescore.append(r)
        removed[lens[r]] += gone
        out.append(f"| {r} | {lens[r]} | {cls or '**unclassified**'} | {leaving} | {returning} | {why} |")

    reopened = 0
    if claim_files:
        claimed: dict[str, set] = collections.defaultdict(set)
        for f in claim_files:
            for name, r in parse_claims(f, m.actors, keep_unknown=True).items():
                claimed[name] |= set(r["cells"] + r["outside"])
        missing = [n for n in residuals if n not in claimed]
        if missing:
            raise UsageError(f"not found in the claims files: {', '.join(missing)}")
        others: dict[tuple, list[str]] = collections.defaultdict(list)
        for name, cells in claimed.items():
            if name not in residuals:
                for c in cells:
                    others[c].append(name)
        cut = sorted(set().union(*(claimed[n] for n in residuals)),
                     key=lambda c: (order.get(c[0], len(order)), c[0], c[1]))
        reopen, not_back = [], []
        for s, a in cut:
            if s not in grid:
                not_back.append(f"{s} × {a}: {s} is not a stressor in {path.name}")
            elif a not in m.actors:
                not_back.append(f"{s} × {a}: {a} is not an actor in {path.name}")
            elif a in remove:
                not_back.append(f"{s} × {a}: {a} is being removed")
            elif s in vanish:
                not_back.append(f"{s} × {a}: the row vanishes with the removal (circular credit)")
            elif (s, a) in others:
                not_back.append(f"{s} × {a}: also claimed by {', '.join(others[(s, a)])}")
            elif v(s, a):
                not_back.append(f"{s} × {a}: already 1")
            else:
                reopen.append(f"{s} × {a}")
                back[lens[s]] += 1
                asp += 1 if a == aspiration else 0
        reopened = len(reopen)
        out.append(f"\nRe-open set: cells {', '.join(residuals)} cleared that no remaining residual "
                   f"claims ({reopened}): " + (", ".join(reopen) if reopen else "none"))
        if not_back:
            out.append(f"Claimed, and not re-opened ({len(not_back)}):")
            out += [f"  - {n}" for n in not_back]
    else:
        flagged = True
        out.append("\nRe-open set: not computed. Pass --residuals and --claims (ADR-028 §4); without "
                   "it the net counts only what leaves.")

    leaving_total, back_total = sum(removed.values()), sum(back.values())
    net = back_total - leaving_total
    out.append(f"\nNet, a forecast: {leaving_total} cell(s) leave, {back_total - reopened} come back on "
               f"{substitute if substitute and not dropped else 'no substitute'}, {reopened} re-open: "
               f"{total} → {total + net} ({net:+d})")
    lenses = sorted(set(removed) | set(back))
    out.append("  by lens: " + ", ".join(f"{x} {back[x] - removed[x]:+d}" for x in lenses))
    if aspiration:
        out.append(f"  on {aspiration}, the aspiration's column: {asp:+d}")
    if unclassified:
        out.append(f"  provisional: {len(unclassified)} row(s) unclassified, counted as leaving "
                   f"their removed columns with nothing back")
    if rescore:
        out.append(f"To re-score on {substitute}: {', '.join(rescore)} (morph)")
    out.append("The rows the substitute brings with it are named, not scored here: generate and walk "
               "them before the brief quotes a final number.")
    if unclassified:
        out.append(f"\nRows to classify ({len(unclassified)}), one line each in the --classify file:")
        out += [f"  {r}: inherit | vanish | morph — <why>" for r in unclassified]
    if stray:
        out.append(f"\nClassified but not stressors in {path.name}: {', '.join(stray)}")
    return out, flagged


# --------------------------------------------------------------------------
# premise


def premise(matrices: list[Path], claim_files: list[Path]) -> tuple[list[str], bool]:
    """Actors where two or more residuals missed the cells they claimed (ADR-036).

    Round n is claim_files[n-1], proposed against matrices[n-1] and re-scored in
    matrices[n]. A residual misses a cell when the cell was 1 before it, and the
    re-score still has it at 1 with the stressor and the actor both still there.
    A miss counts only while the cell is still 1 in the last matrix: one a later
    residual cleared is reported as settled. Two residuals missing on one actor
    are two fixes failing the same gate, and the premise they share is the
    suspect. Naming that premise is the architect's; this only finds where."""
    if len(matrices) < 2:
        raise UsageError("premise needs two or more matrices: the one a round's residuals were "
                         "proposed against, and the re-score after them")
    if len(claim_files) != len(matrices) - 1:
        raise UsageError(f"{len(matrices)} matrices make {len(matrices) - 1} round(s): pass "
                         f"{len(matrices) - 1} residuals file(s) with --claims, one per round, in order")
    ms = [Matrix(p) for p in matrices]
    grids = [m.cells() for m in ms]
    last, glast = ms[-1], grids[-1]
    lens: dict[str, str] = {}
    for m in ms:
        lens.update({m.key(c): lens_of(m, c) for _, c in m.rows})

    def hit(grid: dict, s: str, a: str) -> bool:
        v = grid.get(s, {}).get(a)
        return bool(v and v[0])

    out = [f"Premise check: {len(claim_files)} round(s) over {len(ms)} matrices ("
           + " → ".join(p.name for p in matrices) + ")",
           "A residual misses a cell it claimed when the re-score after it still has the cell at 1."]
    missed: dict[str, dict[str, list[str]]] = collections.defaultdict(lambda: collections.defaultdict(list))
    first_round: dict[str, int] = {}
    for n, (f, before, after) in enumerate(zip(claim_files, ms, ms[1:]), 1):
        gb, ga = grids[n - 1], grids[n]
        parsed = parse_claims(f, before.actors)
        if not parsed:
            raise UsageError(f"{f}: no residual with a `**Clears N cells:**` list was found")
        here = []
        for name, r in parsed.items():
            for s, a in dict.fromkeys(r["cells"] + r["outside"]):
                if not hit(gb, s, a) or s not in ga or a not in after.actors:
                    continue            # nothing to clear, or nothing left to score: `claims` says which
                if hit(ga, s, a):
                    here.append(f"{name} {s} × {a}")
                    if name not in missed[a][s]:
                        missed[a][s].append(name)
                    first_round.setdefault(name, n)
        out.append(f"\nRound {n}, {f.name} ({before.path.name} → {after.path.name}): "
                   + (f"{len(here)} claimed cell(s) missed: {', '.join(here)}" if here
                      else "every claimed cell it could clear was cleared"))

    candidates, settled = [], []
    for a, cells in missed.items():
        still = {s: names for s, names in cells.items() if a in last.actors and hit(glast, s, a)}
        for s, names in cells.items():
            if s not in still:
                settled.append(f"{s} × {a} ({', '.join(names)})")
        residuals = list(dict.fromkeys(x for names in still.values() for x in names))
        if len(residuals) >= 2:
            candidates.append((a, residuals, still))

    if not candidates:
        out.append(f"\nPremise candidates: none. No actor has two residuals that missed cells still "
                   f"1 in {last.path.name}.")
    else:
        out.append(f"\nPremise candidates ({len(candidates)}): an actor where two or more residuals "
                   f"missed claimed cells that are still 1 in {last.path.name}.")
    for a, residuals, still in sorted(candidates, key=lambda c: (-len(c[1]), c[0])):
        out.append(f"\n{a}: " + ", ".join(f"{x} (round {first_round[x]})" for x in residuals))
        for s, names in still.items():
            out.append(f"  - {s} × {a} ({lens.get(s, '—')}): missed by {', '.join(names)}")
        spread = collections.Counter(lens.get(s, "—") for s in still)
        out.append("  lens of the cells still hit: " + ", ".join(f"{k} {v}" for k, v in spread.most_common()))
        who = (f"{residuals[0]} and {residuals[1]} both" if len(residuals) == 2
               else f"{', '.join(residuals[:-1])} and {residuals[-1]} all")
        out.append(f"  Write down the one sentence about {a} that {who} assumed, "
                   f"register it, and name the observation that would come out differently if it were "
                   f"false. Test it before another residual is proposed against {a}.")
    if settled:
        out.append(f"\nMissed, then cleared by a later round (not candidates): {', '.join(settled)}")
    return out, bool(candidates)


# --------------------------------------------------------------------------


def main(argv: list[str]) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(prog="matrix.py", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("totals")
    p.add_argument("matrix")
    p.add_argument("--write", action="store_true")
    p = sub.add_parser("compare")
    p.add_argument("before")
    p.add_argument("after")
    p = sub.add_parser("claims")
    p.add_argument("residuals")
    p.add_argument("before")
    p.add_argument("--after")
    p = sub.add_parser("rollup")
    p.add_argument("matrix")
    p.add_argument("--groups", required=True)
    p = sub.add_parser("ablate")
    p.add_argument("matrix")
    p.add_argument("--remove", required=True)
    p.add_argument("--residuals", dest="removed_residuals")
    p.add_argument("--claims", nargs="+", default=[])
    p.add_argument("--classify")
    p.add_argument("--substitute")
    p.add_argument("--aspiration")
    p = sub.add_parser("premise")
    p.add_argument("matrices", nargs="+")
    p.add_argument("--claims", nargs="+", required=True)
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 2

    def names(value: str | None) -> list[str]:
        return [x.strip() for x in (value or "").split(",") if x.strip()]

    try:
        files = [getattr(args, n, None) for n in ("matrix", "before", "after", "residuals",
                                                   "groups", "classify")]
        for value in files + list(getattr(args, "claims", [])) + list(getattr(args, "matrices", [])):
            if value and not Path(value).is_file():
                raise UsageError(f"no such file: {value}")
        if args.command == "totals":
            out, flagged = totals(Path(args.matrix), args.write)
        elif args.command == "compare":
            out, flagged = compare(Path(args.before), Path(args.after))
        elif args.command == "claims":
            out, flagged = claims(Path(args.residuals), Path(args.before),
                                  Path(args.after) if args.after else None)
        elif args.command == "rollup":
            out, flagged = rollup(Path(args.matrix), Path(args.groups))
        elif args.command == "premise":
            out, flagged = premise([Path(f) for f in args.matrices], [Path(f) for f in args.claims])
        else:
            out, flagged = ablate(Path(args.matrix), names(args.remove), names(args.removed_residuals),
                                  [Path(f) for f in args.claims],
                                  Path(args.classify) if args.classify else None,
                                  args.substitute, args.aspiration)
    except UsageError as exc:
        print(f"matrix: {exc}", file=sys.stderr)
        return 2
    print("\n".join(out))
    return 1 if flagged else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
