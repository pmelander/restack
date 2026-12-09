# ADR-0007: A locker bank keeps a copy of its reservation list

**Status:** Accepted
**Date:** 2026-04-20
**Deciders:** Lockerline architect
**Reversibility:** Reversible
**Addresses residuals:** R1
**Assumptions:** none

> **Amended 2026-04-21 (D4):** the bank keeps the list for one hour, which
> resolves SYS-1 from the complete review.

## Context

The complete review (SYS-1) found a bank blind to new reservations during a
network cut.

## Decision

We will have each bank keep a copy of its reservation list for one hour.

## Knock-on changes

None. Grepped docs/ for "reservation list"; only the review mentions it.
