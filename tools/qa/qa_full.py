#!/usr/bin/env python3
"""Unified full-draft QA — structural only, NEVER prints prose.

Reads build/full/sections_*.ink + build/full/bookNN_full.json only.
Counts/section-numbers/regexes only. Exit 0 pass, 1 fail, 2 usage/env error.

FAIL (genuine violations, minus explicit per-book ALLOW):
  knots missing, unresolved diverts, orphans excl start/terminals,
  unreachable_bfs (BFS from sect1 excl start/terminals/orphan_allow),
  choice audit viol_many/dup/long/digits, evade_max,
  RNT partition, mech_untodoed, mech_nodigit (when scanned),
  danger/notice (config-listed death-leg/notice presence),
  readability over-limit (only when config readability_fail is true),
  expected combat/RNT counts/lists mismatch, final JSON inkVersion mismatch,
  final JSON missing (review round 2: formerly a silent SKIP/PASS),
  bold_phantom (bare ** at line start => Ink * flg-18 phantom choice),
  choice_newline (bold choice echo without trailing <br>),
  intro (main book_intro knot missing or start chain broken),
  todo (any TODO(..) remaining in sections_*.ink),
  image census/missing (media round: pinned marker/file counts when
  expected_image_* set; any referenced PNG absent beside the chunks).
  gated census (expected_gated_count pin when set).
INFO (never fails): terminals, fanout, continue, checkpoint missing,
  restore counts, readability stats, mech suppressed.
"""
import argparse
import collections
import hashlib
import json
import pathlib
import re
import statistics
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common


def main():
    ap = argparse.ArgumentParser(description="unified qa_full")
    _common.add_book_args(ap)
    ap.add_argument("--expect-combat-knots", type=int, default=None)
    ap.add_argument("--expect-combat-blocks", type=int, default=None)
    ap.add_argument("--expect-rnt-knots", type=int, default=None)
    ap.add_argument("--allow-mech", default=None,
                    help="comma-separated sect list overriding config mech_untodoed_allow")
    args = ap.parse_args()
    book_dir = _common.resolve_book_dir(args, __file__)
    cfg = _common.load_qa_config(book_dir)
    book = cfg.get("book", "?")
    full = book_dir / "build" / "full"

    KNOT_RE = _common.KNOT_RE
    DIVERT_RE = _common.DIVERT_RE
    CHOICE_RE = _common.CHOICE_RE
    _strip = _common.strip_ink_comment
    GAMEOVER_RE = re.compile(r"->\s*game_over")
    END_RE = re.compile(r"->\s*END\b")
    LABEL_DIGIT_RE = re.compile(cfg["label_digit_re"])
    TODO_RE = _common.TODO_RE
    CHECKPOINT_RE = re.compile(r"#\s*CHECKPOINT")
    COMBAT_CALL_RE = re.compile(cfg["combat_call_re"])
    RNT_RE = re.compile(r"roll_rnt\(\)")
    CAPPED_RE = re.compile(cfg["capped_re"])
    RNT_COND_RE = re.compile(r"roll\d*\s*(<=|>=|>|<|==)\s*(\d+)")
    _ROLL_BLOCK_COND_RE = re.compile(
        r"\b(?:roll\d*|fw_skill_test_total)\s*(<=|>=|>|<|==)\s*(\d+)")

    def _scoped_rnt(lines):
        # Partition inputs scoped to roll-controlled conditional
        # blocks only: outermost {...} groups carrying a comparison
        # on roll*/fw_skill_test_total. Non-roll gates in the same
        # knot (e.g. a medikit footnote gate or fw_dead entry block
        # before the roll block) contribute no divs/conds. Conds are
        # aggregated across roll-controlled groups (a roll-adjust
        # group with no divert still contributes its cond, as
        # before). Falls back to whole-knot divs/conds when no
        # roll-controlled group carries a sect divert (1-way cost
        # knots), preserving prior behaviour there.
        text = "\n".join(_strip(ln) for ln in lines)
        blocks = []
        depth = 0
        start = None
        instr = False
        for idx, ch in enumerate(text):
            if instr:
                if ch == '"':
                    instr = False
            elif ch == '"':
                instr = True
            elif ch == "{":
                if depth == 0:
                    start = idx
                depth += 1
            elif ch == "}":
                if depth > 0:
                    depth -= 1
                    if depth == 0 and start is not None:
                        blocks.append(text[start:idx + 1])
                        start = None
        divs = []
        conds = []
        for blk in blocks:
            bconds = _ROLL_BLOCK_COND_RE.findall(blk)
            if not bconds:
                continue
            conds.extend(bconds)
            divs.extend(int(m.group(1)) for m in DIVERT_RE.finditer(blk))
        if not divs:
            divs = [int(m.group(1)) for ln in lines
                    for m in DIVERT_RE.finditer(_strip(ln))]
            conds = RNT_COND_RE.findall(chr(10).join(lines))
        return divs, conds

    MECH_KW = re.compile(cfg["mech_kw_re"], re.IGNORECASE)
    MECH_CODE_RE = re.compile(cfg["mech_code_re"])
    DIGIT = re.compile(r"\d")

    DANGER_TAG = "(Danger!)"  # mirror of tools/fw_ops.py DANGER_TAG (qa/ stays import-light)
    fails = []

    def fail_tag(name, bad, detail=""):
        if bad:
            fails.append(name)
        return ("FAIL" if bad else "ok")

    knots, order = _common.load_knots(book_dir)
    print(f"BOOK {book} dir={book_dir.name}")
    _nsec = _common.book_section_count(book_dir, 350)
    missing = sorted(set(range(1, _nsec + 1)) - set(knots))
    print(f"KNOTS total={len(knots)} range={min(knots)}-{max(knots)} missing={missing[:20]}")
    print(f"GATE knots_missing {fail_tag('knots_missing', bool(missing))} count={len(missing)}")

    # Media round: inline illustration census. Markers are emitted by
    # draft.py (# IMAGE: illN.png / smallN.png at source position);
    # every referenced file must sit beside the chunks for
    # package_media/eenky to pack, and per-book pins lock the census
    # so a later draft/enrich change cannot silently drop art. The
    # census covers the section chunks PLUS the main file: the
    # Story-So-Far figures live in the main file (story_so_far knots
    # are not sect knots, so load_knots never sees them) and would
    # otherwise escape both the pin and the missing-file check.
    IMAGE_RE = re.compile(r"#\s*IMAGE:\s*(\S+)")
    image_paths = []
    for _lines in knots.values():
        for _ln in _lines:
            image_paths.extend(IMAGE_RE.findall(_ln))
    _main_for_images = full / ("book%s_full.ink" % book)
    try:
        _main_lines = _main_for_images.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        _main_lines = []
    for _ln in _main_lines:
        image_paths.extend(IMAGE_RE.findall(_ln))
    image_missing = sorted({p for p in image_paths if not (full / p).exists()})
    exp_im = cfg.get("expected_image_markers")
    exp_if = cfg.get("expected_image_files")
    image_bad = []
    if exp_im is not None and len(image_paths) != exp_im:
        image_bad.append(f"markers={len(image_paths)} != expected {exp_im}")
    if exp_if is not None and len(set(image_paths)) != exp_if:
        image_bad.append(f"files={len(set(image_paths))} != expected {exp_if}")
    print(f"IMAGE_CENSUS markers={len(image_paths)} unique_files={len(set(image_paths))} "
          f"missing={image_missing} expected_markers={exp_im} expected_files={exp_if}")
    print(f"GATE images_census {fail_tag('images_census', bool(image_bad))} {image_bad if image_bad else ''}".rstrip())
    print(f"GATE images_missing {fail_tag('images_missing', bool(image_missing))}")

    diverts_per = {}
    incoming = collections.Counter()
    all_divs = 0
    for sid, lines in knots.items():
        t = []
        for ln in lines:
            for m in DIVERT_RE.finditer(_strip(ln)):
                t.append(int(m.group(1)))
        diverts_per[sid] = t
        all_divs += len(t)
        for x in t:
            incoming[x] += 1
    unresolved = sorted([t for sid in diverts_per for t in diverts_per[sid] if t not in knots])
    print(f"DIVERTS total_sect_diverts={all_divs} distinct_edges={len(set((s, t) for s in diverts_per for t in diverts_per[s]))}")
    print(f"UNRESOLVED count={len(unresolved)} list={unresolved[:20]}")
    print(f"GATE unresolved {fail_tag('unresolved', bool(unresolved))}")

    terminals = sorted([s for s in knots if len(diverts_per[s]) == 0])
    print(f"TERMINALS count={len(terminals)} list={terminals}")
    for s in terminals:
        txt = "\n".join(knots[s])
        print(f"  term sect{s}: game_over={bool(GAMEOVER_RE.search(txt))} END={bool(END_RE.search(txt))}")
    # Review round 3: terminals are exempt from the orphan and
    # unreachable gates above, so pin the exact set - a mid-story
    # knot that loses its only divert would otherwise silently
    # become an exempt "terminal" and pass every gate.
    exp_term = cfg.get("expected_terminals")
    term_bad = []
    if exp_term is not None and terminals != list(exp_term):
        term_bad.append(f"terminals={terminals} != expected {list(exp_term)}")
    print(f"GATE terminals_exact {fail_tag('terminals_exact', bool(term_bad))} {term_bad if term_bad else ''}".rstrip())

    orphans = sorted([s for s in knots if incoming.get(s, 0) == 0])
    print(f"ORPHANS raw count={len(orphans)} list={orphans}")
    orphan_allow = set(cfg.get("orphan_allow", []))
    orphans_excl = [s for s in orphans if s not in (1,) + tuple(terminals) and s not in orphan_allow]
    print(f"ORPHANS excl start/death/terminal+allow{sorted(orphan_allow)}: {orphans_excl}")
    print(f"GATE orphans {fail_tag('orphans', bool(orphans_excl))}")

    # BFS reachability from sect1 over the same divert graph. The
    # indegree-0 orphans gate above cannot see a disconnected cluster
    # whose knots divert only to each other. GATE (29-book baseline
    # clean at introduction: unreachable=0 for every book).
    _seen = {1}
    _stack = [1]
    while _stack:
        _cur = _stack.pop()
        for _nxt in diverts_per.get(_cur, []):
            if _nxt in knots and _nxt not in _seen:
                _seen.add(_nxt)
                _stack.append(_nxt)
    unreachable = sorted(s for s in knots
                         if s not in _seen and s not in (1,) + tuple(terminals)
                         and s not in orphan_allow)
    print(f"BFS_UNREACHABLE count={len(unreachable)} list={unreachable[:40]}")
    print(f"GATE unreachable_bfs {fail_tag('unreachable_bfs', bool(unreachable))}")

    main_p = full / ("book%s_full.ink" % book)
    try:
        main_txt = main_p.read_text(encoding="utf-8")
    except FileNotFoundError:
        main_txt = ""
    _seg = (main_txt.split("=== book_intro ===", 1)[1].split("===", 1)[0]
            if "=== book_intro ===" in main_txt else "")
    _first = next((ln.strip() for ln in _seg.splitlines() if ln.strip()), "")
    title_ok = _first.startswith(chr(123) + chr(34) * 2 + chr(125) + "**")
    _tseg = (main_txt.split("=== story_so_far ===", 1)[1].split("===", 1)[0]
            if "=== story_so_far ===" in main_txt else "")
    _tfirst = next((ln.strip() for ln in _tseg.splitlines() if ln.strip()), "")
    tssf_head_ok = _tfirst.startswith(chr(123) + chr(34) * 2 + chr(125) + chr(42) * 2 + "The Story So Far" + chr(42) * 2)
    # Story So Far is entered by a straight divert from book_intro, never a
    # `+ [The Story So Far.]` choice the reader must press to see it.
    tssf_ok = ("=== story_so_far ===" in main_txt and "-> story_so_far" in _seg
               and "+ [The Story So Far.]" not in main_txt and "**The Story So Far**" in main_txt and tssf_head_ok)
    intro_ok = ("=== book_intro ===" in main_txt and "-> book_intro" in main_txt
                and "-> new_character ->" in main_txt and "-> sect1" in main_txt
                and "Begin your journey." in main_txt
                and "@autocheckpoint" in main_txt
                and tssf_ok and title_ok
                and "# CHECKPOINT" not in main_txt)
    print(f"INTRO book_intro in {main_p.name} (want True): {intro_ok} tssf={tssf_ok} title_bold={title_ok}")
    print(f"GATE intro {fail_tag('intro', not intro_ok)}")
    _GUARD = chr(123) + chr(34) * 2 + chr(125)
    _SECT_HEAD_RE = re.compile("^(" + re.escape(_GUARD) + ")?" + re.escape(chr(42) * 2) + r"Section (\d+)" + re.escape(chr(42) * 2) + "$")
    _DISP_RE = re.compile(r": COMBAT SKILL \d+ ENDURANCE \d+")
    _head_bad = []
    _disp_bad = []
    _sign_bad = []
    for _sid, _lines in knots.items():
        _found = []
        for _ln in _lines:
            _s = _strip(_ln).strip()
            _hm = _SECT_HEAD_RE.match(_s)
            if _hm:
                _found.append(int(_hm.group(2)))
            if _DISP_RE.search(_s) and not (_s.startswith(_GUARD + chr(42) * 2) or _s.startswith(chr(42) * 2)):
                _disp_bad.append(_sid)
            if _s.startswith("Signpost:"):
                _sign_bad.append(_sid)
        if _found:  # printed "Section N" heading: section numbers are internal addressing, NEVER printed
            _head_bad.append(_sid)
    print(f"HEADINGS sect_printed={sorted(set(_head_bad))} combat_disp_plain={sorted(set(_disp_bad))} signpost_plain={sorted(set(_sign_bad))} (want [] [] [])")
    print(f"GATE headings {fail_tag('headings', bool(_head_bad or _disp_bad or _sign_bad))}")
    _CONT_PAGE_RE = re.compile(r"^\+ \[Continue\.] \*\*Continue\.\*\*(<br>)? -> (?:cont\d+|story_so_far_\d+)$")
    _cont_bad = []
    for _sid, _lines in knots.items():
        for _ln in _lines:
            _cm = _CONT_PAGE_RE.match(_strip(_ln).strip())
            if _cm and not _cm.group(1):
                _cont_bad.append(_sid)
    for _ln in main_txt.splitlines():
        _cm = _CONT_PAGE_RE.match(_strip(_ln).strip())
        if _cm and not _cm.group(1):
            _cont_bad.append("main")
    print(f"CONTINUE paging_no_br={sorted(set(_cont_bad), key=str)} (want [])")
    print(f"GATE continue_newline {fail_tag('continue_newline', bool(_cont_bad))}")

    # CHOICE_NEWLINE gate: every bold-echo choice (`+ [Label] **Label**`)
    # must carry the trailing <br> that ends its echoed line on eenk;
    # without it the chosen choice glues onto the next paragraph.
    _CHOICE_ECHO_RE = re.compile(r"^\s*\+ (?:\{[^{}]*\} )?\[[^\]]*\] \*\*[^*]+\*\*(<br>)?(?:\s|$)")
    _choice_bad = []
    _choice_total = 0
    _choice_sources = [(f"sect{_sid}", _lines) for _sid, _lines in knots.items()]
    _choice_sources.append(("main", main_txt.splitlines()))
    for _extra, _tag in ((book_dir.parent / "engine" / "toolkit.ink", "toolkit"), (book_dir / "rules.ink", "rules")):
        try:
            _choice_sources.append((_tag, _extra.read_text(encoding="utf-8").splitlines()))
        except FileNotFoundError:
            pass
    for _origin, _lines in _choice_sources:
        for _li, _ln in enumerate(_lines):
            _em = _CHOICE_ECHO_RE.match(_strip(_ln))
            if _em:
                _choice_total += 1
                if not _em.group(1):
                    _choice_bad.append(_origin)
    _CHOICE_ML_RE = re.compile(r"^\s*\+ (?:\{[^{}]*\} )?\[[^\]]*\]\s*$")
    _CHOICE_ML_ECHO_RE = re.compile(r"\*\*[^*]+\*\*<br>")
    for _origin, _lines in _choice_sources:
        for _li, _ln in enumerate(_lines):
            if _CHOICE_ML_RE.match(_strip(_ln)):
                _choice_total += 1
                _next = _strip(_lines[_li + 1]) if _li + 1 < len(_lines) else ""
                if not _CHOICE_ML_ECHO_RE.search(_next):
                    _choice_bad.append(_origin)
    print(f"CHOICE_NEWLINE choices={_choice_total} no_br={sorted(set(_choice_bad), key=str)} (want [])")
    print(f"GATE choice_newline {fail_tag('choice_newline', bool(_choice_bad))}")

    fan_distinct = collections.Counter()
    fan_total = collections.Counter()
    for s in knots:
        fan_distinct[len(set(diverts_per[s]))] += 1
        fan_total[len(diverts_per[s])] += 1
    print(f"FANOUT distinct_targets histogram: {dict(sorted(fan_distinct.items()))}")
    print(f"FANOUT total_diverts histogram: {dict(sorted(fan_total.items()))}")
    print(f"HIGH_FANOUT distinct>=4: {sorted([s for s in knots if len(set(diverts_per[s])) >= 4])}")

    viol_long = []
    viol_digits = []
    viol_dup = []
    viol_many = []
    choice_counts = {}
    for sid, lines in knots.items():
        labels = []
        for ln in lines:
            m = CHOICE_RE.match(_strip(ln))
            if m:
                lab = re.sub(r"^\{[^}]*\}\s*", "", m.group(1).strip()).strip()
                bm = re.match(r"^\[(.*?)\]\s*\*\*(.*?)\*\*(?:<br>)?\s*$", lab)
                if bm:
                    lab = bm.group(1).strip()
                labels.append(lab)
        choice_counts[sid] = len(labels)
        if len(labels) > 8:
            viol_many.append(sid)
        # Review round 3: [Continue.] page-turn labels repeat by
        # design on paginated knots (sect 350 stitches), so they
        # are not duplicate choices for this audit.
        _real_labels = [l for l in labels if l != "Continue."]
        if len(_real_labels) != len(set(_real_labels)):
            viol_dup.append(sid)
        for lab in labels:
            if len(lab) > 85:
                viol_long.append(sid)
                break
        for lab in labels:
            if LABEL_DIGIT_RE.search(lab):
                viol_digits.append(sid)
                break
    print(f"CHOICES total_knots_with_choices={sum(1 for v in choice_counts.values() if v > 0)} total_choices={sum(choice_counts.values())}")
    print(f"CHOICES per-knot histogram: {dict(sorted(collections.Counter(choice_counts.values()).items()))}")
    # Config opt-out (mirrors mech_untodoed_allow): a book may pin
    # source-true hubs with more than 8 printed options in
    # "choice_many_allow"; default [] preserves prior behaviour.
    choice_many_allow = set(cfg.get("choice_many_allow", []))
    viol_many_eff = sorted(set(viol_many) - choice_many_allow)
    viol_many_stale = sorted(choice_many_allow - set(viol_many))
    print(f"CHOICE_AUDIT viol_many(>8)={viol_many} allow={sorted(choice_many_allow)} effective={viol_many_eff} stale={viol_many_stale}")
    print(f"CHOICE_AUDIT viol_dup(distinct)={viol_dup}")
    print(f"CHOICE_AUDIT viol_long(>85)={viol_long}")
    print(f"CHOICE_AUDIT viol_digits(section-nums)={viol_digits}")
    mx = max(choice_counts.values())
    print(f"CHOICE max_per_knot={mx} at={[s for s, c in choice_counts.items() if c == mx]}")
    for nm, lst in (("choice_many", viol_many_eff + viol_many_stale), ("choice_dup", viol_dup),
                    ("choice_long", viol_long), ("choice_digits", viol_digits)):
        print(f"GATE {nm} {fail_tag(nm, bool(lst))} list={lst}")
    # CHOICE_ANY audit: CHOICE_AUDIT above only sees same-line
    # sect-target choices (CHOICE_RE); stitch-target choices escape
    # it. Audit every '+' choice line in sect knots via its bold
    # label (skip lines without bold), deduped per sect.
    _BOLD_RE = re.compile(r"\*\*(.+)\*\*")
    _viol_any_long = set()
    _viol_any_digits = set()
    for sid, lines in knots.items():
        for ln in lines:
            _cs = _strip(ln)
            if not _cs.strip().startswith("+"):
                continue
            _bm = _BOLD_RE.search(_cs)
            if not _bm:
                continue
            _lab = _bm.group(1)
            if len(_lab) > 85:
                _viol_any_long.add(sid)
            if LABEL_DIGIT_RE.search(_lab):
                _viol_any_digits.add(sid)
    _viol_any_long = sorted(_viol_any_long)
    _viol_any_digits = sorted(_viol_any_digits)
    if cfg.get("presentation_audit_extra"):
        for _origin, _lines in _choice_sources:
            if _origin.startswith("sect"):
                continue
            for _ln in _lines:
                _cs = _strip(_ln)
                if not _cs.strip().startswith("+"):
                    continue
                _bm = _BOLD_RE.search(_cs)
                if not _bm:
                    continue
                _lab = _bm.group(1)
                if len(_lab) > 85:
                    _viol_any_long = sorted(set(_viol_any_long) | {_origin}, key=str)
                if LABEL_DIGIT_RE.search(_lab):
                    _viol_any_digits = sorted(set(_viol_any_digits) | {_origin}, key=str)
    print(f"CHOICE_ANY viol_long(>85)={_viol_any_long} viol_digits={_viol_any_digits}")
    for nm, lst in (("choice_any_long", _viol_any_long),
                    ("choice_any_digits", _viol_any_digits)):
        print(f"GATE {nm} {fail_tag(nm, bool(lst))} list={lst}")
    # PROSE_SECTION_REF: player-visible prose lines must never
    # carry a printed section reference (series hard rule).
    _SECT_REF_RE = re.compile(r"(?i)\bsection\s*\d+\b|\bsect\.?\s*\d+\b")
    _sect_ref_viol = []
    for sid, lines in knots.items():
        for ln in lines:
            s = ln.strip()
            if not s or s[0] in "~{}/-+->#=":
                continue
            if _SECT_REF_RE.search(s):
                _sect_ref_viol.append(sid)
                break
    if cfg.get("presentation_audit_extra"):
        for _origin, _lines in _choice_sources:
            if _origin.startswith("sect"):
                continue
            for _ln in _lines:
                s = _ln.strip()
                if not s or s[0] in "~{}/-+->#=":
                    continue
                if _SECT_REF_RE.search(s):
                    _sect_ref_viol.append(_origin)
                    break
    print(f"PROSE_SECTION_REF viol={_sect_ref_viol}")
    print(f"GATE prose_section_ref {fail_tag('prose_section_ref', bool(_sect_ref_viol))} list={_sect_ref_viol}")
    # LOOP_STATIC (INFO): raw '+' counts incl stitch targets (shops/gambles
    # divert to shop/... not sectNN, so CHOICE_RE misses them).
    # The choice_many gate above cannot enforce the loop-rule on stitch
    # loops; this census makes them visible instead of hidden.
    loop_counts = {}
    for sid, lines in knots.items():
        # Raw '+' lines (incl '->'-newline diverts like cart_stake238,
        # which CHOICE_ANY_RE misses for lack of a same-line target).
        n_any = sum(1 for ln in lines if ln.strip().startswith("+"))
        loop_counts[sid] = n_any
    loop_mx = max(loop_counts.values()) if loop_counts else 0
    print(f"LOOP_STATIC max_raw_plus={loop_mx} "
          f"at={sorted([s for s, c in loop_counts.items() if c == loop_mx])} "
          f"(info only; includes stitch targets)")
    # CHOICE_RAW (config-gated): raw '+' lines per knot, counting
    # stitch-target choices the CHOICE_AUDIT above cannot see.
    # Config keys absent = no-op (Book 1 behaviour unchanged).
    _raw_max = cfg.get("raw_choice_many_max")
    if _raw_max:
        _raw_allow = set(cfg.get("raw_choice_many_allow", []))
        _raw_viol = sorted(s for s, c in loop_counts.items()
                           if c > int(_raw_max))
        _raw_eff = sorted(set(_raw_viol) - _raw_allow)
        _raw_stale = sorted(_raw_allow - set(_raw_viol))
        print(f"CHOICE_RAW max={_raw_max} viol={_raw_viol} "
              f"allow={sorted(_raw_allow)} effective={_raw_eff} "
              f"stale={_raw_stale}")
        print(f"GATE choice_raw_many "
              f"{fail_tag('choice_raw_many', bool(_raw_eff or _raw_stale))} "
              f"list={_raw_eff} stale={_raw_stale}")
    # Book02 P13 stepper guard: sect266 must keep the Top/Buy/Sell stepper
    # (re-flattening to an 18-choice loop recompiles to a 12MB .bin).
    # Config opt-out (Phase 4, Freeway Warrior Book 2): that sect-266 shop
    # shape belongs to another series' book 02; a book config may set
    # (Freeway Warrior Book 2 sect 266 is a Mind Gem take/leave knot, pinned
    # by directed asserts instead). Default preserves prior behavior.
    gated_knots = []
    for sid, lines in knots.items():
        for ln in lines:
            # Census all gate kinds (skill thresholds, resources, items).
            if ln.strip().startswith("+") and any(
                k in ln for k in (
                    "fw_driving", "fw_shooting", "fw_fieldcraft", "fw_stealth",
                    "fw_perception", "fw_end", "fw_cs",
                    "meals", "water_drinks", "medikit_units",
                    "ammo_9mm", "ammo_762", "ammo_12g",
                    "backpack_items ?", "close_weapons ?", "missile_weapons ?",
                    "standard_kit ?", "combat_rounds", "combat_result",
                    "can_fire(", "has_missile_weapon(", "fw_has_knife",
                    "ammo_pouch_weighted(", "backpack_count()",
                    "close_weapon_count()", "missile_weapon_count()",
                    "fw_stealth_eff()",
                )
            ):
                gated_knots.append(sid)
                break
    print(f"GATED_CHOICE knots count={len(gated_knots)} list={sorted(gated_knots)}")
    # Gated census is a FAIL when the book pins expected_gated_count
    # (promoted from INFO WARN after all four books' counts were
    # re-verified current; a stale pin once shipped in Book 4 (m)
    # because the WARN did not gate).
    exp_gated = cfg.get("expected_gated_count")
    if exp_gated is not None and len(gated_knots) != exp_gated:
        print(f"FAIL: gated count {len(gated_knots)} != expected {exp_gated}")
        fails.append("gated_count")

    continue_knots = []
    for sid, lines in knots.items():
        for ln in lines:
            m = CHOICE_RE.match(_strip(ln))
            if m:
                lab = re.sub(r"^\{[^}]*\}\s*", "", m.group(1).strip()).strip()
                bm = re.match(r"^\[(.*?)\]\s*\*\*(.*?)\*\*(?:<br>)?\s*$", lab)
                if bm:
                    lab = bm.group(1).strip()
                if lab == "Continue.":
                    continue_knots.append(sid)
                    break
    print(f"CONTINUE fallback knots count={len(continue_knots)} list={sorted(continue_knots)} (note: intentional)")
    # DANGER/NOTICE (config-driven; no-op when keys absent): every listed
    # danger leg must survive as a real '+' choice carrying (Danger!), and
    # every listed notice knot must print its warning substring. Guards the
    # Book04 P5 bug class (choices commented out behind // markers).
    bad_danger = []
    for sid, tgt_raw in sorted((cfg.get("danger_choices") or {}).items()):
        tgts = tgt_raw if isinstance(tgt_raw, list) else [tgt_raw]
        for tgt in tgts:
            hit = False
            for ln in knots.get(sid, []):
                c = _strip(ln)
                m = CHOICE_RE.match(c)
                if m and int(m.group(2)) == tgt and DANGER_TAG in c:
                    hit = True
                    break
            if not hit:
                bad_danger.append(f"{sid}->{tgt}" if len(tgts) > 1 else sid)
    print(f"DANGER legs={sorted((cfg.get('danger_choices') or {}).items())} missing={bad_danger}")
    print(f"GATE danger {fail_tag('danger', bool(bad_danger))}")
    # Measured pin: the gate above only verifies cfg-listed legs
    # exist (vacuous when danger_choices is absent/empty). Census
    # sects carrying DANGER_TAG on a '+' choice line and FAIL
    # unless that set is exactly the cfg danger_choices keys.
    _measured_danger = sorted(
        sid for sid, lines in knots.items()
        if any(_strip(ln).strip().startswith("+") and DANGER_TAG in _strip(ln)
               for ln in lines))
    _cfg_danger = sorted(int(k) for k in (cfg.get("danger_choices") or {}))
    _danger_exact_bad = sorted(set(_measured_danger) ^ set(_cfg_danger))
    print(f"DANGER_EXACT measured={_measured_danger} cfg={_cfg_danger} diff={_danger_exact_bad}")
    print(f"GATE danger_exact {fail_tag('danger_exact', bool(_danger_exact_bad))} list={_danger_exact_bad}")
    bad_notice = []
    for sid, substr in sorted((cfg.get("notice_texts") or {}).items()):
        code = chr(10).join(_strip(ln) for ln in knots.get(sid, []))
        if substr not in code:
            bad_notice.append(sid)
    print(f"NOTICE knots={sorted((cfg.get('notice_texts') or {}))} missing={bad_notice}")
    print(f"GATE notice {fail_tag('notice', bool(bad_notice))}")


    forced_cp = [s for s in knots if any(CHECKPOINT_RE.search(l) for l in knots[s])]
    print(f"CHECKPOINT forced count={len(forced_cp)} list={forced_cp} (expect 0 with @autocheckpoint)")
    medikit_knots = sorted(s for s in knots if "use_medikit" in chr(10).join(knots[s]))
    print(f"MEDIKIT use sites count={len(medikit_knots)} list={medikit_knots} (info only)")

    combat_knots = sorted([s for s in knots if any(COMBAT_CALL_RE.search(l) for l in knots[s])])
    print(f"COMBAT knots count={len(combat_knots)} list={combat_knots}")
    nblocks = sum(sum(1 for l in knots[s] if COMBAT_CALL_RE.search(l)) for s in combat_knots)
    print(f"COMBAT blocks total={nblocks}")
    viol_evmax = []
    for s in combat_knots:
        txt2 = chr(10).join(knots[s])
        for mm in CAPPED_RE.finditer(txt2):
            allow, ev, mxc = map(int, mm.groups())
            if ev > mxc:
                viol_evmax.append((s, ev, mxc))
    print(f"EVADE_MAX viol(ev>max)={viol_evmax} (want [])")
    print(f"GATE evade_max {fail_tag('evade_max', bool(viol_evmax))}")

    rnt_knots = sorted([s for s in knots if any(RNT_RE.search(l) for l in knots[s])])
    print(f"RNT knots count={len(rnt_knots)} list={rnt_knots}")
    bespoke = set(cfg.get("rnt_bespoke_skip", []))
    mix_skip = set(cfg.get("rnt_mix_skip", []))
    skip21 = bool(cfg.get("rnt_skip_21", False))
    expect21 = cfg.get("rnt_expect_21_divs", None)
    # Measured-mix assertion (review round (k)): the skip set must
    # equal the RNT sects whose branches are not pure roll*<cmp>N
    # enumerations (hand skill totals, skill-adjusted rolls,
    # compound/parity conditions, rounds menus). Adding a sect to
    # rnt_mix_skip now fails unless its chunk really is mixed, and
    # a sect becoming pure fails until the skip is removed.
    _MIX_MARK = re.compile(
        r"fw_skill_test\(|fw_shoot_n\(|fw_p2_rounds|p1_pick|p1_loss"
        r"|fw_rounds_total|roll\d*\s*=\s*roll_rnt\(\)\s*\+"
        r"|\{[^{}]*\bor\b[^{}]*:")
    _ROLLVAR_RE = re.compile(
        r"\b(roll\d*|fw_skill_test_total)\s*(<=|>=|>|<|==)\s*(\d+)")

    def _roll_block_var_conds(_lines):
        _text = "\n".join(_strip(_ln) for _ln in _lines)
        _blocks = []
        _depth = 0
        _start = None
        _instr = False
        for _idx, _ch in enumerate(_text):
            if _instr:
                if _ch == '"':
                    _instr = False
            elif _ch == '"':
                _instr = True
            elif _ch == "{":
                if _depth == 0:
                    _start = _idx
                _depth += 1
            elif _ch == "}":
                if _depth > 0:
                    _depth -= 1
                    if _depth == 0 and _start is not None:
                        _blocks.append(_text[_start:_idx + 1])
                        _start = None
        _conds = []
        for _blk in _blocks:
            _conds.extend(_ROLLVAR_RE.findall(_blk))
        return _conds

    _measured_mixed = set()
    for _s in rnt_knots:
        _conds = _roll_block_var_conds(knots[_s])
        _txt = "\n".join(_strip(_ln) for _ln in knots[_s])
        _pure = bool(_conds) and all(_v.startswith("roll") for _v, _, _ in _conds) \
            and not _MIX_MARK.search(_txt)
        if not _pure:
            _measured_mixed.add(_s)
    _expected_skip = _measured_mixed - bespoke - ({21} if skip21 else set())
    if mix_skip != _expected_skip:
        print(f"RNT_MIX symdiff cfg-vs-measured={sorted(mix_skip ^ _expected_skip)}")
    print(f"RNT_MIX measured_mixed={len(_measured_mixed)} enforced={len(rnt_knots) - len(mix_skip) - len(bespoke)} skipped={len(mix_skip)}")
    rnt_part_viol = []
    if mix_skip != _expected_skip:
        rnt_part_viol.append(("mix_skip", f"cfg-vs-measured symdiff={sorted(mix_skip ^ _expected_skip)}"))
    for s in rnt_knots:
        if s in bespoke:
            continue
        if s == 21 and skip21:
            continue
        if s in mix_skip:
            continue
        divs, conds = _scoped_rnt(knots[s])
        if s == 21 and expect21 is not None:
            if set(divs) != set(expect21):
                rnt_part_viol.append((s, f"divs={sorted(set(divs))} want {sorted(expect21)}"))
            continue
        if len(set(divs)) == 1:
            continue
        if len(divs) == 2 and len(conds) >= 1:
            op, thr_s = conds[0][0], conds[0][1]
            try:
                thr = int(thr_s)
            except ValueError:
                rnt_part_viol.append((s, f"thr parse {conds}"))
                continue
            hit = set()
            for rr in range(10):
                if op == '<=':
                    take_first = (rr <= thr)
                elif op == '>=':
                    take_first = (rr >= thr)
                elif op == '>':
                    take_first = (rr > thr)
                elif op == '<':
                    take_first = (rr < thr)
                else:
                    take_first = (rr == thr)
                hit.add(divs[0] if take_first else divs[1])
            if hit != set(divs):
                rnt_part_viol.append((s, f"2-way {op}{thr} hit={sorted(hit)}"))
            continue
        if len(divs) == 3:
            try:
                t0 = int(conds[0][1])
                t1 = int(conds[1][1])
                assert conds[0][0] == '<=' and conds[1][0] == '<='
            except Exception:
                rnt_part_viol.append((s, f"3-way parse conds={conds}"))
                continue
            hit = set()
            for rr in range(10):
                if rr <= t0:
                    hit.add(divs[0])
                elif rr <= t1:
                    hit.add(divs[1])
                else:
                    hit.add(divs[2])
            if hit != set(divs):
                rnt_part_viol.append((s, f"3-way hit={sorted(hit)}"))
            continue
        # Review round 2: unhandled shapes (2-way with no condition,
        # or 4+ diverts) previously fell through with no violation.
        rnt_part_viol.append((s, f"unhandled divs={divs} conds={conds}"))
    print(f"RNT_PARTITION viol count={len(rnt_part_viol)} list={rnt_part_viol} (want [])")
    print(f"GATE rnt_partition {fail_tag('rnt_partition', bool(rnt_part_viol))}")

    # Quiet-RNT invariant (silent-boring design rule): a knot
    # carrying a silent-RNT marker must never also print a loud
    # pick line -- the possible random branches stay hidden and
    # the roll + conditional diverts run silently. The same scan
    # covers the shared tunnels in bookNN/rules.ink: a pick/total
    # report line there prints for every caller, silent ones
    # included, and is invisible to the section-chunk scan.
    # Sect numbers only, never prose.
    silent_rnt_viol = []
    silent_marker_sects = []
    for s in rnt_knots:
        _klines = knots[s]
        _silent = any("silent" in _ln and ("RNT" in _ln or "hand-rnt" in _ln)
                      for _ln in _klines)
        if _silent:
            silent_marker_sects.append(s)
        if _silent and any("**You pick" in _ln or "**RNT pick" in _ln
                           or "**If" in _ln
                           for _ln in (_common.strip_ink_comment(_x)
                                       for _x in _klines)):
            silent_rnt_viol.append(s)
    _rules_for_silent = book_dir / "rules.ink"
    if _rules_for_silent.exists():
        _rules_text_silent = chr(10).join(
            _common.strip_ink_comment(_ln)
            for _ln in _rules_for_silent.read_text(
                encoding="utf-8", errors="replace").splitlines())
        if any(_ndl in _rules_text_silent for _ndl in ("**You pick", "**RNT pick", "**If")):
            silent_rnt_viol.append("rules:fw_skill_test")
    print(f"SILENT_RNT viol count={len(silent_rnt_viol)} list={silent_rnt_viol} (want [])")
    # Final series review: pin the measured silent-marker sect
    # set when configured -- recognition is keyed on marker
    # wording, so a reworded marker would otherwise blind the
    # gate for that sect with no failure anywhere.
    _exp_markers = cfg.get("silent_rnt_marker_sects")
    if _exp_markers is not None and sorted(silent_marker_sects) != sorted(int(x) for x in _exp_markers):
        silent_rnt_viol.append("marker-set mismatch %s != %s" % (sorted(silent_marker_sects), sorted(int(x) for x in _exp_markers)))
    print(f"SILENT_MARKERS count={len(silent_marker_sects)} list={sorted(silent_marker_sects)}")
    print(f"GATE silent_rnt {fail_tag('silent_rnt', bool(silent_rnt_viol))}")

    # Parenthesis lose phrases in sect prose ("(lose N ENDURANCE
    # points)") are unconditional losses: every such amount must
    # have a coded "~ fw_end = fw_end - N" line in the same knot
    # (count per amount). Draft codes only the first lose match
    # per body and enrich replace_lose can consume a block, so a
    # remaining parenthetical can silently go uncoded (Book 3
    # sect103, review round). Sect numbers only, never prose.
    _paren_viol = []
    for _sid in sorted(knots):
        _ktext = chr(10).join(_common.strip_ink_comment(_ln)
                              for _ln in knots[_sid])
        _need = collections.Counter(re.findall(r"\(lose (?:an additional )?(\d+) ENDURANCE", _ktext))
        _coded = collections.Counter(re.findall(r"~ fw_end = fw_end - (\d+)\b", _ktext))
        if any(_coded[a] < n for a, n in _need.items()):
            _paren_viol.append(_sid)
    print(f"PAREN_LOSE viol count={len(_paren_viol)} list={_paren_viol} (want [])")
    print(f"GATE paren_lose {fail_tag('paren_lose', bool(_paren_viol))}")

    exp_ck = args.expect_combat_knots if args.expect_combat_knots is not None else cfg.get("expected_combat_knots")
    exp_cb = args.expect_combat_blocks if args.expect_combat_blocks is not None else cfg.get("expected_combat_blocks")
    exp_rn = args.expect_rnt_knots if args.expect_rnt_knots is not None else cfg.get("expected_rnt_knots")
    exp_cl = cfg.get("expected_combat_list")
    exp_rl = cfg.get("expected_rnt_list")
    print(f"EXPECT combat_knots={exp_ck} combat_blocks={exp_cb} rnt_knots={exp_rn}")
    bad_expect = []
    if exp_ck is not None and len(combat_knots) != exp_ck:
        bad_expect.append(f"combat_knots={len(combat_knots)}!={exp_ck}")
    if exp_cb is not None and nblocks != exp_cb:
        bad_expect.append(f"combat_blocks={nblocks}!={exp_cb}")
    if exp_rn is not None and len(rnt_knots) != exp_rn:
        bad_expect.append(f"rnt_knots={len(rnt_knots)}!={exp_rn}")
    if exp_cl is not None and combat_knots != list(exp_cl):
        bad_expect.append(f"combat_list mismatch extra={sorted(set(combat_knots) - set(exp_cl))} missing={sorted(set(exp_cl) - set(combat_knots))}")
    if exp_rl is not None and rnt_knots != list(exp_rl):
        bad_expect.append(f"rnt_list mismatch extra={sorted(set(rnt_knots) - set(exp_rl))} missing={sorted(set(exp_rl) - set(rnt_knots))}")
    print(f"GATE expect {fail_tag('expect', bool(bad_expect))} {bad_expect if bad_expect else ''}".rstrip())

    # Review round 3: combat parameter fingerprint (the sect-list
    # fingerprint alone let enemy CS/END/evasion args drift
    # silently), CRT table hash, and directed gate assertions for
    # the (k)/(l)/(m) fix sects. The BFS/fuzz models treat stat and
    # item gates as UNKNOWN/traversable (sound may-reach), so only
    # directed checks like these catch a gate regression.
    bad_params = []
    exp_params = cfg.get("expected_combat_params")
    if exp_params is not None:
        _cb_re = re.compile(r'-> combat\("[^"]*",\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)\)')
        for sid in combat_knots:
            got = []
            for ln in knots[sid]:
                if ln.strip().startswith("//"):
                    continue
                got += [[int(x) for x in m.groups()] for m in _cb_re.finditer(ln)]
            want = [list(v) for v in exp_params.get(str(sid), [])]
            if got != want:
                bad_params.append(f"sect{sid} params={got} != expected {want}")
    print(f"GATE combat_params {fail_tag('combat_params', bool(bad_params))} {bad_params if bad_params else ''}".rstrip())

    bad_crt = []
    exp_crt = cfg.get("expected_crt_sha256")
    if exp_crt is not None:
        _crt_p = pathlib.Path(__file__).resolve().parents[2] / "engine" / "crt.ink"
        _crt_got = hashlib.sha256(_crt_p.read_bytes()).hexdigest() if _crt_p.exists() else "(missing)"
        if _crt_got != exp_crt:
            bad_crt.append(f"crt.ink sha256={_crt_got} != expected {exp_crt}")
    print(f"GATE crt_hash {fail_tag('crt_hash', bool(bad_crt))} {bad_crt if bad_crt else ''}".rstrip())

    bad_asserts = []
    # Digit-boundary matching (review round (k)): a needle ending
    # in a digit must not match as a prefix of a longer number
    # (e.g. pin "- 2" passing on a mutated "- 20"). Only needles
    # whose last character is a digit are tightened.
    def _findb(_hay, _ndl, _start=0):
        if not _ndl:
            return -1
        if _ndl and _ndl[-1].isdigit():
            _m = re.compile(re.escape(_ndl) + r"(?!\d)").search(_hay, _start)
            return _m.start() if _m else -1
        return _hay.find(_ndl, _start)

    def _hasb(_hay, _ndl):
        return _findb(_hay, _ndl) >= 0

    # Final series review: directed-assert searches run on
    # comment-stripped text (a pinned line commented out must
    # fail, not pass on its own // marker). Needles carrying a
    # // marker suffix match on their pre-// code part; a
    # needle living only in a comment matches nothing.
    def _ncode(_ndl):
        return chr(10).join(_common.strip_ink_comment(_ln)
                            for _ln in _ndl.split(chr(10))).rstrip()

    def _strip_join(_lines):
        return chr(10).join(_common.strip_ink_comment(_ln)
                            for _ln in _lines)

    for _entry in cfg.get("knot_asserts", []):
        _sid, _needle = int(_entry[0]), str(_entry[1])
        if _sid not in knots or not _hasb(_strip_join(knots[_sid]), _ncode(_needle)):
            bad_asserts.append(f"sect{_sid} lacks {_needle!r}")
    # Exact per-knot occurrence counts (optional config key):
    # [sect, needle, count] -- the ordered multiplicity pins only
    # require AT LEAST n occurrences, so an extra tunnel call in
    # the knot passed silently. Absent key = no-op in Books 1-3.
    for _entry in cfg.get("knot_asserts_counts", []):
        _sid, _needle, _want = int(_entry[0]), str(_entry[1]), int(_entry[2])
        _needle = _ncode(_needle)
        _text = _strip_join(knots[_sid]) if _sid in knots else ""
        _got, _pos = 0, 0
        while True:
            _hit = _findb(_text, _needle, _pos)
            if _hit < 0:
                break
            _got += 1
            _pos = _hit + max(len(_needle), 1)
        if _got != _want:
            bad_asserts.append(f"sect{_sid} {_needle!r} count={_got} != {_want}")
    # Absent knot asserts (optional config key): [sect, needle] fails
    # when the needle IS present in the knot text. Pins the negative
    # cell of a conditional (e.g. Book 3 sect322 staffless/staff-held
    # branches) that positive substring asserts cannot express.
    # Absent key = no-op (Books 1-3 behaviour unchanged -- those
    # books either lack the key or pin identically).
    for _entry in cfg.get("knot_asserts_absent", []):
        _sid, _needle = int(_entry[0]), str(_entry[1])
        if _sid in knots and _ncode(_needle) in _strip_join(knots[_sid]):
            bad_asserts.append(f"sect{_sid} unexpectedly contains {_needle!r}")
    for _entry in cfg.get("choice_asserts", []):
        _sid, _tgt, _needle = int(_entry[0]), int(_entry[1]), str(_entry[2])
        _ok = False
        if _sid in knots:
            _lines = [_common.strip_ink_comment(_ln) for _ln in knots[_sid]]
            for _i, _ln in enumerate(_lines):
                if re.search(r"-> sect%d\b" % _tgt, _ln):
                    # Final series review: the window starts at
                    # the enclosing '+' choice line (or the knot
                    # head for the first choice / non-choice
                    # conditional diverts, capped at 16 lines
                    # back), so a pin cannot borrow a sibling
                    # choice's condition across the menu.
                    if re.match(r"\s*\+", _ln):
                        _start = _i
                    else:
                        _start = 0
                        for _j in range(_i - 1, -1, -1):
                            if re.match(r"\s*\+", _lines[_j]):
                                _start = _j
                                break
                        else:
                            _start = max(0, _i - 16)
                    _win = "\n".join(_lines[_start:_i + 1])
                    if _hasb(_win, _ncode(_needle)):
                        _ok = True
                        break
        if not _ok:
            bad_asserts.append(f"sect{_sid} -> sect{_tgt} lacks {_needle!r} near the divert")
    # Rules-file asserts (optional config keys): substring and
    # ordered-pair pins for the creation/veteran tunnel in
    # bookNN/rules.ink, which lives outside the section chunks
    # scanned above (Book 3 review round (j): the veteran Staff
    # leave bug was invisible to every chunk-based gate). Ordered
    # pairs pass only when the second needle occurs after the
    # first. Absent keys = no-op (Books 1-2 behaviour unchanged).
    if cfg.get("rules_asserts") or cfg.get("rules_asserts_ordered") or cfg.get("rules_asserts_counts"):
        _rules_p = book_dir / "rules.ink"
        _rules_text = ""
        if _rules_p.exists():
            _rules_text = _strip_join(_rules_p.read_text(encoding="utf-8", errors="replace").splitlines())
        for _needle in cfg.get("rules_asserts", []):
            if not _hasb(_rules_text, _ncode(str(_needle))):
                bad_asserts.append(f"rules.ink lacks {str(_needle)!r}")
        for _entry in cfg.get("rules_asserts_ordered", []):
            _a, _b = _ncode(str(_entry[0])), _ncode(str(_entry[1]))
            _ia = _findb(_rules_text, _a)
            _ib = _findb(_rules_text, _b, _ia + len(_a)) if _ia >= 0 else -1
            if _ia < 0 or _ib < 0:
                bad_asserts.append(f"rules.ink lacks order {_a!r} before {_b!r}")
        for _needle, _want in cfg.get("rules_asserts_counts", {}).items():
            _ndl = _ncode(str(_needle))
            _got, _pos = 0, 0
            while True:
                _hit = _findb(_rules_text, _ndl, _pos)
                if _hit < 0:
                    break
                _got += 1
                _pos = _hit + max(len(_ndl), 1)
            if _got != int(_want):
                bad_asserts.append(f"rules.ink {str(_needle)!r} count={_got} != {_want}")
    # Skill-kind dispatch census (review round (l), Book 4):
    # every fw_skill_test kind called in the chunks must be
    # dispatched in rules.ink; a called-but-undispatched kind
    # silently adds 0 in Ink. Reserved kinds the BFS/fuzz
    # models carry for other books are fine while uncalled.
    _rules_p2 = book_dir / "rules.ink"
    if _rules_p2.exists():
        _rt = _rules_p2.read_text(encoding="utf-8", errors="replace")
        _dispatched = set(int(_m) for _m in
                          re.findall(r"\{ kind == (\d+):", _rt))
        _called = set()
        for _lines in knots.values():
            for _ln in _lines:
                _called |= set(int(_m) for _m in re.findall(
                    r"fw_skill_test\(roll,\s*(\d+)\)", _ln))
        _undispatched = sorted(_called - _dispatched)
        if _undispatched:
            bad_asserts.append(
                "fw_skill_test kinds called but not dispatched "
                "in rules.ink: %s" % (_undispatched,))
    # Ordered knot asserts (optional config key): [sect, first, second]
    # passes only when `first` occurs before `second` in the knot text.
    # Pins ordering the substring asserts above cannot express (e.g. a
    # cost applied before a threshold block, an avoid choice placed
    # before its combat tunnel). Absent key = no-op (Book 1 config).
    for _entry in cfg.get("knot_asserts_ordered", []):
        _sid, _first, _second = int(_entry[0]), str(_entry[1]), str(_entry[2])
        _occ2 = int(_entry[3]) if len(_entry) > 3 else 1
        _occ1 = int(_entry[4]) if len(_entry) > 4 else 1
        _first, _second = _ncode(_first), _ncode(_second)
        _text = _strip_join(knots[_sid]) if _sid in knots else ""
        def _find_nth(_hay, _ndl, _n, _start):
            _pos, _found = _start, -1
            for _ in range(_n):
                _found = _findb(_hay, _ndl, _pos)
                if _found < 0:
                    return -1
                _pos = _found + max(len(_ndl), 1)
            return _found
        _ia = _find_nth(_text, _first, _occ1, 0)
        _ib = _find_nth(_text, _second, _occ2,
                        _ia + len(_first)) if _ia >= 0 else -1
        if _ia < 0 or _ib < 0:
            bad_asserts.append(f"sect{_sid} lacks order {_first!r} (occ {_occ1}) before {_second!r} (occ {_occ2} after)")
    print(f"GATE directed_asserts {fail_tag('directed_asserts', bool(bad_asserts))} {bad_asserts if bad_asserts else ''}".rstrip())

    todos = collections.defaultdict(list)
    for sid, lines in knots.items():
        for ln in lines:
            for m in TODO_RE.finditer(ln):
                todos[m.group(1)].append(sid)
    print("TODO categories:")
    for k in sorted(todos):
        v = sorted(set(todos[k]))
        print(f"  {k}: count={len(v)} sections={v}")
    print(f"GATE todo {fail_tag('todo', bool(todos))} total={sum(len(set(v)) for v in todos.values())}")

    split_marker = cfg.get("readability_split_marker")
    read_allow = set(cfg.get("readability_allow", []))
    read_fail = bool(cfg.get("readability_fail", False))

    def knot_wrapped(lines):
        txt = "\n".join(lines)
        # P10: accept P5 or P10 split markers (B5 1/200 P5 + 160/69 P10; B1-4 P5 only).
        has_split = (split_marker and split_marker in txt) or ("// P10: split long" in txt)
        if has_split:
            pages = []
            cur = 0
            for ln in lines:
                s = ln.strip()
                if s.startswith("+ [Continue"):
                    pages.append(cur)
                    cur = 0
                    continue
                if not s:
                    continue
                if s.startswith(("~", "{", "}", "-", "+", "#", "/", "->")):
                    continue
                cur += len(s) + 1
            pages.append(cur)
            chars = max(pages) if pages else 0
            return chars / 60.0, chars, len(pages)
        chars = 0
        for ln in lines:
            s = ln.strip()
            if not s:
                continue
            if s.startswith(("~", "{", "}", "-", "+", "#", "/", "->")):
                continue
            chars += len(s) + 1
        return chars / 60.0, chars, 1

    long_knots = []
    read_viol_set = set()
    for sid, lines in knots.items():
        wrapped, chars, npages = knot_wrapped(lines)
        if wrapped > 40:
            read_viol_set.add(sid)
        if wrapped > 40 and sid not in read_allow:
            long_knots.append((sid, round(wrapped, 1), chars))
    long_knots.sort(key=lambda x: -x[1])
    if read_fail:
        print(f"READABILITY knots>40wrapped excl {sorted(read_allow)} count={len(long_knots)} list={long_knots[:30]} (want [])")
        read_stale = sorted(read_allow - read_viol_set)
        print(f"READABILITY stale_allow={read_stale}")
        print(f"GATE readability {fail_tag('readability', bool(long_knots or read_stale))} stale={read_stale}")
    else:
        print(f"READABILITY knots>40wrapped count={len(long_knots)} list={long_knots[:30]} (info only)")
    all_wrapped = []
    for sid, lines in knots.items():
        wrapped, _, _ = knot_wrapped(lines)
        all_wrapped.append(wrapped)
    print(f"READABILITY wrapped stats: max={max(all_wrapped):.1f} mean={statistics.mean(all_wrapped):.1f} median={statistics.median(all_wrapped):.1f} p90={sorted(all_wrapped)[int(len(all_wrapped) * 0.9)]:.1f} (info only)")
    for fsid in cfg.get("readability_focus", []):
        if fsid in knots:
            w, c, p = knot_wrapped(knots[fsid])
            print(f"READABILITY sect{fsid} wrapped={w:.1f} chars={c} pages={p}")

    if args.allow_mech is not None:
        mech_allow = set(_common.parse_int_list(args.allow_mech))
        print(f"ALLOW mech_untodoed override={sorted(mech_allow)}")
    else:
        mech_allow = set(cfg.get("mech_untodoed_allow", []))
    flag = []
    suppressed_by_mechcode = []
    for sid, lines in knots.items():
        txt_all = chr(10).join(lines)
        has_todo = bool(TODO_RE.search(txt_all))
        has_mechcode = bool(MECH_CODE_RE.search(_strip_join(lines)))
        hit = False
        for ln in lines:
            s = ln.strip()
            if not s or s.startswith(("~", "{", "}", "-", "+", "#", "/", "->")):
                continue
            if DIGIT.search(s) and MECH_KW.search(s):
                hit = True
                break
        if hit and not has_todo and not has_mechcode:
            flag.append(sid)
        elif hit and not has_todo and has_mechcode:
            suppressed_by_mechcode.append(sid)
    flag_eff = sorted(set(flag) - mech_allow)
    mech_stale = ([] if args.allow_mech is not None
                  else sorted(mech_allow - set(flag)))
    print(f"MECH_UNTODOED digit+keyword without TODO nor mech-code: count={len(flag)} list={sorted(flag)} allow={sorted(mech_allow)} effective={flag_eff}")
    print(f"MECH_UNTODOED stale_allow={mech_stale}")
    print(f"GATE mech_untodoed {fail_tag('mech_untodoed', bool(flag_eff or mech_stale))} stale={mech_stale}")
    print(f"MECH_SUPPRESSED (no TODO but mech-code present, not flagged): count={len(suppressed_by_mechcode)} list={sorted(suppressed_by_mechcode)} (info only)")
    all_hits = []
    for sid, lines in knots.items():
        for ln in lines:
            s = ln.strip()
            if not s or s.startswith(("~", "{", "}", "-", "+", "#", "/", "->")):
                continue
            if DIGIT.search(s) and MECH_KW.search(s):
                all_hits.append(sid)
                break
    print(f"MECH_HITS digit+keyword total: count={len(all_hits)} (info only)")
    if cfg.get("nodigit_scan"):
        nod_allow = set(cfg.get("mech_nodigit_allow", []))
        restore_re = re.compile(r"restor|regain", re.IGNORECASE)
        endur_re = re.compile(r"endurance", re.IGNORECASE)
        flag_nodigit = []
        for sid, lines in knots.items():
            txt_all = chr(10).join(lines)
            if TODO_RE.search(txt_all) or MECH_CODE_RE.search(txt_all):
                continue
            for ln in lines:
                s = ln.strip()
                if not s or s.startswith(("~", "{", "}", "-", "+", "#", "/", "->")):
                    continue
                if restore_re.search(s) and endur_re.search(s):
                    flag_nodigit.append(sid)
                    break
        flag_nodigit_eff = sorted(set(flag_nodigit) - nod_allow)
        nod_stale = sorted(nod_allow - set(flag_nodigit))
        print(f"MECH_NODIGIT restor/endurance without mech-code: count={len(flag_nodigit)} list={sorted(flag_nodigit)} (want [])")
        print(f"MECH_NODIGIT stale_allow={nod_stale}")
        print(f"GATE mech_nodigit {fail_tag('mech_nodigit', bool(flag_nodigit_eff or nod_stale))} stale={nod_stale}")

    # BOLD_PHANTOM gate: bare ** at line start parses as Ink * choice (flg-18).
    # All bold must carry {""} prefix (see tools/fix_bold_cond.py). Fail on bare.
    BARE_BOLD_RE = re.compile(r'^[ \t]*\*\*')
    bare_bold = []
    for sid, lines in knots.items():
        for ln in lines:
            if BARE_BOLD_RE.match(ln):
                bare_bold.append(sid)
                break
    for extra in [book_dir.parent / "engine" / "toolkit.ink", book_dir / "rules.ink", main_p]:
        try:
            for ln in extra.read_text(encoding="utf-8").splitlines():
                if BARE_BOLD_RE.match(ln):
                    bare_bold.append(extra.name)
                    break
        except FileNotFoundError:
            pass
    print(f"BOLD_PHANTOM bare ** at line start (want []): {sorted(set(bare_bold), key=str)}")
    print(f"GATE bold_phantom {fail_tag('bold_phantom', bool(bare_bold))}")

    jf = full / cfg.get("full_json", "book%s_full.json" % book)
    if jf.exists():
        d = json.loads(jf.read_text(encoding="utf-8-sig"))
        print(f"JSON {jf.name}: inkVersion={d.get('inkVersion')} keys={list(d.keys())} root_len={len(d.get('root', []))} listDefs={list(d.get('listDefs', {}).keys())[:5]}")
        bad_json = (d.get("inkVersion") != 21)
        print("GATE json_inkversion %s got=%s want=21" % (fail_tag('json_inkversion', bad_json), d.get('inkVersion')))
    else:
        # Review round 2: missing compiled JSON is a FAIL, not a SKIP.
        # A standalone or --skip-compile QA run must not PASS against
        # absent/stale build output.
        print(f"GATE json_missing {fail_tag('json_missing', True)} file={jf.name}")

    print(f"QA_FULL book={book} {'PASS' if not fails else 'FAIL: ' + ','.join(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
