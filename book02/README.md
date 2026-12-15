# Book 2 — Slaughter Mountain Run

Freeway Warrior Book 2 (Project Aon code `02smr`, 350 sections),
ported to eenk/Ink. Status: shipped (Phases 1–4 complete) —
enrich passes implemented (TODOs 0), all 10 wired QA gates pass,
and the ship build produces gitignored artifacts under
`build/full/` for SD `/stories/freeway02/`: `book02_full.bin`
(540784 bytes), `book02_full.media` (715356 bytes, 33 entries),
`book02_full.eenk` (633566 bytes), plus `.ink`/`.json` (see
decisions (g)/(h)/(i)/(j)/(k)/(l)/(m)/(n)).

Character creation offers a new hero or a veteran hero (manual
re-entry of the final Book 1 chart, no restock — see decisions
(c)). Book 2 adds seven Backpack LIST items found in play
(codes 11–14 in decisions (f), 15–16 in the review round
(i), 17 in review round 2 (j)); they have no veteran toggle.

- `book.json` — build/QA configuration (data only, committed)
- `rules.ink` — Book 2 item LISTs (incl. codes 11–17), Backpack
  counter, the new/veteran character wizard, the victory chart
  items, and the give/take/skill tunnels (see decisions.log)
- `tools/enrich_p1.py`, `tools/enrich_p2.py` — implemented enrich
  passes (TODOs 0; see decisions (e)/(f)/(g))
- `tools/verdicts_p2.json` — per-section verdict store
- `qa_config.py` — measured pins + gate configuration (10 gates)
- `decisions.log` — rulings (a)–(n)
- `build.sh` — thin wrapper over `tools/build.py --book 02`

Build: `../download_books.sh --book 02` once, then
`python ../tools/build.py --book 02 --skip-qa` (compile check) or
without `--skip-qa` for the 10 wired QA gates. Ship build:
`python ../tools/build.py --book 02 --with-media --with-eenk`.
Outputs are local-only under `build/` (gitignored).
