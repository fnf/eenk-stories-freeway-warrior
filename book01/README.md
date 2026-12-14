# Book 1 — Highway Holocaust

Freeway Warrior Book 1 (Project Aon code `01hh`, 350 sections),
ported to eenk/Ink. Status: Phase 1 scaffold — the shared pipeline
drafts and compiles the book; the per-book enrich passes that code
skill tests, shooting, resources and pickups are Phase 2 work
(see `decisions.log` (g) for the TODO census and worklist).

- `book.json` — build/QA configuration (data only, committed)
- `rules.ink` — Book 1 item LISTs, Backpack counter, and the
  new-character wizard (stats, skill allocation, missile-weapon
  and starting Backpack picks; see decisions (e)/(f))
- `tools/enrich_p1.py`, `tools/enrich_p2.py` — Phase 1 stubs
  (TODO census); real passes land in Phase 2
- `qa_config.py` — measured Phase 1 pins + gate configuration
- `decisions.log` — rulings (a)–(h)
- `build.sh` — thin wrapper over `tools/build.py --book 01`

Build: `../download_books.sh --book 01` once, then
`python ../tools/build.py --book 01 --skip-qa` (compile check) or
without `--skip-qa` for the wired QA gates. Outputs are local-only
under `build/` (gitignored).
