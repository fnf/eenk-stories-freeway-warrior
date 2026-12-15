# Contributing

## Single-repo rules

- This is the one public-safe repo — no private/public pair, no sync
  scripts. Whatever is committed here may become public, permanently.
- Commit authorship (GitHub name/email) is the maintainer's public
  identity and is fine. File *contents* must never contain absolute
  local paths, drive-letter paths, or other machine-specific
  details. Run `tools/check_no_local_paths.py` (or install its hook —
  see `TOOLCHAIN.md`) before committing; bare usernames are only
  caught when you pass your own as a local `--forbid` value (the
  literal itself is never committed).
- Local configuration goes in environment variables only
  (`INKLECATE`, `INKCPP_CL`, `PYTHON`, `FREEWAY_MATERIALS`,
  `SOURCE_DATE_EPOCH`). No in-repo symlinks to local directories.

## Never commit

- Book text, prose drafts, or QA output quoting prose
- Raw materials (EPUB/PDF/XHTML) or a `Materials` directory (downloaded
  locally via `download_books.sh`; gitignored, never committed)
- Build outputs (`.bin`, `.eenk`, `.media`, story `.json`) — they contain book text

`.gitignore` enforces this. `bookNN/book.json` and
`bookNN/tools/verdicts_p2.json` (data only, no prose) and the root
`eenk-converter.json` **are** committed.

## Engine changes

Change the shared engine only for mechanics every book needs, then
re-run all books' build/QA. Per-book rules live in `bookNN/rules.ink`.

## QA gate (once a book is wired)

No handoff until every gate wired in `bookNN/book.json` passes
(currently 10 gates per book, including `qa_full`, `qa_fuzz`,
combat Monte Carlo, the state BFS and the Ink harness). Keep book
text out of logs and test output (section numbers and counts only).
