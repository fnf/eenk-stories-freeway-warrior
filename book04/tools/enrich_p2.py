#!/usr/bin/env python3
"""Phase 3 content enrichment for Book 4 (enrich_p2). Original code.

Real idempotent patcher applying book04/tools/verdicts_p2.json on top
of the Phase 2 structural (enrich_p1) draft chunks. Every remaining
TODO class (mech-item, mech-ammo, mech-skill, mech-water,
mech-medikit, mech-meal) is covered by a verdict row (sect + class +
coded/inert/deferred + short label); coded rows carry tunnel-call
or roll/threshold operations whose logic lives once in
book04/rules.ink (give/take tunnels with backpack/weapon maxima
loud refusals, ammo pouch give with all-or-nothing 40-weight
refusal, shooting tunnels via toolkit can_fire/fire_weapon,
offer-meal/drink tunnels wrapping the toolkit helpers exactly,
spend-only medikit, fw_restore_end for the printed restore sects,
and one fw_skill_test tunnel receiving the pick the caller rolls,
the roll_rnt token staying at each call site as in the Phase 2
forms). Inert/deferred rows remove their TODO with no code.

Book 4 shapes (decisions.log (h)): the remaining mech-skill rolls
are RNT+skill totals through fw_skill_test (skill_rnt, replacing
the draft pure-pick blocks whose thresholds read the printed
totals), plus one self-report threshold menu coded as a conditional
divert on the printed total (sect45 thresh, untodoed hand-over;
review round (k) adds sects 120/310/323, the same shape missed
at the port - Field Craft + Perception totals, no RNT pick).
New ops versus Book 3's pass: before_roll (one coded row: the
sect330 fw_take_pack(2) HE-grenade use inserted immediately
before the retained roll line; review round (l) corrected an
earlier claim of named-kind firings at sects 81/82/330 - those
successor charges were removed as double-charges in round (j))
and pick_one menus for the two optional-refill sects
(76 free refill; 211 restore-3 in both legs, refill only on the
refill leg). All other ops are Book 3's shapes, table-driven from
the verdicts file. Deferred families, per the Book 2/3 precedent:
relevant-rounds firings with no determinable weapon kind on any
path (16 rows, plus 2 fire-kind-unspecified rows), the
sect177 weapon-adjustment bonus leg (its Shooting base roll is
coded kind 1 in review round (j); the +2 'using a rifle or
machine pistol' leg keys on an unrecorded weapon in hand, so no
kind codes it), the sect283 throw-a-close-weapon choice
(kind unspecified), and the sect11 conditional Medi-kit use
(optional, at-least-three-units gate, and a restore amount its
own footnote leaves as two reasonable readings). Naming a weapon
kind in the sect itself (explicit calibre/count deductions, a
rifle/shotgun/pistol/Beretta/Brushmaster firing) codes its charge
at that sect. Loot lists code only LIST-member items/weapons/
ammunition/consumables of a TODO'd class through the give tunnels
(maxima refusals loud); unlisted loot is inert unlisted-item.
Untodoed rows carried here (Phase 2 hand-overs, plus review
round (j)): sect45 thresh, sects 120/310/323 thresh (round (k)),
sects 31/169 skill totals the draft
left as pure picks, sect270 predecessor-menu firings,
sect55 Plastic Tube inert verdict, sects 1/84/329 digit-prose
inert verdicts, sect253 restore-3, and the remaining printed
restore-ENDURANCE sects 150/211/229. Atropine is narrative-only
(decisions.log (h)): both pickup sects print that no Action Chart
record is needed, and no choice gates on possessing it, so it
carries no state and no LIST code.

Idempotent: knots carrying a // P2: marker are skipped untouched
(the Phase 2 pass skips them too), so running this pass twice is
identical, and draft --force then enrich_p1 then this pass
reproduces the same chunks. Coverage is validated before any
write: an input TODO with no verdict row fails loud and saves
nothing. No book text is embedded here or in the verdicts file
(section numbers, counts, identifiers and numeric game data only).

Run from the repo root with no args, as
``python book04/tools/enrich_p2.py`` (build.py step, after p1).
"""
import collections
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

TODO_RE = re.compile(r"// TODO\(([^)]+)\)")
CHOICE_RE = re.compile(r"^(\s*)\+\s+(.*)$")
DIVERT_RE = re.compile(r"->\s*sect(\d+)")
ROLL_LINE = "~ temp roll = roll_rnt()"
COMBAT_LINE_RE = re.compile(r"^(\s*)->\s*combat\(")

CLS_TODO = {  # verdict class -> draft TODO class
    "item": "mech-item", "ammo": "mech-ammo", "skill": "mech-skill",
    "water": "mech-water", "medikit": "mech-medikit", "meal": "mech-meal",
    "hand-rnt": "hand-rnt", "nav-mech": "nav-mech",
    "temp-mods": "temp-mods", "endurance": "mech-endurance",
}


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


def validate_coverage(data, entries):
    have = {(e["s"], e["c"]) for e in entries}
    missing = []
    for fname in CHUNKS:
        _head, spans = split_knots(data[fname])
        for sid, s, e in spans:
            if "// P2:" in data[fname][s:e]:
                continue  # already applied (idempotent rerun)
            for m in TODO_RE.finditer(data[fname][s:e]):
                cls = [k for k, v in CLS_TODO.items() if v == m.group(1)]
                if not cls or (sid, cls[0]) not in have:
                    missing.append("sect%d %s" % (sid, m.group(1)))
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
        if ln.strip() == want and "// P1:" not in ln:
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


def menu_span(lines, sid):
    idxs = choice_lines(lines)
    if not idxs:
        raise PatchError("sect%d: choice menu not found" % sid)
    for i in range(idxs[0], idxs[-1] + 1):
        if i not in idxs and lines[i].strip():
            raise PatchError("sect%d: non-choice line inside menu" % sid)
    tgts = [int(DIVERT_RE.search(lines[i]).group(1)) for i in idxs]
    return idxs, tgts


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


def rounds_menu_lines(ent, sid):
    lo, hi = ent["rounds"]
    if not (1 <= lo <= hi <= 8):
        raise PatchError(
            "sect%d: rounds menu %d..%d outside fw_shoot_n 1..8 "
            "charging bound" % (sid, lo, hi))
    word = ent.get("round_word", "round")
    new = ["// P2: rounds-choice sect%d" % sid, "~ fw_p2_rounds = 0",
           "- (p2_r%d)" % sid]
    for k in range(lo, hi + 1):
        lab = "%d %s%s." % (k, word, "" if k == 1 else "s")
        new.append("+ [%s] **%s**<br>" % (lab, lab))
        new.append("    ~ fw_p2_rounds = %d" % k)
        new.append("    -> p2_r%d_done" % sid)
    new.append("- (p2_r%d_done)" % sid)
    return new


def apply_rounds_thresh(lines, ent, sid):
    idxs, tgts = menu_span(lines, sid)
    if tgts != ent["targets"]:
        raise PatchError("sect%d: rounds-thresh menu targets drifted" % sid)
    new = rounds_menu_lines(ent, sid)
    new.append("-> fw_shoot_n(%d, fw_p2_rounds) -> // P2: sect%d ammo"
               % (ent["ammo_kind"], sid))
    new.extend(branches_lines(ent["expr"], ent["le"], ent["targets"]))
    lines[idxs[0]:idxs[-1] + 1] = new
    return True


def apply_skill_rounds_loop(lines, ent, sid):
    # Unbounded rounds-wished menu: an increment choice loops, a stop
    # choice falls through (no printed bound is invented).
    idxs, tgts = menu_span(lines, sid)
    if tgts != ent["targets"]:
        raise PatchError("sect%d: rounds-loop menu targets drifted" % sid)
    new = ["// P2: rounds-choice sect%d" % sid,
           "~ fw_p2_rounds = 0",
           "- (p2_r%d)" % sid,
           '{" "}**Rounds wished: {fw_p2_rounds}.**',
           "+ [Discharge one more round.] **Discharge one more round.**<br>",
           "    ~ fw_p2_rounds = fw_p2_rounds + 1",
           "    -> p2_r%d" % sid,
           "+ [Stop firing.] **Stop firing.**<br>",
           "    -> p2_r%d_done" % sid,
           "- (p2_r%d_done)" % sid,
           ROLL_LINE,
           "-> fw_skill_test(roll, %d) -> // P2: skill-test sect%d"
           % (ent["kind"], sid)]
    new.extend(branches_lines("fw_skill_test_total", ent["le"], ent["targets"]))
    lines[idxs[0]:idxs[-1] + 1] = new
    return True


def apply_thresh(lines, ent, sid):
    idxs, tgts = menu_span(lines, sid)
    if tgts != ent["targets"]:
        raise PatchError("sect%d: thresh menu targets drifted" % sid)
    new = ["// P2: thresh-divert sect%d" % sid]
    new.extend(branches_lines(ent["expr"], ent["le"], ent["targets"]))
    lines[idxs[0]:idxs[-1] + 1] = new
    return True


def apply_nav_cond(lines, ent, sid):
    idxs, tgts = menu_span(lines, sid)
    if tgts != ent["targets"]:
        raise PatchError("sect%d: nav-cond menu targets drifted" % sid)
    if len(ent["targets"]) != 2:
        raise PatchError("sect%d: nav-cond needs exactly 2 targets" % sid)
    new = ["// P2: nav-gate sect%d" % sid,
           "{%s:" % ent["cond"],
           "    -> sect%d" % ent["targets"][0],
           "- else:",
           "    -> sect%d" % ent["targets"][1],
           "}"]
    lines[idxs[0]:idxs[-1] + 1] = new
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


def apply_choice_body(lines, ent, sid):
    # Like apply_choice_op but for menus whose divert sits in
    # the choice BODY on the following indented line (sect61
    # holding menu): insert the calls between label and divert.
    idxs = [i for i, ln in enumerate(lines) if CHOICE_RE.match(ln)]
    ci = ent["choice"]
    if ci >= len(idxs):
        raise PatchError("sect%d: choice-body index missing" % sid)
    i = idxs[ci]
    indent = CHOICE_RE.match(lines[i]).group(1)
    if "->" in lines[i]:
        raise PatchError("sect%d: choice-body wants a body divert" % sid)
    j = i + 1
    while j < len(lines) and not lines[j].strip():
        j += 1
    if j >= len(lines) or not DIVERT_RE.search(lines[j]):
        raise PatchError("sect%d: choice-body divert not found" % sid)
    new = ["%s    %s" % (indent, call_line(c, sid, ent["c"]))
           for c in ent["calls"]]
    lines[j:j] = new
    return True


def apply_gate_choice(lines, ent, sid):
    idxs = choice_lines(lines)
    ci = ent["choice"]
    if ci >= len(idxs):
        raise PatchError("sect%d: gate choice index missing" % sid)
    if ent.get("targets"):
        tgts = [int(DIVERT_RE.search(lines[i]).group(1)) for i in idxs]
        if tgts != ent["targets"]:
            raise PatchError("sect%d: gate-choice targets drifted" % sid)
    i = idxs[ci]
    m = CHOICE_RE.match(lines[i])
    indent, rest = m.group(1), m.group(2)
    if rest.startswith("{"):
        raise PatchError("sect%d: gate choice already gated" % sid)
    lines[i] = "%s+ {%s} %s" % (indent, ent["cond"], rest)
    return True


def apply_top(lines, calls, sid):
    todo_idxs = [i for i, ln in enumerate(lines) if "// TODO(" in ln]
    if todo_idxs:
        at = todo_idxs[-1] + 1
    else:
        # Phase 4 untodoed mechanics: no TODO anchor in the fresh
        # draft. Anchor before the final pure sect divert, else
        # before the first choice line, else at the knot end.
        div_idxs = [i for i, ln in enumerate(lines)
                    if ln.strip().startswith("-> sect")]
        if div_idxs:
            at = div_idxs[-1]
        else:
            ch_idxs = choice_lines(lines)
            if ch_idxs:
                at = ch_idxs[0]
            else:
                raise PatchError("sect%d: top calls without anchor" % sid)
    lines[at:at] = calls
    return True


def apply_after_lose(lines, calls, sid, lose_n):
    """Insert calls immediately after the draft lose-N block, so a
    sect whose printed order is lose-first, effect-second executes
    in print order (sects 8/27/107; the sect103 pattern generalised
    from a replaced lose block to a following top call)."""
    start = find_lose_start(lines, lose_n, sid)
    end = lose_block_end(lines, start, sid)
    lines[end + 1:end + 1] = calls
    return True


def apply_before_roll(lines, ent, sid):
    idxs = [i for i, ln in enumerate(lines) if ln.strip() == ROLL_LINE]
    if len(idxs) != 1:
        raise PatchError("sect%d: before-roll needs exactly 1 roll line" % sid)
    new = [call_line(c, sid, ent["c"]) for c in ent["calls"]]
    lines[idxs[0]:idxs[0]] = new
    return True


def apply_branch_call(lines, ent, sid):
    # Insert calls in the else leg diverting to ent["target"]
    # (predecessor-determined firing charge, e.g. sect197).
    want = "-> sect%d" % ent["target"]
    hits = [i for i, ln in enumerate(lines)
            if ln.strip() == want and i > 0
            and lines[i - 1].strip() == "- else:"]
    if len(hits) != 1:
        raise PatchError("sect%d: branch-call target sect%d hits=%d"
                         % (sid, ent["target"], len(hits)))
    i = hits[0]
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    new = ["%s%s" % (indent, call_line(c, sid, ent["c"]))
           for c in ent["calls"]]
    lines[i:i] = new
    return True


ERASE_ITEMS = [(1, "Solar Torch"), (2, "HE Grenade"), (3, "Binoculars"),
               (4, "Compass"), (5, "CB Radio"), (6, "Signal Flare"),
               (7, "Flexible Saw"), (8, "Geiger Counter"), (9, "Rope"),
               (10, "Telescope"), (11, "Welding Torch"),
               (12, "Oxyacetylene"), (13, "Siren"),
               (14, "Leviathan Missile"), (15, "Bolt Cutters"),
               (16, "Fire Extinguisher"), (17, "Box of Matches")]
ERASE_IDS = {1: "SolarTorch", 2: "HEGrenade", 3: "Binoculars",
             4: "Compass", 5: "CBRadio", 6: "SignalFlare",
             7: "FlexibleSaw", 8: "GeigerCounter", 9: "Rope",
             10: "Telescope", 11: "WeldingTorch", 12: "Oxyacetylene",
             13: "Siren", 14: "LeviathanMissile", 15: "BoltCutters",
             16: "FireExtinguisher", 17: "BoxOfMatches"}


def apply_erase_one(lines, ent, sid):
    # Printed erase-one-item-of-choice (sect139): menu of the
    # carried Backpack LIST items, take-nothing leg only when
    # no LIST item is carried (Meals are counted items, not
    # LIST members, and must not hide the fallback leg).
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip().startswith("-> sect")]
    if len(idxs) != 1:
        raise PatchError("sect%d: erase-one needs exactly 1 pure divert"
                         % sid)
    i = idxs[0]
    m = DIVERT_RE.search(lines[i])
    if not m or int(m.group(1)) != ent["target"]:
        raise PatchError("sect%d: erase-one target drifted" % sid)
    indent = lines[i][:len(lines[i]) - len(lines[i].lstrip())]
    new = ["// P2: erase-one sect%d" % sid]
    for code, name in ERASE_ITEMS:
        lab = "Erase the %s." % name
        new.append("%s+ {backpack_items ? %s} [%s] **%s**<br>"
                   % (indent, ERASE_IDS[code], lab, lab))
        new.append("%s    %s" % (indent, call_line(
            ["fw_take_pack", [code]], sid, ent["c"])))
        new.append("%s    -> sect%d" % (indent, ent["target"]))
    lab = "Erase nothing (no Backpack item carried)."
    new.append("%s+ {backpack_count() - meals == 0} [%s] **%s**<br>"
               % (indent, lab, lab))
    new.append("%s    -> sect%d" % (indent, ent["target"]))
    lines[i:i + 1] = new
    return True


def apply_give_all_9mm(lines, ent, sid):
    # Deduct the entire 9mm holding (sect229 give-all leg):
    # loud count, then the holding goes to zero.
    todo_idxs = [i for i, ln in enumerate(lines) if "// TODO(" in ln]
    if todo_idxs:
        at = todo_idxs[-1] + 1
    else:
        at = 1 if lines and lines[0].startswith("===") else 0
    new = ["~ temp p2_given_9mm = ammo_9mm // P2: sect%d ammo" % sid,
           "~ ammo_9mm = 0 // P2: sect%d ammo" % sid,
           '{" "}**All 9mm ammunition given away: {p2_given_9mm} rounds. '
           '9mm ammunition: {ammo_9mm}.** // P2: sect%d ammo' % sid]
    lines[at:at] = new
    return True


def apply_pick_one(lines, ent, sid):
    # Printed take-one offer: replace the single pure divert with
    # a choice menu; each leg runs its give calls then diverts
    # (the take-nothing leg carries no calls).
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


def insert_before_first_choice(lines, menu_lines, sid):
    # Insert a choice menu immediately before the knot's first
    # (divert-bearing) choice line; the menu legs divert to a
    # stitch gather that falls through to the original menu.
    idxs = choice_lines(lines)
    if not idxs:
        raise PatchError("sect%d: pre-choice menu without choices" % sid)
    at = idxs[0]
    indent = CHOICE_RE.match(lines[at]).group(1)
    out = []
    for ln in menu_lines:
        out.append("%s%s" % (indent, ln) if ln.startswith("+") else ln)
    out.append("%s- (p2_pre%d)" % (indent, sid))
    lines[at:at] = out
    return True


def apply_pick_one_prechoice(lines, ent, sid):
    # Take-one offer in a knot ending in a choice menu (sects
    # 82/320): the pick-one menu is inserted before the existing
    # choices; every leg converges on the stitch gather.
    menu = ["// P2: pick-one-prechoice sect%d" % sid]
    for ch in ent["choices"]:
        menu.append("+ [%s] **%s**<br>" % (ch["label"], ch["label"]))
        for c in ch.get("calls", []):
            menu.append("    %s" % call_line(c, sid, ent["c"]))
        menu.append("    -> p2_pre%d" % sid)
    insert_before_first_choice(lines, menu, sid)
    return True


def apply_erase_one_before_choices(lines, ent, sid):
    # Printed erase-one-item-of-choice before a choice menu
    # (sect54): menu of the carried Backpack LIST items, legs
    # converging on the stitch before the original choices.
    menu = ["// P2: erase-one-before-choices sect%d" % sid]
    for code, name in ERASE_ITEMS:
        lab = "Erase the %s." % name
        menu.append("+ {backpack_items ? %s} [%s] **%s**<br>"
                    % (ERASE_IDS[code], lab, lab))
        menu.append("    %s" % call_line(
            ["fw_take_pack", [code]], sid, ent["c"]))
        menu.append("    -> p2_pre%d" % sid)
    lab = "Erase nothing (no Backpack item carried)."
    menu.append("+ {backpack_count() - meals == 0} [%s] **%s**<br>"
                % (lab, lab))
    menu.append("    -> p2_pre%d" % sid)
    insert_before_first_choice(lines, menu, sid)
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
    # Structural replacements first (lose blocks, then roll/menu
    # blocks), then choice transforms, then top/pre-divert calls,
    # then combat-flag set/clear wraps.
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
        elif op == "rounds_thresh":
            apply_rounds_thresh(lines, ent, sid)
            counts["rounds-thresh"] += 1
        elif op == "skill_rounds_loop":
            apply_skill_rounds_loop(lines, ent, sid)
            counts["skill-rounds-loop"] += 1
        elif op == "thresh":
            apply_thresh(lines, ent, sid)
            counts["thresh-divert"] += 1
        elif op == "nav_cond":
            apply_nav_cond(lines, ent, sid)
            counts["nav-cond"] += 1
        elif op == "before_roll":
            apply_before_roll(lines, ent, sid)
            counts["before-roll"] += 1
        elif op == "branch_call":
            apply_branch_call(lines, ent, sid)
            counts["branch-call"] += 1
        elif op == "give_all_9mm":
            apply_give_all_9mm(lines, ent, sid)
            counts["give-all-9mm"] += 1
    # Descending choice index: each transform moves the divert
    # off the choice line, shrinking choice_lines(), so later
    # (lower) indices must be applied first within one knot.
    choice_ops = [e for e in entries
                  if e.get("op") in ("choice", "choice_body")]
    choice_ops.sort(key=lambda e: -e.get("choice", 0))
    for ent in choice_ops:
        if ent.get("op") == "choice":
            apply_choice_op(lines, ent, sid)
            counts["choice-calls"] += 1
        else:
            apply_choice_body(lines, ent, sid)
            counts["choice-body-calls"] += 1
    for ent in entries:
        if ent.get("op") == "gate_choice":
            apply_gate_choice(lines, ent, sid)
            counts["gate-choice"] += 1
    for ent in entries:
        if ent.get("op") == "pick_one":
            apply_pick_one(lines, ent, sid)
            counts["pick-one"] += 1
        elif ent.get("op") == "erase_one":
            apply_erase_one(lines, ent, sid)
            counts["erase-one"] += 1
        elif ent.get("op") == "pick_one_prechoice":
            apply_pick_one_prechoice(lines, ent, sid)
            counts["pick-one-prechoice"] += 1
        elif ent.get("op") == "erase_one_before_choices":
            apply_erase_one_before_choices(lines, ent, sid)
            counts["erase-one-before-choices"] += 1
    top_groups = [e for e in entries if e.get("op") == "top"]
    if top_groups:
        top_groups.sort(key=lambda e: e.get("seq", 10))
        calls = []
        for ent in top_groups:
            calls.extend(call_line(c, sid, ent["c"]) for c in ent["calls"])
            if ent.get("restore_after"):
                n = ent["restore_after"]
                calls.append("-> fw_restore_end(%d) -> // P2: sect%d endurance" % (n, sid))
                calls.append("~ check_death()")
                calls.append("{fw_dead:")
                calls.append("    -> game_over")
                calls.append("}")
        apply_top(lines, calls, sid)
        counts["top-calls"] += len(top_groups)
    after_lose_groups = [e for e in entries if e.get("op") == "after_lose"]
    if after_lose_groups:
        after_lose_groups.sort(key=lambda e: e.get("seq", 10))
        loses = {e.get("lose") for e in after_lose_groups}
        if len(loses) != 1 or None in loses:
            raise PatchError("sect%d: after-lose group lose amounts %s"
                             % (sid, sorted(str(x) for x in loses)))
        calls = []
        for ent in after_lose_groups:
            calls.extend(call_line(c, sid, ent["c"]) for c in ent["calls"])
        apply_after_lose(lines, calls, sid, loses.pop())
        counts["after-lose-calls"] += len(after_lose_groups)
    for ent in entries:
        if ent.get("op") == "predivert":
            apply_predivert(lines, ent, sid)
            counts["predivert-calls"] += 1
    removed = remove_todos(lines, entries, sid)
    counts["todo-removed"] += removed
    if not any("// P2:" in ln for ln in lines):
        # Verdict-only (or gate-only) knot: leave the idempotency
        # marker at the head.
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
