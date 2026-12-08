# Residuals, iteration 2 (Harbourline)

## R5: Seat-hold expiry sweeper

**Clears 1 cell:**
- S-4: SM.

## R6: Payment circuit breaker

PS stops calling the provider after five failures and fails bookings fast.

**Clears 3 cells:**
- S-1: PS.
- S-3: PS.
- **Outside the cluster:** S-6 (BK; a failed booking no longer holds the request open)

**Creates:** CB, the breaker's state.
