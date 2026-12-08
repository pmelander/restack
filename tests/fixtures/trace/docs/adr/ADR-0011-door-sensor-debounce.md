# ADR-0011: Door sensors are debounced in the controller

**Status:** Proposed

**Date:** 2026-04-16

**Deciders:** Lockerline architect

**Addresses residuals:** R6

## Context

A door that bounces on closing reports closed, open and closed again, and the
reservation records two fills.

## Decision

We will ignore a door change that is reversed within 300 milliseconds.

## Knock-on changes

None. Grepped docs/ for "debounce" and "bounce"; no document specifies door timing.
