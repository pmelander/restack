# ADR-0006: A locker bank unlocks with codes it can check on its own

**Status:** Accepted
**Date:** 2026-04-20
**Deciders:** Lockerline architect (D3)
**Reversibility:** Costly to reverse
**Addresses residuals:** R1
**Assumptions:** none

## Context

Iteration 2 found that a bank with no network can't unlock for a courier,
which defeats the aspiration directly.

## Decision

We will sign each unlock code so the bank can check it with no network.

## Knock-on changes

None. Grepped docs/ for "unlock"; only the matrices mention it.
