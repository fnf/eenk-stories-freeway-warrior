# Freeway Warrior (Project Aon) — eenk ports

Playable Ink ports of Joe Dever's *Freeway Warrior* gamebooks for
the custom eenk firmware on the locked Xteink X4, built locally
from Project Aon XHTML raws (personal use only; see `TOOLCHAIN.md`).

Books: 1 *Highway Holocaust*, 2 *Slaughter Mountain Run*,
3 *The Omega Zone*, 4 *California Countdown* (350 sections each).

Mechanics (see `book01/decisions.log` (e) for the verified
baseline): Close Combat Skill = RNT + 10, ENDURANCE = RNT + 20;
five Survival Skills (Driving, Shooting, Field Craft, Stealth,
Perception) held as point levels (3 each + 4 allocated, +4 per
completed book); ratio-based close combat on the series' own
Close Combat Results Table (one shared table, verified against
the printed scans — see decisions (c)); Meals, Water Canteen
drinks and Medi-kit units as counted resources; calibre-based
ammunition with the printed pouch equivalence.

Status: Book 1 shipped (Phases 0–4 complete, plus a post-ship
review round fixing printed-mechanic defects and QA vacuity —
see decisions (y); quiet hand-RNT presentation per (z);
quiet skill-test tunnel reports per (aa); final series
review (ah): Salt item, ANY_FIRE diverts, predecessor
menus, pick-one, QA pin backport). Book 2 shipped
alongside it (Phases 1–4 complete; see `book02/decisions.log`
(g)/(h)) — enrich passes implemented (TODOs 0), all 10 wired QA
gates pass (plus a post-ship review round — predecessor-
charged firings, sect349 weapon-kind totals, LIST codes
15–17, sect320 actual-delta restore, QA pin hardening; see
`book02/decisions.log` (i)/(j)/(k)/(l)/(m)/(n)),
and the ship build produces `.bin`/`.media`/`.eenk`
under `book01/build/full/` and `book02/build/full/`
(gitignored) for SD `/stories/freeway01/` and
`/stories/freeway02/`. Book 3 shipped alongside them
(Phases 1–4 complete, plus post-ship review rounds — sect103
unconditional losses and veteran pack codes 11–17 (i), sect27
second firing charge and BFS/harness modelling fixes (j),
sect88/176 immediate round-limit legs plus shared QA/fuzz
hardening (k); see `book03/decisions.log` (g)/(h)/(i)/(j)/(k)/(l)/(m)) —
enrich passes implemented (TODOs 0), all 10 wired QA gates
pass, and the ship build produces `.bin`/`.media`/`.eenk`
under `book03/build/full/` (gitignored) for SD
`/stories/freeway03/`. Book 4 shipped alongside them
(Phases 1–4 complete, plus review round 1 — sect31/169 skill
totals, sect213 Fire Extinguisher divert, sect270 predecessor
firings, sect154 single-charge fix, sect343 possession-bonus
kind 23 and QA pin hardening (j); review round 2 adds the
sects 120/310/323 thresh diverts, the nine 'able to do so'
firing-wish gates, the veteran 0-15 skill-entry range and
further pin hardening (k); see `book04/decisions.log`
(i)/(j)/(k)/(l)/(m)) —
enrich passes implemented (TODOs 0), all 10 wired QA gates
pass, and the ship build produces `.bin`/`.media`/`.eenk`
under `book04/build/full/` (gitignored) for SD
`/stories/freeway04/`.
Progression between books is manual re-entry (no cross-story
saves): finish a book, then start the next as a veteran and
re-enter your scores, skills and kit (both wizard paths).

## Quickstart

```sh
./download_books.sh --book 01
python tools/build.py --book 01 --skip-qa   # compile check
python tools/build.py --book 01             # + 10 QA gates
python tools/build.py --book 01 --with-media --with-eenk  # ship artifacts
python tools/build.py --book 02 --with-media --with-eenk  # Book 2 ship artifacts
python tools/build.py --book 03 --with-media --with-eenk  # Book 3 ship artifacts
python tools/build.py --book 04 --with-media --with-eenk  # Book 4 ship artifacts
```

Local tool paths go in environment variables only
(`INKLECATE`, `INKCPP_CL`, `PYTHON`, `FREEWAY_MATERIALS`,
`SOURCE_DATE_EPOCH`) — see `TOOLCHAIN.md`. This repo is
public-safe by construction: no book text, raws, or build outputs
are committed (`tools/check_no_local_paths.py` enforces it).
Own code is MIT; Project Aon material stays under its
personal-use license — download the raws yourself and keep
conversions local.
