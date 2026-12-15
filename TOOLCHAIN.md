# Freeway Warrior eenk port — toolchain

Playable, full-auto Ink ports of Joe Dever's *Freeway Warrior*
gamebooks (Project Aon) for the custom **eenk** firmware on the
USB-locked Xteink X4. Books are converted locally from Project Aon
XHTML raws (personal use only — never commit raws or book text; see
`book01/decisions.log` (a)).

## Local configuration (environment variables only)

Tracked file contents never contain local paths. Set locally:

- `INKLECATE` — path to `inklecate_win.exe` (eenky ships it
  under `resources/ink/` — 0.2.8 in the final review round;
  see your local eenky install)
- `INKCPP_CL` — path to `inkcpp_cl.exe` (eenky `resources/ink/win/`)
- `PYTHON` — interpreter for the thin `build.sh`/`download_books.sh`
  wrappers (subprocesses always use the running interpreter)
- `FREEWAY_MATERIALS` — directory holding downloaded raws
  (default: gitignored `./Materials/` in this repo)
- `SOURCE_DATE_EPOCH` — deterministic header/ZIP timestamps
  (defaults to the HEAD commit time when unset)

Install the public-safety hook once: `python tools/check_no_local_paths.py --install-hook`.

## Downloading books

```sh
./download_books.sh            # all 4 books (XHTML zip + cover)
./download_books.sh --book 01  # one book
./download_books.sh 1 2        # range
./download_books.sh --covers-only
```

Project Aon series segment `fw`, codes `01hh` `02smr` `03toz` `04cc`.
There is no EPUB or PDF edition. Each book's front cover is fetched
from gamebooks.org (American fronts first) — the XHTML zips carry
no cover, and a missing raster cover breaks eenky packing, so the
cover download is mandatory for shipping builds. Interior art is
never used as a cover.

## Building

```sh
python tools/build.py --book 01                  # full pipeline + QA
python tools/build.py --book 01 --skip-qa        # draft/enrich/compile only
./book01/build.sh --skip-qa                      # same, via wrapper
python tools/build.py --book 01 --with-media     # + .media sidecar (needs Pillow)
python tools/build.py --book 01 --with-eenk      # + .eenk ZIP (.bin + .media)
```

Pipeline per book (from `bookNN/book.json`): `gen_crt → ingest →
draft → enrich_p1 → enrich_p2 → fix_bold_cond → compile → qa`.
Builds are fail-fast. Plain builds need both Ink compilers (the QA
harness lane replays the binary); media packing runs only after QA
passes, with the 3,375,000-byte `.bin` size gate enforced before
packing. Outputs land in `bookNN/build/full/` (gitignored):
`bookNN_full.{ink,json,bin,media,eenk}`. The `.eenk` ZIP holds
`bookNN_full.bin` + `.media` for SD `/stories/freewayNN/`.

Packaging replicates eenky headless: 128-byte `eenk` header
(title/author/timestamp/flags/font) plus an `ENKM` sidecar of
1-bit Floyd–Steinberg image blobs keyed by FNV-1a-32 hashes.
Inline art fits inside 440×760, covers cover-fit 480×800,
thumbnails 152×152. Determinism: `SOURCE_DATE_EPOCH` pins the
header and ZIP times; verify with a double build after any
shared-engine change (`engine/toolkit.ink`, `engine/crt.ink`,
shared `tools/`), then re-run every book's QA.

## Layout

- `engine/crt.ink` — generated Close Combat Results Table
  (`tools/gen_crt.py`; never hand-edit)
- `engine/toolkit.ink` — shared state, RNG, combat tunnel,
  meal/water/Medi-kit and ammo helpers, skill/Stealth helpers
- `bookNN/rules.ink` — that book's item LISTs, counted-item
  capacity helpers, and the `new_character` wizard
- `bookNN/tools/enrich_p*.py` — per-book coding passes over the
  draft chunks (TODO taxonomy is the contract; counted replaces
  fail loud; idempotent by marker keying)
- `bookNN/book.json` — per-book data config (committed with
  `bookNN/tools/verdicts_p2.json`; the root `eenk-converter.json`
  is likewise committed)
- `bookNN/decisions.log` — append-only rulings; `bookNN/qa_config.py`
  — QA pins (exact-match FAIL pins; ALLOW growth needs a
  decisions entry)

Include order in the main file only: `engine/crt.ink →
engine/toolkit.ink → bookNN/rules.ink →` section chunks. One combat
tunnel per series; every caller-set combat global is cleared on
every return exit. Each item id lives in exactly one LIST;
stackables (Meals, water drinks, Medi-kit units, ammo per calibre)
are separate counted VARs counted once in capacity helpers.

## Presentation rules (series hard rules)

Section numbers are never printed. Everything that is not book
prose prints bold (line-start `**` is guarded by
`tools/fix_bold_cond.py` after every draft/enrich regeneration).
Choices are the core action, ≤85 chars, ≤8 visible in a looping
gather. The ≤8 rule is also asserted at runtime by
`qa_ink_harness` on every PLAY prompt: static audits cannot see
weave accumulation across tunnels/stitches (choices wrapped in a
conditional block do not pause the weave and fall through to the
next gather — the Book 1 wizard bug behind decisions (y)).
Source footnotes (`div#footnotes`) are captured by the draft as
display text in their section (excluded from the link graph and
choices); footnote mechanics are coded per decisions.log or
recorded as explicit deferrals. Every state change prints loudly with its post-change
value before any death check; refusals charge nothing. Boring RNT
rolls (pure range + turn-to, no stakes text) are silent, including
hand-coded skill-sum rolls (branch labels and pick line suppressed,
silent roll + conditional diverts only; Book 1 decisions.log (z));
skill-test tunnel rolls likewise report no pick/total (the tunnel
prints nothing; Book 1 decisions.log (aa));
interesting ones keep the prompt, the pick and loud losses.
`@autocheckpoint` in the header, zero manual checkpoints.
Knots over ~40 wrapped lines are paginated by the draft itself
(`// P1: split long` `[Continue.]` stitches, ≤1600 chars/page;
the `qa_full` readability gate is armed — an allow-list entry
needs a `decisions.log` ruling). Victory terminals print the
final Action Chart (`fw_victory_chart` in the engine plus the
per-book `fw_chart_items` tunnel every `bookNN/rules.ink` must
define) so a veteran character can be re-entered by hand in the
next book.

## QA gates

`bookNN/book.json` wires the gates; **no book is done until every
wired gate passes**. QA is stdlib-only and never prints prose
(counts/section numbers only), exit 0 pass / 1 violation / 2 usage.

Wired (Phase 1): `qa_full` (structure, diverts, RNT partitions
scoped to roll-controlled blocks, bold phantom, choice-label
audit incl. stitch-target choices, directed/gated-choice and
ordered-cost asserts from qa_config, image census,
`inkVersion` 21 pin, CRT hash),
`qa_fuzz` (random walks + static RNT 0–9 enumeration),
`qa_montecarlo` (combat simulation from `engine/crt.ink`),
`qa_exploit_cycles` (same-visit free re-roll census),
`qa_gaps` / `qa_signals` (signal-vs-code censuses with
stale-allow exact-match FAIL; tunnel tokens live in each
gate's CODE_RE and must name this series' tunnels),
`qa_unvisited` (exact orphan set), `qa_detail` (per-knot numbers).

Wired (Phase 3): `qa_state_bfs` (path-sensitive may-reach BFS over
the Freeway ledger with the Phase 2 tunnels modelled, combat-
derived vars as widened intervals, stale `state_bfs_allow`
FAIL; strict via qa_config) and `qa_ink_harness` (drives the
real compiled runtime with ledger tracker, tunnel boundary
probes, snapshot/restore and the ≤8-visible-choices assert;
needs `inkcpp_cl`). See `book01/decisions.log` (v)/(y).

## eenky converter manifest

`eenk-converter.json` at the repo root is how eenky builds a book:
it downloads only the manifest `downloads[]` (XHTML zip extraction
plus the per-book cover) into a materials dir, then runs
`tools/build.py --book {item.id} --skip-compile --skip-qa` with
`FREEWAY_MATERIALS` set, and packs the produced `outputInk` itself.
eenky never runs the downloader. `lastUpdateTime` per item is the
committer time of the newest commit touching that book's
output-determining files (per-book substantive files plus shared
engine/tools); maintain it with
`python tools/update_last_update_times.py` (commit the book change
first, then a converter-only follow-up; `--check` must be clean).
Never copy a neighbouring book's timestamp.
