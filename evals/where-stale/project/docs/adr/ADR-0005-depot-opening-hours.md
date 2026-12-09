# ADR-0005: Reservations expire at the depot's closing time

**Status:** Accepted
**Date:** 2026-04-06
**Deciders:** Lockerline architect
**Reversibility:** Reversible
**Addresses residuals:** none — not residual-driven
**Assumptions:** rests on A-1

## Context

A reservation held overnight blocks a compartment a morning courier needs.

## Decision

We will expire an unfilled reservation at the depot's closing time.

## Knock-on changes

None. Grepped docs/ for "expire"; no other document specifies expiry.
