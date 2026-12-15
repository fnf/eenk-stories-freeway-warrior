#!/usr/bin/env python3
"""Phase 2 content enrichment for Book 1 (enrich_p2). Original code.

Real idempotent patcher applying book01/tools/verdicts_p2.json on top
of the Phase 1 (enrich_p1) draft chunks. Every remaining TODO class
(mech-item, mech-ammo, mech-skill, mech-water, mech-medikit, mech-meal,
hand-rnt sect117) and every ammo/meal/water/medikit signal section is
covered by a verdict row (sect + class + coded/inert/deferred + short
label); coded rows carry tunnel-call or roll-block operations whose
logic lives once in book01/rules.ink (decisions.log (r)/(s) ff.):
give/take tunnels with backpack/weapon maxima loud refusals, ammo
pouch give with all-or-nothing 40-weight refusal, shooting tunnels
via toolkit can_fire/fire_weapon, offer-meal/drink/medikit tunnels
wrapping the toolkit helpers exactly, and one skill-test tunnel
receiving the pick the caller rolls (roll_rnt token stays at each
call site, as in the Phase 1 forms). Inert/deferred rows remove
their TODO with no code. Sect342 is verdict-inert (no content
mechanic); the (Danger!) deferred part of ruling (i) is fulfilled
by the recorded no-such-feature verdict (see decisions.log).

Idempotent: knots carrying a // P2: marker are skipped untouched, so
running this pass twice is identical, and draft --force then
enrich_p1 then this pass reproduces the same chunks. Coverage is
validated before any write: an input TODO or signal section with no
verdict row fails loud and saves nothing. No book text is embedded
here or in the verdicts file (section numbers, counts, identifiers
and numeric game data only).

Run from the repo root with no args, as
``python book01/tools/enrich_p2.py`` (build.py step, after p1).
"""
import collections
import csv
import json
import re
import sys
from pathlib import Path

BOOK_DIR = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

from fw_common import book_paths, load_chunks, save_chunks, split_knots  # noqa: E402

BP = book_paths(BOOK_DIR)
FULL = BP.full
CHUNKS = BP.chunks
VERDICTS = Path(__file__).resolve().parent / "verdicts_p2.json"
SIGNALS = BOOK_DIR / "ingest_output" / "signals.tsv"

TODO_RE = re.compile(r"// TODO\(([^)]+)\)")
CHOICE_RE = re.compile(r"^(\s*)\+\s+(.*)$")
DIVERT_RE = re.compile(r"->\s*sect(\d+)")
ROLL_LINE = "~ temp roll = roll_rnt()"

CLS_TODO = {  # verdict class -> draft TODO class
    "item": "mech-item", "ammo": "mech-ammo", "skill": "mech-skill",
    "water": "mech-water", "medikit": "mech-medikit", "meal": "mech-meal",
    "hand-rnt": "hand-rnt",
}
SIGNAL_CLASSES = ("ammo", "meal", "water", "medikit", "rnt")


class PatchError(Exception):
    pass


def load_verdicts():
    try:
        data = json.loads(VERDICTS.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise PatchError("verdicts file missing: %s" % VERDICTS.name)
    entries = data["entries"]
    by_sect = collections.defaultdict(list)
    seen = set()
    for ent in entries:
        key = (ent["s"], ent["c"], ent["l"])
        if key in seen:
            raise PatchError("duplicate verdict row %s" % (key,))
        seen.add(key)
        by_sect[ent["s"]].append(ent)
    return entries, by_sect


def signal_sects():
    sig = collections.defaultdict(list)
    with open(SIGNALS, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            try:
                sid = int(list(row.values())[0])
            except Exception:
                continue
            for k, v in row.items():
                if k.lower() == "id":
                    continue
                if v and v.strip() not in ("", "0", "False", "false"):
                    sig[k].append(sid)
    return sig


def validate_coverage(data, entries):
    have = {(e["s"], e["c"]) for e in entries}
    missing = []
    for fname in CHUNKS:
        _head, spans = split_knots(data[fname])
        for sid, s, e in spans:
            for m in TODO_RE.finditer(data[fname][s:e]):
                cls = [k for k, v in CLS_TODO.items() if v == m.group(1)]
                if not cls or (sid, cls[0]) not in have:
                    missing.append("sect%d %s" % (sid, m.group(1)))
    try:
        sig = signal_sects()
    except FileNotFoundError:
        raise PatchError("signals.tsv missing for coverage validation")
    for cls in SIGNAL_CLASSES:
        if cls == "rnt":
            continue  # roll tokens already coded; sect117 row added
        for sid in sorted(set(sig.get(cls, []))):
            if (sid, cls) not in have:
                missing.append("signal sect%d %s" % (sid, cls))
    # sect342 allow-list row must exist (decisions.log (p)/(t))
    if (342, "item") not in have:
        missing.append("sect342 item (allow-list verdict)")
    if missing:
        raise PatchError("missing verdict rows: %s" % ", ".join(missing[:20]))


def call_line(call, sid, tag):
    name, args = call[0], call[1]
    if args:
        text = "-> %s(%s) ->" % (name, ", ".join(str(a) for a in args))
    else:
        text = "-> %s ->" % name
    return "%s // P2: sect%d %s" % (text, sid, tag)


def find_lose_start(lines, n, sid):
    want = "~ fw_end = fw_end - %d" % n
    for i, ln in enumerate(lines):
        if ln.strip() == want:
            return i
    raise PatchError("sect%d: lose-%d block not found" % (sid, n))


def lose_block_end(lines, start, sid):
    seen_dead = False
    for j in range(start, len(lines)):
        s = lines[j].strip()
        if s == "{fw_dead:":
            seen_dead = True
        elif seen_dead and s == "}":
            return j
    raise PatchError("sect%d: lose block unbalanced" % sid)


def branches_lines(var, le_list, targets):
    out = []
    if len(le_list) == 1:
        out.append("{%s <= %d:" % (var, le_list[0]))
        out.append("    -> sect%d" % targets[0])
        out.append("- else:")
        out.append("    -> sect%d" % targets[1])
        out.append("}")
    else:
        out.append("{")
        for hi, tgt in zip(le_list, targets):
            out.append("- %s <= %d:" % (var, hi))
            out.append("    -> sect%d" % tgt)
        out.append("- else:")
        out.append("    -> sect%d" % targets[-1])
        out.append("}")
    return out


def roll_block_span(lines, sid):
    ridx = None
    for i, ln in enumerate(lines):
        if ln.strip() == ROLL_LINE:
            ridx = i
            break
    if ridx is None:
        raise PatchError("sect%d: roll line not found" % sid)
    for j in range(ridx + 1, len(lines)):
        if lines[j].startswith("}"):
            return ridx, j
    raise PatchError("sect%d: roll conditional block not found" % sid)


def block_targets(lines, a, b):
    out = []
    for ln in lines[a:b + 1]:
        if ln.strip().startswith("//"):
            continue
        for m in DIVERT_RE.finditer(ln):
            out.append(int(m.group(1)))
    return out


def choice_lines(lines):
    out = []
    for i, ln in enumerate(lines):
        if CHOICE_RE.match(ln) and DIVERT_RE.search(ln):
            out.append(i)
    return out


def apply_before_lose(lines, ent, sid):
    start = find_lose_start(lines, ent["lose"], sid)
    new = [call_line(c, sid, ent["c"]) for c in ent["calls"]]
    lines[start:start] = new
    return True


def apply_replace_lose(lines, ent, sid):
    start = find_lose_start(lines, ent["lose"], sid)
    end = lose_block_end(lines, start, sid)
    new = [call_line(c, sid, ent["c"]) for c in ent["calls"]]
    lines[start:end + 1] = new
    return True


def apply_skill_rnt(lines, ent, sid):
    ridx, bend = roll_block_span(lines, sid)
    if block_targets(lines, ridx + 1, bend) != ent["targets"]:
        raise PatchError("sect%d: roll block targets drifted" % sid)
    new = ["-> fw_skill_test(roll, %d) -> // P2: skill-test sect%d"
           % (ent["kind"], sid)]
    new.extend(branches_lines("fw_skill_test_total", ent["le"], ent["targets"]))
    lines[ridx + 1:bend + 1] = new
    return True


def apply_skill_rounds(lines, ent, sid):
    ridx, bend = roll_block_span(lines, sid)
    if block_targets(lines, ridx + 1, bend) != ent["targets"]:
        raise PatchError("sect%d: rounds roll targets drifted" % sid)
    lo, hi = ent["rounds"]
    word = ent.get("round_word", "round")
    new = ["// P2: rounds-choice sect%d" % sid]
    for kind, _n in ent.get("ammo_fixed", []):
        new.append("-> fw_shoot(%d) -> // P2: sect%d ammo" % (kind, sid))
    new.append("~ fw_p2_rounds = 0")
    new.append("- (p2_r%d)" % sid)
    for k in range(lo, hi + 1):
        lab = "%d %s%s." % (k, word, "" if k == 1 else "s")
        new.append("+ [%s] **%s**<br>" % (lab, lab))
        new.append("    ~ fw_p2_rounds = %d" % k)
        new.append("    -> p2_r%d_done" % sid)
    new.append("- (p2_r%d_done)" % sid)
    if ent.get("ammo_kind"):
        new.append("-> fw_shoot_n(%d, fw_p2_rounds) -> // P2: sect%d ammo"
                   % (ent["ammo_kind"], sid))
    new.append(ROLL_LINE)
    new.append("-> fw_skill_test(roll, %d) -> // P2: skill-test sect%d"
               % (ent["kind"], sid))
    new.extend(branches_lines("fw_skill_test_total", ent["le"], ent["targets"]))
    lines[ridx:bend + 1] = new
    return True


def apply_thresh(lines, ent, sid):
    idxs = choice_lines(lines)
    if not idxs:
        raise PatchError("sect%d: thresh menu not found" % sid)
    for i in range(idxs[0], idxs[-1] + 1):
        if i not in idxs and lines[i].strip():
            raise PatchError("sect%d: non-choice line inside thresh menu" % sid)
    tgts = []
    for i in idxs:
        tgts.append(int(DIVERT_RE.search(lines[i]).group(1)))
    if tgts != ent["targets"]:
        raise PatchError("sect%d: thresh menu targets drifted" % sid)
    new = ["// P2: thresh-divert sect%d" % sid]
    new.extend(branches_lines(ent["expr"], ent["le"], ent["targets"]))
    lines[idxs[0]:idxs[-1] + 1] = new
    return True


def apply_hand117(lines, sid):
    ridx = None
    for i, ln in enumerate(lines):
        if ln.strip() == ROLL_LINE:
            ridx = i
            break
    if ridx is None:
        raise PatchError("sect117: roll line not found")
    ins = ridx + 1
    while ins < len(lines) and not lines[ins].strip():
        ins += 1
    ins += 1  # step past the draft loud pick line
    block = [
        "~ temp p2_loss = roll // P2: hand-rnt sect117",
        "{roll == 0:",
        "    ~ p2_loss = 10",
        "}",
        "~ fw_end = fw_end - p2_loss",
        "**You lose {p2_loss} ENDURANCE. (ENDURANCE: {fw_end})**",
        "~ check_death()",
        "{fw_dead:",
        "    -> game_over",
        "}",
    ]
    lines[ins:ins] = block
    return True


def apply_choice_op(lines, ent, sid):
    idxs = choice_lines(lines)
    ci = ent["choice"]
    if ci >= len(idxs):
        raise PatchError("sect%d: choice index missing" % sid)
    i = idxs[ci]
    m = CHOICE_RE.match(lines[i])
    indent, rest = m.group(1), m.group(2)
    if "->" not in rest:
        raise PatchError("sect%d: choice divert not on line" % sid)
    cut = rest.rfind("->")
    label, divert = rest[:cut].rstrip(), rest[cut:].strip()
    new = ["%s+ %s" % (indent, label)]
    for c in ent["calls"]:
        new.append("%s    %s choice%d"
                   % (indent, call_line(c, sid, ent["c"]), ci))
    new.append("%s    %s" % (indent, divert))
    lines[i:i + 1] = new
    return True


def apply_top(lines, calls, sid):
    todo_idxs = [i for i, ln in enumerate(lines) if "// TODO(" in ln]
    if not todo_idxs:
        raise PatchError("sect%d: top calls without TODO anchor" % sid)
    at = todo_idxs[-1] + 1
    lines[at:at] = calls
    return True


def apply_pick_one(lines, ent, sid):
    # Printed take-one offer: replace the single pure divert with
    # a choice menu; each leg runs its give calls then diverts
    # (the take-nothing leg carries no calls). Ported from
    # book02/tools/enrich_p2.py, final review (ah).
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip().startswith("-> sect")]
    if len(idxs) != 1:
        raise PatchError("sect%d: pick-one needs exactly 1 pure divert" % sid)
    i = idxs[0]
    m = DIVERT_RE.search(lines[i])
    if not m or int(m.group(1)) != ent["target"]:
        raise PatchError("sect%d: pick-one target drifted" % sid)
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    new = ["// P2: pick-one sect%d" % sid]
    for ch in ent["choices"]:
        new.append("%s+ [%s] **%s**<br>" % (indent, ch["label"], ch["label"]))
        for c in ch.get("calls", []):
            new.append("%s    %s" % (indent, call_line(c, sid, ent["c"])))
        new.append("%s    -> sect%d" % (indent, ent["target"]))
    lines[i:i + 1] = new
    return True


def apply_salt_gate(lines, sid):
    # Printed unless-possessed-Salt ENDURANCE loss (final review
    # (ah), sects 156/270): conditional loss block before the
    # final divert, after the coded drink offer in print order.
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip().startswith("-> sect")]
    if not idxs:
        raise PatchError("sect%d: salt-gate anchor not found" % sid)
    at = idxs[-1]
    indent = lines[at][:len(lines[at]) - len(lines[at].lstrip())]
    new = [
        "%s{ not (backpack_items ? Salt):" % indent,
        "%s    ~ fw_end = fw_end - 4 // P2: sect%d salt" % (indent, sid),
        "%s    {\" \"}**No Salt carried: lose 4 ENDURANCE. "
        "(ENDURANCE: {fw_end})**" % indent,
        "%s    ~ check_death()" % indent,
        "%s    {fw_dead:" % indent,
        "%s        -> game_over" % indent,
        "%s    }" % indent,
        "%s}" % indent,
    ]
    lines[at:at] = new
    return True


def apply_predivert(lines, ent, sid):
    idxs = [i for i, ln in enumerate(lines) if ln.strip().startswith("-> sect")]
    if not idxs:
        raise PatchError("sect%d: pre-divert anchor not found" % sid)
    at = idxs[-1]
    new = [call_line(c, sid, ent["c"]) for c in ent["calls"]]
    lines[at:at] = new
    return True


def remove_todos(lines, entries, sid):
    removed = 0
    classes = []
    for ent in entries:
        mech = CLS_TODO[ent["c"]]
        if mech not in classes:
            classes.append(mech)
    for mech in classes:
        todo = "// TODO(%s)" % mech
        hits = [i for i, ln in enumerate(lines) if ln.strip() == todo]
        for i in reversed(hits):
            del lines[i]
            removed += 1
    return removed


def process_knot(sid, text, entries):
    lines = text.split("\n")
    counts = collections.Counter()
    if any("// P2:" in ln for ln in lines):
        counts["already-applied"] += 1
        return text, counts
    if not entries:
        return text, counts
    # Structural replacements first (lose blocks, then skill blocks),
    # then choice transforms, then top/pre-divert call insertions.
    for ent in entries:
        if ent.get("op") == "before_lose":
            apply_before_lose(lines, ent, sid)
            counts["before-lose"] += 1
    for ent in entries:
        if ent.get("op") == "replace_lose":
            apply_replace_lose(lines, ent, sid)
            counts["replace-lose"] += 1
    for ent in entries:
        op = ent.get("op")
        if op == "skill_rnt":
            apply_skill_rnt(lines, ent, sid)
            counts["skill-rnt"] += 1
        elif op == "skill_rounds":
            apply_skill_rounds(lines, ent, sid)
            counts["skill-rounds"] += 1
        elif op == "thresh":
            apply_thresh(lines, ent, sid)
            counts["thresh-divert"] += 1
        elif op == "hand117":
            apply_hand117(lines, sid)
            counts["hand117"] += 1
    # Descending choice index: each transform moves the divert
    # off the choice line, shrinking choice_lines(), so later
    # (lower) indices must be applied first within one knot
    # (Books 2/3 shape; first needed here with multiple choice
    # ops in one knot, final review menus 193/237/243/292/332).
    choice_ops = [e for e in entries
                  if e.get("op") in ("choice", "pick_one")]
    choice_ops.sort(key=lambda e: -e.get("choice", 0))
    for ent in choice_ops:
        if ent.get("op") == "choice":
            apply_choice_op(lines, ent, sid)
            counts["choice-calls"] += 1
        else:
            apply_pick_one(lines, ent, sid)
            counts["pick-one"] += 1
    top_groups = [e for e in entries if e.get("op") == "top"]
    if top_groups:
        top_groups.sort(key=lambda e: e.get("seq", 10))
        calls = []
        for ent in top_groups:
            calls.extend(call_line(c, sid, ent["c"]) for c in ent["calls"])
        apply_top(lines, calls, sid)
        counts["top-calls"] += len(top_groups)
    for ent in entries:
        if ent.get("op") == "predivert":
            apply_predivert(lines, ent, sid)
            counts["predivert-calls"] += 1
        elif ent.get("op") == "salt_gate":
            apply_salt_gate(lines, sid)
            counts["salt-gate"] += 1
    removed = remove_todos(lines, entries, sid)
    counts["todo-removed"] += removed
    if not any("// P2:" in ln for ln in lines):
        # Verdict-only knot: leave the idempotency marker at the head.
        at = 1 if lines and lines[0].startswith("===") else 0
        lines.insert(at, "// P2: verdict-only sect%d" % sid)
        counts["verdict-only"] += 1
    return "\n".join(lines), counts


def todo_census(data):
    census = collections.Counter()
    for fname in CHUNKS:
        _head, spans = split_knots(data[fname])
        for sid, s, e in spans:
            for m in TODO_RE.finditer(data[fname][s:e]):
                census[m.group(1)] += 1
    return census


def main():
    try:
        data = load_chunks(FULL, CHUNKS)
        entries, by_sect = load_verdicts()
        validate_coverage(data, entries)
    except FileNotFoundError as exc:
        print("ERROR: missing file %s" % exc.filename, file=sys.stderr)
        return 1
    except PatchError as exc:
        print("ERROR: enrich_p2: %s" % exc, file=sys.stderr)
        return 1
    before = todo_census(data)
    applied = collections.Counter()
    try:
        for fname in CHUNKS:
            head, spans = split_knots(data[fname])
            knots = {}
            for sid, s, e in spans:
                new_text, counts = process_knot(sid, data[fname][s:e],
                                                by_sect.get(sid, []))
                knots[sid] = new_text
                applied.update(counts)
            out = [head]
            for sid, _s, _e in spans:
                out.append(knots[sid])
            data[fname] = "".join(out)
    except PatchError as exc:
        print("ERROR: enrich_p2: %s" % exc, file=sys.stderr)
        return 1
    save_chunks(FULL, data)
    after = todo_census(data)
    print("enrich_p2: TODOs remaining=%d classes=%s"
          % (sum(after.values()),
             ",".join("%s=%d" % (k, after[k]) for k in sorted(after)) or "none"))
    print("enrich_p2 applied: %s"
          % ",".join("%s=%d" % (k, applied[k]) for k in sorted(applied)) or "none")
    print("enrich_p2 before: %s"
          % ",".join("%s=%d" % (k, before[k]) for k in sorted(before)) or "none")
    return 1 if sum(after.values()) > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
