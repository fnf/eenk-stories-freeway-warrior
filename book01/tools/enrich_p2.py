#!/usr/bin/env python3
"""Phase 1 scaffold for Book 1 content enrichment (enrich_p2).

Original code only. The full content passes (item/weapon/ammo
pickups and uses, instructed Meal/Water/Medi-kit sites, skill-test
and shooting coding, leftover navigation gates) are Phase 2 work,
written fresh for this book's mechanics and wired in here in
pipeline order (see decisions.log (g)). Until then this pass is an
honest stub: it loads the draft chunks, censuses the remaining
draft TODO classes (counts and section numbers only, no prose),
writes the chunks back unchanged, and exits 0 so the Phase 1
pipeline can prove the compile step end-to-end. QA still fails on
any remaining TODO, by design, until the real passes land.

Idempotent by construction (no edits). Re-runnable after draft
--force regenerates the chunks. Run from the repo root with no
args, as ``python book01/tools/enrich_p2.py`` (build.py step).
"""
import collections
import re
import sys
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from fw_common import book_paths, load_chunks, split_knots  # noqa: E402

BP = book_paths(BOOK_DIR)
FULL = BP.full
CHUNKS = BP.chunks

TODO_RE = re.compile(r"// TODO\(([^)]+)\)")


def todo_census(data):
    """Return {todo_class: [section numbers]} over all chunks (no prose)."""
    census = collections.defaultdict(list)
    for fname in CHUNKS:
        _head, spans = split_knots(data[fname])
        for sid, s, e in spans:
            for m in TODO_RE.finditer(data[fname][s:e]):
                census[m.group(1)].append(sid)
    return census


def main():
    try:
        data = load_chunks(FULL, CHUNKS)
    except FileNotFoundError as exc:
        print("ERROR: missing chunk %s" % exc.filename, file=sys.stderr)
        return 1
    census = todo_census(data)
    total = sum(len(v) for v in census.values())
    print("enrich_p2 (scaffold stub): TODOs remaining=%d classes=%s"
          % (total, ",".join("%s=%d" % (k, len(census[k]))
                             for k in sorted(census)) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
