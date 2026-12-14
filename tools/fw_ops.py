#!/usr/bin/env python3
"""Shared TRANSFORMATION ops for the Freeway Warrior enrich pipeline.

Stdlib only. Small pure helpers operating on knot text (or in-memory
``{sid: knot}`` tables) for recurring section-level edit shapes, with
per-book section-number parameters supplied by the calling script.
Each helper returns ``(new_text, changed)``-style results or appends
to a caller-owned ``errors`` list and raises nothing on anchor-count
mismatch -- it records a ``sect{sid} ... (want 1x)`` message, so the
caller aborts that section's remaining ops fail-loud.

Per-book ``bookXX/tools/enrich_p*.py`` scripts keep the per-book op
LIST (section-keyed patch dicts, pass markers, log lines) plus
bespoke mechanics (skill tests, shooting, water/Medi-kit sites,
weapon pickups) and import the shared op whose shape matches.

Conventions:
- ``str`` anchors require exactly 1 occurrence; ``regex`` anchors
  require exactly 1 match. Anything else appends an error and aborts
  that section's ops (earlier ops for that section are discarded
  with the knot).
- All helpers are stdlib-only and prose-free: match patterns use Ink
  code context, divert targets and TODO/P-marker comments.

Op families:
- ``apply_ops`` / ``explicit_split_pass`` / ``explicit_table_pass``:
  the section-keyed PATCHES-dict phase.
- ``sweep_meal_offers``: meal-after offer append (parameterised by the
  caller-supplied offer line).
- ``sweep_offer_before_combat``: offer insertion before combat calls.
- ``add_danger`` / ``danger_choice_re`` / ``danger_choice_line``:
  ``(Danger!)`` choice-label suffix.
- ``gate_first_ungated_choice``: prepend ``{cond}`` to the first
  ungated bold choice to a target.
- ``assert_single_inbound_scan``: file-scanning single-inbound guard.
- ``todo_counts`` / ``report_missing`` / ``require_chunks``: shared
  tail/head stanzas (TODO recount, missing-section WARN, chunk guard).

Per-book scripts bootstrap with::

    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    from fw_common import split_knots, read_text, write_text  # harness
    from fw_ops import apply_ops, ...                         # transforms
"""

import re

from pathlib import Path

from fw_common import DIVERT_RE, read_text, split_knots

# Fallback chunk files for callers without a book.json; per-book
# scripts must use book_paths().chunks (chunk shapes differ).
# Re-exported so per-book scripts share one static block.
try:
    from fw_common import DEFAULT_CHUNKS as CHUNKS
except ImportError:  # pragma: no cover - very old fw_common
    CHUNKS = [
        "sections_001_120.ink",
        "sections_121_240.ink",
        "sections_241_350.ink",
    ]

# ---------------------------------------------------------------------------
# Family 1: explicit PATCHES-dict phase (str/regex exact-once ops).
# ---------------------------------------------------------------------------

#: ``style`` selecting the ``pattern ... (want 1x)`` message wording.
STYLE_PATTERN = "pattern"
#: ``style`` selecting the short ``str found`` message wording.
STYLE_SHORT = "short"
#: ``style`` selecting the debug wording (anchor preview).
STYLE_DEBUG = "debug"


def _nth_replace_str(text, needle, repl, occ):
    """Replace the occ-th (1-based) occurrence of needle, or None."""
    pos = -1
    for _ in range(occ):
        pos = text.find(needle, pos + 1)
        if pos < 0:
            return None
    return text[:pos] + repl + text[pos + len(needle):]


def apply_ops(knot, ops, sid, errors, style=STYLE_PATTERN, flags=0):
    """Apply ``[(kind, old, new)]`` exact-once ops to one knot.

    Args:
        knot: original knot text.
        ops: list of ``("str", old, new)`` / ``("regex", pattern, repl)``.
            An optional 4th element ``occurrence`` (int >= 1, default 1)
            selects the nth occurrence instead of requiring exactly one
            (per-occurrence handling, B1 r12 deferred Dec 11 closed:
            opt-in only, 3-tuples keep legacy exact-once behaviour and
            error wording byte-identical).
        sid: section number (for error messages only).
        errors: list to append legacy ``sect{sid} ... (want 1x)`` notes to.
        style: ``"pattern"`` (``str pattern found``), ``"short"`` (``str found``) or ``"debug"`` .
        flags: extra ``re`` flags for the regex branch (e.g.
            pass ``re.M``; default 0 preserves the other passes).

    Returns:
        The patched knot, or None when an op missed (error appended;
        caller must discard the knot -- legacy ``break`` semantics).
    """
    for idx, op in enumerate(ops):
        kind, old, new = op[0], op[1], op[2]
        occ = op[3] if len(op) > 3 else 1
        if kind == "str":
            if occ != 1:
                replaced = _nth_replace_str(knot, old, new, occ) if occ >= 1 else None
                if replaced is None:
                    errors.append(
                        f"sect{sid} op{idx}: str occurrence {occ} not found (want >={occ}x)"
                    )
                    return None
                knot = replaced
                continue
            n = knot.count(old)
            if n != 1:
                if style == STYLE_DEBUG:
                    errors.append(
                        f"sect{sid} op{idx}: str {n}x want 1x :: {old[:60]!r}"
                    )
                elif style == STYLE_SHORT:
                    errors.append(
                        f"sect{sid} op{idx}: str found {n}x (want 1x)"
                    )
                else:
                    errors.append(
                        f"sect{sid} op{idx}: str pattern found {n}x (want 1x)"
                    )
                return None
            knot = knot.replace(old, new, 1)
        else:
            if occ != 1:
                matches = list(re.finditer(old, knot, flags)) if flags else list(re.finditer(old, knot))
                if occ < 1 or len(matches) < occ:
                    errors.append(
                        f"sect{sid} op{idx}: regex occurrence {occ} not found (want >={occ}x)"
                    )
                    return None
                m = matches[occ - 1]
                knot = knot[:m.start()] + m.expand(new) + knot[m.end():]
                continue
            found = re.findall(old, knot, flags) if flags else re.findall(old, knot)
            if len(found) != 1:
                if style == STYLE_DEBUG:
                    errors.append(
                        f"sect{sid} op{idx}: regex {len(found)}x want 1x"
                    )
                else:
                    errors.append(
                        f"sect{sid} op{idx}: regex found {len(found)}x (want 1x)"
                    )
                return None
            if flags:
                knot = re.sub(old, new, knot, count=1, flags=flags)
            else:
                knot = re.sub(old, new, knot, count=1)
    return knot


def apply_patch_dict(knots, patches, marker, errors, style=STYLE_PATTERN,
                     flags=0, no_marker_msg="sect{sid}: patched but no marker"):
    """Apply a ``{sid: ops}`` table to in-memory ``{sid: knot}``.

    Skips knots already containing ``marker`` (idempotence) and knots
    absent from this chunk. Verifies the marker is present after patching
    (``no_marker_msg`` is a format string taking ``{sid}``).

    Returns:
        ``(patched, skipped)`` section lists.
    """
    patched, skipped = [], []
    for sid, ops in patches.items():
        if sid not in knots:
            continue  # section lives in another chunk
        knot = knots[sid]
        if marker in knot:
            skipped.append(sid)
            continue
        newk = apply_ops(knot, ops, sid, errors, style=style, flags=flags)
        if newk is None:
            continue
        if marker not in newk:
            errors.append(no_marker_msg.format(sid=sid))
            continue
        knots[sid] = newk
        patched.append(sid)
    return patched, skipped


def require_chunks(full_dir, chunks, hint):
    """Return False (after printing the legacy ERROR) when a chunk is missing."""
    import sys

    for fname in chunks:
        p = Path(full_dir) / fname
        if not p.exists():
            print(f"ERROR: missing {p} ({hint})", file=sys.stderr)
            return False
    return True


def explicit_split_pass(full_dir, chunks, patches, marker, errors,
                        style=STYLE_PATTERN, flags=0, no_marker_msg="",
                        draft_hint="run draft first"):
    """Phase-A loop for split_knots read/write passes (p2/p3/p4/p5 shape).

    Reads each chunk, applies ``patches`` via :func:`apply_patch_dict`,
    atomically rewrites dirty chunks. Returns ``(patched, skipped)`` or
    ``None`` when a chunk file is missing (legacy early ``return 1``).
    """
    from fw_common import read_text as _read, write_text as _write

    if not require_chunks(full_dir, chunks, draft_hint):
        return None
    patched_all, skipped_all = [], []
    for fname in chunks:
        text = _read(str(Path(full_dir) / fname))
        head, spans = split_knots(text)
        knots = {sid: text[s:e] for sid, s, e in spans}
        patched, skipped = apply_patch_dict(
            knots, patches, marker, errors, style=style, flags=flags,
            no_marker_msg=no_marker_msg,
        )
        patched_all.extend(patched)
        skipped_all.extend(skipped)
        if patched:
            out = [head]
            for sid, _s, _e in spans:
                out.append(knots[sid])
            _write(Path(full_dir) / fname, "".join(out))
    return patched_all, skipped_all


def explicit_table_pass(data, chunks, patches, marker, errors,
                        style=STYLE_PATTERN, flags=0, no_marker_msg="",
                        save=None):
    """Phase-A loop for load_knot_tables passes (p6/p7 shape).

    ``data`` is the ``{fname: (head, spans, knots)}`` mapping; ``save``
    is ``save_knot_table``-compatible ``save(fname, head, spans, knots)``.
    Returns ``(patched, skipped)``.
    """
    patched_all, skipped_all = [], []
    for fname in chunks:
        head, spans, knots = data[fname]
        patched, skipped = apply_patch_dict(
            knots, patches, marker, errors, style=style, flags=flags,
            no_marker_msg=no_marker_msg,
        )
        patched_all.extend(patched)
        skipped_all.extend(skipped)
        if patched and save is not None:
            save(fname, head, spans, knots)
    return patched_all, skipped_all


# ---------------------------------------------------------------------------
# Shared tail/head stanzas.
# ---------------------------------------------------------------------------

#: ``// TODO(<cat>)`` recount pattern (byte-identical in every pass).
TODO_RE = re.compile(r"//\s*TODO\(([^)]+)\)")


def todo_counts(full_dir, chunks):
    """Return ``{category: n}`` TODO counts over chunk files."""
    counts = {}
    for fname in chunks:
        for m in TODO_RE.finditer(read_text(str(Path(full_dir) / fname))):
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return counts


def report_missing(patches, seen, errors):
    """Print the legacy missing-section WARN; return the missing list."""
    missing = sorted(set(patches) - set(seen))
    if missing and not errors:
        print(f"WARN: sections not in draft: {missing}")
    return missing


# ---------------------------------------------------------------------------
# Legacy single-inbound file scan .
# ---------------------------------------------------------------------------

def assert_single_inbound_scan(full_dir, chunks, target, expect_src, errors):
    """Fail-loud guard: ``target`` must be reached only from ``expect_src``.

    Legacy behaviour (byte-identical message): re-reads chunk files, scans
    knots in chunk order, collects source sids whose divert set contains
    ``target`` (the fw_common map form is preferred where available).
    """
    srcs = []
    for fname in chunks:
        text = read_text(str(Path(full_dir) / fname))
        _, spans = split_knots(text)
        for sid, s, e in spans:
            knot = text[s:e]
            if f"-> sect{target}" not in knot:
                continue
            divs = [int(m.group(1)) for m in DIVERT_RE.finditer(knot)]
            if target in divs:
                srcs.append(sid)
    if srcs != [expect_src]:
        errors.append(
            f"sect{target} single-inbound want [{expect_src}] got {sorted(srcs)}"
        )


# ---------------------------------------------------------------------------
# Family 2: meal-after offer append (generic sweep).
# ---------------------------------------------------------------------------

#: ``require_meal`` + dead-guard block (byte-identical anchor in every book).
MEAL_BLOCK_RE = re.compile(
    r"~ require_meal\(\)\n~ check_death\(\)\n\{fw_dead:\n    -> game_over\n\}"
)


def add_meal_offer(knot, marker_comment="// P6: offer meal after meal",
                   offer_line="-> offer_meal ->"):
    """Append an offer after the ``require_meal`` dead-guard block.

    Returns:
        ``(new_knot, changed)``; unchanged when the knot already carries
        ``offer_line`` or has no meal block (caller decides skips).
    """
    if offer_line in knot:
        return knot, False
    m = MEAL_BLOCK_RE.search(knot)
    if not m:
        return knot, False
    old_block = m.group(0)
    new_block = old_block + "\n" + marker_comment + "\n" + offer_line
    return knot.replace(old_block, new_block, 1), True


def sweep_meal_offers(knots, spans, exclude=(),
                      marker_comment="// P6: offer meal after meal",
                      offer_line="-> offer_meal ->"):
    """Generic meal-after sweep over one chunk's knot table (mutates ``knots``).

    For every section not in ``exclude`` that has a ``require_meal`` block
    but no ``offer_line`` yet, append the offer. Returns changed sids.
    """
    changed = []
    for sid, _s, _e in spans:
        if sid in exclude:
            continue
        knot = knots[sid]
        if "~ require_meal(" not in knot:
            continue
        newk, did = add_meal_offer(knot, marker_comment, offer_line)
        if did:
            knots[sid] = newk
            changed.append(sid)
    return changed


# ---------------------------------------------------------------------------
# Family 4: offer before every combat call (caller-supplied offer line).
# ---------------------------------------------------------------------------

def sweep_offer_before_combat(knots, spans, offer_line,
                             marker_comment, verbs, exclude=()):
    """Insert ``offer_line`` before every combat-call ``verb`` occurrence.

    Skips knots already carrying ``offer_line``. Adds ``marker_comment``
    above the first inserted offer (idempotence + audit). Mutates
    ``knots``; returns patched sids.

    ``offer_line`` is the full divert line (e.g. ``"-> offer_item ->"``);
    ``verbs`` are call suffixes (e.g. ``"combat("``) matched with
    the ``"-> "`` divert prefix.
    """
    patched = []
    for sid, _s, _e in spans:
        if sid in exclude:
            continue
        knot = knots[sid]
        if not any(("-> " + v) in knot for v in verbs):
            continue
        if offer_line in knot:
            continue
        newk = knot
        for variant in verbs:
            newk = newk.replace("-> " + variant,
                               offer_line + "\n-> " + variant)
        if newk != knot:
            newk = newk.replace(offer_line, marker_comment + "\n" + offer_line, 1)
            knots[sid] = newk
            patched.append(sid)
    return patched


# ---------------------------------------------------------------------------
# Family 5: (Danger!) choice-label suffix.
# ---------------------------------------------------------------------------

#: Generic danger tag (not book prose).
DANGER_TAG = "(Danger!)"


def add_danger(label, danger=DANGER_TAG):
    """Append ``' (Danger!).'`` preserving the 85-char cap (generic)."""
    if danger in label:
        return label
    base = label.strip()
    if base.endswith("."):
        base = base[:-1].rstrip()
    suffix = " (Danger!)."
    if len(base) + len(suffix) > 85:
        max_base = 85 - len(suffix)
        cut = base[:max_base]
        sp = cut.rfind(" ")
        if sp >= 20:
            cut = cut[:sp]
        cut = cut.rstrip(",;:")
        base = cut
    return base + suffix


def danger_choice_re(target, indented=False):
    """Bold ``+ [Label] **Label** -> sect<target>`` choice pattern.

    ``indented`` allows leading whitespace ; otherwise
    the line must start at column 0 .
    """
    prefix = r"^(\s*\+ (?:\{[^{}]*\} )?)" if indented else r"^(\+ (?:\{[^{}]*\} )?)"
    return re.compile(
        prefix + r"\[([^\]]+)\] \*\*([^*]+)\*\*(?:<br>)? -> sect" + str(target) + r"[ \t]*$",
        re.M,
    )


def danger_choice_line(prefix, label, target):
    """Rebuild a danger-suffixed choice line (``[L] **L**<br> -> sectT``)."""
    return f"{prefix}[{label}] **{label}**<br> -> sect{target}"


# ---------------------------------------------------------------------------
# Family 6: ungated-choice gating .
# ---------------------------------------------------------------------------

def ungated_bold_choice_re(target):
    """Ungated P8-bold ``+ [..] **..**<br> -> sect<target>`` line pattern."""
    return re.compile(
        r"^\+ \[[^\]]+\] \*\*[^*]+\*\*(?:<br>)? -> sect" + str(target) + r"[ \t]*$",
        re.M,
    )


def gate_first_ungated_choice(knot, target, cond):
    """Prepend ``{cond}`` to the first ungated bold choice to ``target``.

    Returns:
        ``(knot, n)`` with ``n`` 0/1.
    """
    pat = ungated_bold_choice_re(target)
    m = pat.search(knot)
    if not m:
        return knot, 0
    old_line = m.group(0)
    new_line = old_line.replace("+ [", f"+ {{{cond}}} [", 1)
    return knot.replace(old_line, new_line, 1), 1
