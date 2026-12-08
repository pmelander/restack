# ADR-0010: Operators replay the event stream from a job

**Status:** Accepted

**Date:** 2026-04-15

**Deciders:** Lockerline architect

**Addresses residuals:** R5

**Stands on:** replaying a day's stream twice leaves every reservation as one replay does · run · replay probe on the staging copy, reviews/replay-probe-2026-04-14.md

## Context

Operators replay events by hand after an incident, one reservation at a time.

## Decision

We will give operators a replay job that takes a time range.

## Knock-on changes

None. Grepped docs/ for "replay"; only the review mentions it, and reviews are history.
