# Journey State

**Last Updated:** 2026-07-14
**Implementation status:** Code phase: slices one and two merged and dormant in production; slice three in test.
**Design boundary:** the reservation service and the locker controller, ending at the courier app's API (D2).
**Terrain Type:** Greenfield
**Current Phase (2026-07-14):** Code phase, slice three.

---

## Aspiration

Couriers can drop a parcel at any locker bank, even when the bank is offline.

---

## Implementation

One line per piece of the build, current state only. What changed and when is in the Journey History.

- **Slice one, the reservation API:** merged (PR 4101); dormant in production behind the depot gateway
- **Slice two, offline unlock codes:** merged (PR 4122, 4130); dormant in production
- **Slice three, the reservation-list cache:** in test; the replay job built, not yet reviewed

---

## Current Position

### 2026-07-14 (`/restack-journey where`), supersedes the 2026-06-30 position below

- **Where we are:** slice three in test; the replay job built.
- **Next move:** `/restack-design-review complete` on slice three.

### 2026-06-30 (superseded)

- **Next move:** build slice three.

---

## Earlier values

What the header fields said before they were last rewritten, word for word.

- 2026-07-14 · **Implementation status:** Code phase since 2026-05-04 (D6). Slice one merged: the reservation API behind the depot gateway (PR 4101), dormant in production. Slice two merged: offline unlock codes on the controller (PR 4122, 4130) *(amended 2026-06-02, `/restack-journey where`: slice two added)*. Slice three is in progress: the reservation-list cache runs in test, ~~not built yet: the replay job~~ the replay job is built *(amended 2026-06-30, `/restack-journey where`: slice three added; was: "Slices one and two merged.")* *(amended 2026-05-04, `/restack-journey where`; was: Design-only. Nothing implemented.)*

---

## Journey History

- 2026-03-01 · `/restack-journey start` · terrain Greenfield, route discover-stress-decide · D1
- 2026-05-04 · `/restack-journey where` · code phase begins · D6
- 2026-06-02 · `/restack-journey where` · slice two merged
- 2026-06-30 · `/restack-journey where` · slice three started
- 2026-07-14 · `/restack-journey where` · slice three in test
