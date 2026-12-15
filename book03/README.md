# Book 3 — The Omega Zone

Freeway Warrior Book 3 (Project Aon code `03toz`, 350 sections),
ported to eenk/Ink. Status: shipped (Phases 1–4 complete) —
enrich passes implemented (TODOs 0), all 10 wired QA gates pass,
and the ship build produces gitignored artifacts under
`build/full/` for SD `/stories/freeway03/`: `book03_full.bin`
(564512 bytes), `book03_full.media` (741418 bytes, 35 entries),
`book03_full.eenk` (620655 bytes), plus `.ink`/`.json` (see
decisions (g)/(h), review rounds (i)/(j)/(k)/(l)/(m)).

Character creation offers a new hero or a veteran hero (manual
re-entry of the final Book 2 chart, no restock — see decisions
(c)). The Book 3 new-hero starting list (decisions (b)) is Solar Torch,
HE Grenade, Binoculars, Compass, CB Radio, Rope, Three Meals,
Flexible Saw, Box of Matches — Signal Flare is swapped out
versus Book 2 (it still appears in play) and Box of Matches is
swapped in; item codes 1–17 are unchanged.

- `book.json` — build/QA configuration (data only, committed)
- `rules.ink` — Book 3 item LISTs (series codes 1–17 carried
  verbatim from Book 2), Backpack counter, the new/veteran
  character wizard, the victory chart items, and the series
  give/take/skill tunnels (see decisions.log)
- `tools/enrich_p1.py`, `tools/enrich_p2.py` — implemented enrich
  passes (TODOs 0; see decisions (e)/(f)/(g))
- `tools/verdicts_p2.json` — per-section verdict store (362 rows)
- `qa_config.py` — measured pins + gate configuration (10 gates)
- `decisions.log` — rulings (a)–(m)
- `build.sh` — thin wrapper over `tools/build.py --book 03`

Build: `../download_books.sh --book 03` once, then
`python ../tools/build.py --book 03 --skip-qa` (compile check) or
without `--skip-qa` for the 10 wired QA gates. Ship build:
`python ../tools/build.py --book 03 --with-media --with-eenk`.
Outputs are local-only under `build/` (gitignored).
