# Book 4 — California Countdown

Freeway Warrior Book 4 (Project Aon code `04cc`, 350 sections),
ported to eenk/Ink. Status: shipped (Phases 1–4 complete) —
enrich passes implemented (TODOs 0), all 10 wired QA gates pass,
and the ship build produces gitignored artifacts under
`build/full/` for SD `/stories/freeway04/`: `book04_full.bin`
(569808 bytes), `book04_full.media` (735714 bytes, 34 entries),
`book04_full.eenk` (632397 bytes), plus `.ink`/`.json` (see
decisions (i)/(j)/(k)/(l)/(m)).

Character creation offers a new hero or a veteran hero
(manual re-entry of the final Book 3 chart plus +4 Survival
Skill points by the owner symmetry ruling — see decisions
(c)). The Book 4 new-hero starting list (decisions (b)) is
Solar Torch, HE Grenade, Binoculars, Compass, CB Radio,
Rope, Three Meals, Flexible Saw, Signal Flare — Signal
Flare is back in versus Book 3 and Box of Matches is out
of the fresh picker (both stay live in play); item codes
1–17 are unchanged.

- `book.json` — build/QA configuration (data only, committed)
- `rules.ink` — Book 4 item LISTs (series codes 1–17 carried
  verbatim from Book 3), Backpack counter, the new/veteran
  character wizard, the victory chart items, and the series
  give/take/skill tunnels (see decisions.log)
- `tools/enrich_p1.py`, `tools/enrich_p2.py` — implemented enrich
  passes (TODOs 0; see decisions (e)/(f)/(h)/(i)/(j)/(k))
- `tools/verdicts_p2.json` — per-section verdict store (348 rows)
- `qa_config.py` — measured pins + gate configuration (10 gates)
- `decisions.log` — rulings (a)–(m)
- `build.sh` — thin wrapper over `tools/build.py --book 04`

Build: `../download_books.sh --book 04` once, then
`python ../tools/build.py --book 04 --skip-qa` (compile check) or
without `--skip-qa` for the 10 wired QA gates. Ship build:
`python ../tools/build.py --book 04 --with-media --with-eenk`.
Outputs are local-only under `build/` (gitignored).
