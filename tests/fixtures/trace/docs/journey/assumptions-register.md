# Assumptions Register

| ID | Assumption | Source | Validates it | Depends on it | Status | Status date |
|---|---|---|---|---|---|---|
| A-1 | Couriers arrive within 30 minutes of reserving | depot manager | a week of reservation logs | ADR-0002 | Open | 2026-03-10 |
| A-2 | Locker controllers report door state within a second | vendor sheet | a bench test | ADR-0004 | Maybe | 2026-04-05 |
| A-3 | Recipients have a phone that receives SMS | inference | customer survey | ADR-0007 | Resolved | 2026-04-09 |
| A-4 | A snapshot plus the events after it rebuilds the state the full stream does | walked on the path map | Test: rebuild a day's reservations both ways and compare | ADR-0008 (stands on) | Open | 2026-04-12 |

## Status lines

- A-1 · Open · 2026-03-10 · registered
- A-2 · Open · 2026-04-05 · registered
- A-3 · Open · 2026-04-08 · registered
- A-1 · Resolved · 2026-04-12 · the logs show 94% within 20 minutes
- A-3 · Resolved · 2026-04-09 · survey returned
- A-4 · Open · 2026-04-12 · registered
