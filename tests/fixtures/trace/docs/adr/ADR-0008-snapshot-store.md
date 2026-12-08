# ADR-0008: Reservations rebuild from a snapshot store

**Status:** Accepted

**Date:** 2026-04-12

**Deciders:** Lockerline architect

**Addresses residuals:** R4

**Stands on:** a snapshot plus the events after it rebuilds the state the full stream does · walked · A-4

## Context

Rebuilding a reservation from its whole event stream (ADR-0003) takes minutes
for a busy locker bank, and a controller reboot waits on it.

## Decision

We will write a snapshot of each reservation every hundred events, and rebuild
from the newest snapshot forward.

## Knock-on changes

None. Grepped docs/ for "snapshot"; no document describes the rebuild.
