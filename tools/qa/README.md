# QA gates — Freeway Warrior

Stdlib-only, prose-free (section numbers and counts only).
Exit codes: 0 pass/SKIP, 1 violation, 2 usage/env. Per-book data
lives in `bookNN/qa_config.py` (single `QA` dict); shared logic
lives here. A book is not done until every gate wired in its
`book.json` passes.

Wired in Phase 1:

- `qa_full.py` — structural gate over chunks + compiled JSON:
  missing knots, unresolved diverts, orphans/unreachable,
  choice audit, RNT partitions, TODO census, bold-phantom,
  intro shape, image census, `inkVersion` 21 pin, CRT hash pin,
  combat/RNT exact-match pins (counts, lists, params), gated-choice
  census as a FAIL pin, readability.
- `qa_fuzz.py` — random walks over the divert graph (stateful
  approximation: creation rolls parsed from `rules.ink`, literal
  END losses, CRT sims parsed from `engine/crt.ink`, skill-preset
  and resource approximations documented in its header) plus a
  static RNT 0–9 both-outcomes enumeration. Gates: softlocks and
  RNT unit coverage; walk coverage is INFO.
- `qa_montecarlo.py` — textual live-parse of combat calls with
  the CRT parsed at runtime from `engine/crt.ink`; fails only on
  parse/count mismatch vs config. Win% is report data.
- `qa_exploit_cycles.py` — same-visit free re-roll farming census
  (own-knot SCCs with a roll and no consumption); stale/uncited
  allows fail under `--strict`.
- `qa_gaps.py` / `qa_signals.py` — live signal-vs-code censuses
  from ingest TSVs (ammo/meal/water/medikit/rnt categories);
  uncovered signal sections fail unless allow-listed in config
  (ALLOW growth needs a `decisions.log` entry).
- `qa_unvisited.py` — unreachable set must equal `orphan_allow`
  exactly (stale allows fail too).
- `qa_detail.py` — per-knot numbers dump; fails on any remaining
  TODO.

Pending Phase 2 (not vendored yet): `qa_state_bfs.py`
(path-sensitive may-reach BFS over skills/resources/items) and
`qa_ink_harness.py` (drives the real compiled runtime with ledger
invariants). Their Freeway models are retargeted and wired with
pins in Phase 2 — see `book01/decisions.log` (g).

Pins discipline: `expected_*` fingerprints are exact-match FAIL
pins. Directed asserts (`knot_asserts`, `choice_asserts`,
`rules_asserts`, ordered pairs, and absent pins via
`knot_asserts_absent`) catch gate regressions the walks cannot
see. Stale comments drift — re-grep config comments against
measured counts before shipping a book.
