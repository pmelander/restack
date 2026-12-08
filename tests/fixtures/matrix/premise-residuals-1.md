# Residuals, iteration 1 (Harbourline)

## R1: Payment retry with backoff

PS retries a failed charge three times before the booking fails.

**Clears 3 cells:**
- S-1: PS.
- S-2: PS.
- S-3: PS.

## R2: Confirmation outbox

**Clears 2 cells:**
- S-5: NT.
- S-3: NT.

**Creates:** OB, the outbox relay.

## R3: Seat-hold queue

**Clears 1 cell:**
- S-4: SM.

## R4: Seat-map cache

**Clears 2 cells:**
- S-1: SM.
- S-4: SM.
