# Book 1 — Highway Holocaust

Freeway Warrior Book 1 (Project Aon code `01hh`, 350 sections),
ported to eenk/Ink. Status: shipped (Phases 0–4 complete, plus a
post-ship review rounds — see decisions (y)/(ah)) — enrich passes
implemented (TODOs 0), all 10 wired QA gates pass, and the ship
build produces gitignored artifacts under `build/full/` for
SD `/stories/freeway01/`: `book01_full.bin` (462304 bytes),
`book01_full.media` (701218 bytes, 34 entries), `book01_full.eenk`
(389631 bytes), plus `.ink`/`.json` (see decisions (v)/(y)/(z)/(aa)/(af)/(ag)/(ah)).

- `book.json` — build/QA configuration (data only, committed)
- `rules.ink` — Book 1 item LISTs, Backpack counter, and the
  new-character wizard (stats, skill allocation, missile-weapon
  and starting Backpack picks; see decisions (e)/(f))
- `tools/enrich_p1.py`, `tools/enrich_p2.py` — implemented enrich
  passes (TODOs 0; see decisions (q)/(t))
- `qa_config.py` — measured pins + gate configuration (10 gates)
- `decisions.log` — rulings (a)–(ah)
- `build.sh` — thin wrapper over `tools/build.py --book 01`

Build: `../download_books.sh --book 01` once, then
`python ../tools/build.py --book 01 --skip-qa` (compile check) or
without `--skip-qa` for the 10 wired QA gates. Ship build:
`python ../tools/build.py --book 01 --with-media --with-eenk`.
Outputs are local-only under `build/` (gitignored).
