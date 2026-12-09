# ADR-0004: The locker controller reports door state on every change

**Status:** Accepted
**Date:** 2026-04-05
**Deciders:** Lockerline architect
**Reversibility:** Reversible
**Addresses residuals:** none — not residual-driven
**Assumptions:** rests on A-2

## Context

A compartment marked filled while its door is still open is the commonest
courier complaint in the pilot.

## Decision

We will have the controller report every door change to the reservation
service, and treat a compartment as filled only after a closed report.

## Knock-on changes

None. Grepped docs/ for "door state"; no other document specifies it.
