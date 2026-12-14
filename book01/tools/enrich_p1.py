#!/usr/bin/env python3
"""Phase 1 structural enrichment for Book 1 (enrich_p1). Original code.

Real idempotent patcher for the draft chunks (decisions.log (j)-(q)):
temp-mod set/clear around combat calls, hand-RNT roll coding
(printed skill sums / thresholds replacing placeholder plain rolls
and generic menus), nav-mech gates (conditional diverts for
possess-facts, gated-choice prefixes for wish/item options, and the
sect113 last-combat-loss gate backed by a combat-call tracker wrap),
and 1-link-other verdict removals. Phase 2 classes (mech-item,
mech-ammo, mech-water, mech-medikit, mech-meal, and mech-skill with
no hand-rnt roll) are left untouched, except the mech-skill dedupe
for rolls coded here (same printed roll, coded once).

Every transform is keyed by section number with numbers and code
identifiers only (no book text is embedded here; label text already
present in the draft chunks is moved mechanically, never copied
into this file). Transforms carry P1 markers or exact-match guards,
so running this pass twice produces identical output, and running
draft --force then this pass reproduces the same chunks. Sect117 is
an explicit deferral (decisions.log (m)): its placeholder and
TODO(hand-rnt) are left untouched.

Run from the repo root with no args, as
``python book01/tools/enrich_p1.py`` (build.py step).
"""
import collections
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

TODO_RE = re.compile(r"// TODO\(([^)]+)\)")
COMBAT_LINE_RE = re.compile(r"^(\s*)->\s*combat\(")
CHOICE_RE = re.compile(r"^(\s*)\+\s+(.*)$")
DIVERT_RE = re.compile(r"->\s*sect(\d+)")
BOLD_LABEL_RE = re.compile(r"\*\*(.+)\*\*\s*->\s*sect\d+\s*$")

MISSILE_GATE = "missile_weapon_count() > 0"
CLOSE_GATE = "close_weapon_count() > 0"

# sect -> (temp_cs_mod value, temp_cs_mod_rounds; 0 rounds = whole combat)
TEMP_MODS = {
    32: (-3, 0),
    83: (2, 0),
    142: (-2, 1),
    259: (-4, 0),
    306: (2, 0),
}

# Hand-RNT menu sects: printed roll replaces the draft menu.
# "expr" is the full roll expression; "adjust" is an optional
# (condition, amount) added to the pick when the condition holds;
# "le" holds cumulative upper bounds for the conditional diverts;
# "compare" (sect34 only) is the skill expression the plain pick is
# compared against instead of numeric bounds.
HAND_MENU = {
    34: {"expr": "roll_rnt()", "compare": "fw_perception",
         "targets": [232, 309]},
    108: {"expr": "roll_rnt() + fw_shooting", "le": [9],
          "targets": [340, 302]},
    145: {"expr": "roll_rnt() + fw_shooting", "le": [9],
          "targets": [349, 229]},
    155: {"expr": "roll_rnt() + fw_driving", "le": [9],
          "targets": [76, 244]},
    166: {"expr": "roll_rnt() + fw_stealth_eff()", "le": [5, 10],
          "targets": [301, 78, 213]},
    173: {"expr": "roll_rnt()", "adjust": ("fw_end >= 19", 2), "le": [4],
          "targets": [225, 202]},
    177: {"expr": "roll_rnt() + fw_shooting + fw_stealth_eff()", "le": [9],
          "targets": [49, 348]},
    178: {"expr": "roll_rnt() + fw_driving + fw_stealth_eff()",
          "le": [7, 13], "targets": [326, 104, 21]},
    211: {"expr": "roll_rnt() + fw_fieldcraft + fw_perception",
          "le": [12], "targets": [155, 46]},
    227: {"expr": "roll_rnt() + fw_driving + fw_perception",
          "le": [10, 14], "targets": [323, 263, 69]},
    230: {"expr": "roll_rnt() + fw_driving", "le": [8],
          "targets": [345, 95]},
    268: {"expr": "roll_rnt() + fw_shooting", "le": [9],
          "targets": [172, 23]},
    284: {"expr": "roll_rnt() + fw_stealth_eff()", "le": [9],
          "targets": [265, 289]},
    298: {"expr": "roll_rnt() + fw_driving", "le": [10],
          "targets": [76, 244]},
    329: {"expr": "roll_rnt()",
          "adjust": ("fw_shooting + fw_stealth_eff() + fw_perception >= 9", 2),
          "le": [3, 6], "targets": [191, 293, 168]},
}
# Same printed roll carried a mech-skill TODO: coded once above, so
# both markers go (decisions.log (m) dedupe rule).
HAND_DEDUPE_MECH_SKILL = [34, 108, 145, 155, 166, 177, 178, 227, 230,
                          268, 284, 298, 329]
# Sect92 tiered loss windows (lo bound is the previous hi + 1).
HAND92_TIERS = [(3, 2), (6, 3), (9, 4)]
HAND92_TARGET = 188
# Sect117: explicit deferral, see decisions.log (m). Untouched here.
HAND_DEFERRED = [117]

# Nav-mech possess-fact conditional diverts: sect -> (condition,
# [then target, else target]). The PAIR sentinel means the
# either-of-two-items temp-flag block emitted by nav_divert_block.
PAIR_TELESCOPE_BINOCULARS = "PAIR_TELESCOPE_BINOCULARS"
NAV_DIVERT = {
    51: (MISSILE_GATE, [130, 212]),
    65: ("backpack_items ? CBRadio", [116, 99]),
    68: (MISSILE_GATE, [135, 288]),
    70: (MISSILE_GATE, [292, 238]),
    74: ("backpack_items ? CBRadio", [253, 158]),
    76: ("missile_weapons ? Pistol", [287, 32]),
    94: ("backpack_items ? Rope", [181, 246]),
    99: ("backpack_items ? HEGrenade", [276, 311]),
    100: ("backpack_items ? CBRadio", [304, 73]),
    116: (MISSILE_GATE, [143, 183]),
    196: (PAIR_TELESCOPE_BINOCULARS, [34, 147]),
    203: (MISSILE_GATE, [130, 71]),
    235: ("backpack_items ? SolarTorch", [24, 117]),
    247: ("missile_weapons ? Shotgun", [37, 208]),
    248: ("backpack_items ? CBRadio", [116, 99]),
    262: (MISSILE_GATE, [132, 250]),
    347: (PAIR_TELESCOPE_BINOCULARS, [11, 33]),
}
# Nav-mech wish/item gated menu choices: sect -> {choice index:
# gate condition}. Ungated choices stay unconditional.
NAV_GATE = {
    28: {0: "can_fire(4)"},
    46: {0: "backpack_items ? Binoculars"},
    53: {0: MISSILE_GATE, 1: CLOSE_GATE},
    57: {0: MISSILE_GATE},
    114: {0: MISSILE_GATE},
    128: {0: MISSILE_GATE},
    239: {0: "backpack_items ? FlexibleSaw",
          1: "backpack_items ? SignalFlare"},
    281: {0: MISSILE_GATE},
    290: {0: MISSILE_GATE},
    307: {0: MISSILE_GATE},
    309: {0: MISSILE_GATE},
    320: {0: "can_fire(3)"},
    322: {0: MISSILE_GATE},
}
# Sect113 loss-amount gate (decisions.log (l) N3).
NAV113_SID = 113
NAV113_TARGETS = [97, 245]

# 1-link-other verdicts: inert divert, TODO removed by verdict only
# (decisions.log (n) appendix). No code change in these sects.
LINK1_VERDICT_SECTS = [7, 9, 20, 54, 79, 85, 98, 111, 134, 152, 162,
                       163, 180, 191, 198, 202, 216, 221, 240, 255,
                       269, 303, 314, 331, 346]


class PatchError(Exception):
    pass


def find_choice_lines(lines):
    """Indices of menu choice lines in a knot, in order."""
    out = []
    for i, ln in enumerate(lines):
        if CHOICE_RE.match(ln) and DIVERT_RE.search(ln):
            out.append(i)
    return out


def choice_targets(lines, idxs):
    tgts = []
    for i in idxs:
        m = DIVERT_RE.search(lines[i])
        tgts.append(int(m.group(1)))
    return tgts


def choice_range_check(lines, idxs, sid):
    """The choice lines must span one contiguous block (blanks ok)."""
    if not idxs:
        raise PatchError("sect%d: no choice lines found" % sid)
    for i in range(idxs[0], idxs[-1] + 1):
        if i in idxs:
            continue
        if lines[i].strip():
            raise PatchError("sect%d: non-choice line inside menu" % sid)


def remove_todo(lines, cls, sid, expect):
    """Drop the top-level // TODO(cls) line; fail loud if expected."""
    todo = "// TODO(%s)" % cls
    hits = [i for i, ln in enumerate(lines) if ln.strip() == todo]
    if not hits and expect:
        raise PatchError("sect%d: expected %s line missing" % (sid, todo))
    for i in reversed(hits):
        del lines[i]
    return len(hits)


def wrap_combat_loss_tracker(lines):
    """Wrap every combat() call with last-combat-loss tracking.

    Idempotent: a call already preceded (within the previous
    three lines, allowing temp-mod set lines between) by the P1
    before-marker is left alone. Returns number of calls wrapped this run.
    """
    out = []
    wrapped = 0
    for ln in lines:
        m = COMBAT_LINE_RE.match(ln)
        already = any("P1: combat-loss before" in ln for ln in out[-3:])
        if m and not already:
            indent = m.group(1)
            out.append("%s~ fw_combat_end_before = fw_end "
                       "// P1: combat-loss before" % indent)
            out.append(ln)
            out.append("%s~ fw_last_combat_loss = "
                       "fw_combat_end_before - fw_end "
                       "// P1: combat-loss after" % indent)
            wrapped += 1
        else:
            out.append(ln)
    lines[:] = out
    return wrapped


def apply_temp_mod(lines, sid):
    """Set/clear temp_cs_mod around the sect's combat call."""
    if sid not in TEMP_MODS:
        return False
    if any("P1: temp-mod set" in ln for ln in lines):
        return False
    val, rounds = TEMP_MODS[sid]
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 1:
        raise PatchError("sect%d: temp-mod needs exactly 1 combat call" % sid)
    i = idxs[0]
    indent = COMBAT_LINE_RE.match(lines[i]).group(1)
    set_lines = ["%s~ temp_cs_mod = %d // P1: temp-mod set" % (indent, val)]
    clear_lines = ["%s~ temp_cs_mod = 0 // P1: temp-mod clear" % indent]
    if rounds:
        set_lines.append("%s~ temp_cs_mod_rounds = %d "
                         "// P1: temp-mod rounds" % (indent, rounds))
        clear_lines.append("%s~ temp_cs_mod_rounds = 0 "
                           "// P1: temp-mod rounds clear" % indent)
    lines[i:i] = set_lines
    lines[i + 1 + len(set_lines):i + 1 + len(set_lines)] = clear_lines
    return True


def branches_block(spec):
    """Conditional-divert block for a hand entry (no prose)."""
    tgts = spec["targets"]
    out = []
    if "compare" in spec:
        out.append("{roll <= %s:" % spec["compare"])
        out.append("    -> sect%d" % tgts[0])
        out.append("- else:")
        out.append("    -> sect%d" % tgts[1])
        out.append("}")
        return out
    his = spec["le"]
    if len(his) == 1:
        out.append("{roll <= %d:" % his[0])
        out.append("    -> sect%d" % tgts[0])
        out.append("- else:")
        out.append("    -> sect%d" % tgts[1])
        out.append("}")
    else:
        out.append("{")
        for hi, tgt in zip(his, tgts):
            out.append("- roll <= %d:" % hi)
            out.append("    -> sect%d" % tgt)
        out.append("- else:")
        out.append("    -> sect%d" % tgts[-1])
        out.append("}")
    return out


def hand_menu_block(lines, idxs, spec, sid):
    """Label prose lines (moved from the draft menu) plus roll block."""
    out = ["// P1: hand-rnt sect%d" % sid]
    for i in idxs:
        m = BOLD_LABEL_RE.search(lines[i])
        if not m:
            raise PatchError("sect%d: choice label not found" % sid)
        out.append("**%s**" % m.group(1))
    out.append("~ temp roll = %s" % spec["expr"])
    if "adjust" in spec:
        cond, amt = spec["adjust"]
        out.append("{%s:" % cond)
        out.append("    ~ roll = roll + %d" % amt)
        out.append("}")
    out.append("**You pick {roll}.**")
    out.extend(branches_block(spec))
    return out


def apply_hand_menu(lines, sid):
    spec = HAND_MENU.get(sid)
    if spec is None:
        return False
    if any("P1: hand-rnt sect%d" % sid in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != spec["targets"]:
        raise PatchError("sect%d: hand menu targets drifted" % sid)
    block = hand_menu_block(lines, idxs, spec, sid)
    lines[idxs[0]:idxs[-1] + 1] = block
    return True


def lose_block(n):
    """Draft-style loud END loss lines for n points (engine template)."""
    return [
        "    ~ fw_end = fw_end - %d" % n,
        "    **You lose %d ENDURANCE. (ENDURANCE: {fw_end})**" % n,
        "    ~ check_death()",
        "    {fw_dead:",
        "        -> game_over",
        "    }",
    ]


def apply_hand92(lines, sid):
    if sid != 92:
        return False
    if any("P1: hand-rnt tiered" in ln for ln in lines):
        return False
    start = None
    for i, ln in enumerate(lines):
        if ln.strip() == "{roll >= 0:":
            start = i
            break
    if start is None:
        raise PatchError("sect92: draft conditional block not found")
    depth = 0
    end = None
    for j in range(start, len(lines)):
        s = lines[j].strip()
        if s.startswith("{"):
            depth += 1
        elif s == "}":
            depth -= 1
            if depth == 0:
                end = j
                break
    if end is None:
        raise PatchError("sect92: conditional block unbalanced")
    block = ["// P1: hand-rnt tiered loss sect92", "{",
             "- roll <= %d:" % HAND92_TIERS[0][0]]
    block.extend(lose_block(HAND92_TIERS[0][1]))
    for hi, n in HAND92_TIERS[1:-1]:
        block.append("- roll <= %d:" % hi)
        block.extend(lose_block(n))
    block.append("- else:")
    block.extend(lose_block(HAND92_TIERS[-1][1]))
    block.append("}")
    lines[start:end + 1] = block
    divs = [int(m.group(1)) for ln in lines for m in DIVERT_RE.finditer(ln)
            if "sect92" not in ln]
    if HAND92_TARGET not in divs:
        raise PatchError("sect92: printed destination divert missing")
    return True


def nav_divert_block(sid, cond, targets):
    out = ["// P1: nav-gate sect%d" % sid]
    if cond == PAIR_TELESCOPE_BINOCULARS:
        out.append("~ temp nav_item = 0")
        out.append("{backpack_items ? Telescope:")
        out.append("    ~ nav_item = 1")
        out.append("}")
        out.append("{backpack_items ? Binoculars:")
        out.append("    ~ nav_item = 1")
        out.append("}")
        cond = "nav_item"
    out.append("{%s:" % cond)
    out.append("    -> sect%d" % targets[0])
    out.append("- else:")
    out.append("    -> sect%d" % targets[1])
    out.append("}")
    return out


def apply_nav_divert(lines, sid):
    entry = NAV_DIVERT.get(sid)
    if entry is None:
        return False
    cond, targets = entry
    if any("P1: nav-gate sect%d" % sid in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != targets:
        raise PatchError("sect%d: nav menu targets drifted" % sid)
    lines[idxs[0]:idxs[-1] + 1] = nav_divert_block(sid, cond, targets)
    return True


def apply_nav_gate(lines, sid):
    gates = NAV_GATE.get(sid)
    if gates is None:
        return False
    idxs = find_choice_lines(lines)
    if not idxs:
        raise PatchError("sect%d: nav-gate menu not found" % sid)
    applied = False
    for ci, gate in gates.items():
        if ci >= len(idxs):
            raise PatchError("sect%d: nav-gate choice index missing" % sid)
        i = idxs[ci]
        m = CHOICE_RE.match(lines[i])
        indent, rest = m.group(1), m.group(2)
        prefix = "{%s} " % gate
        if rest.startswith(prefix):
            continue
        if rest.startswith("{"):
            raise PatchError("sect%d: choice already gated differently" % sid)
        lines[i] = "%s+ %s%s" % (indent, prefix, rest)
        applied = True
    return applied


def apply_nav113(lines, sid):
    if sid != NAV113_SID:
        return False
    if any("P1: nav-gate sect113" in ln for ln in lines):
        return False
    for i, ln in enumerate(lines):
        if ln.strip() == "{fw_end >= 4:":
            indent = ln[:len(ln) - len(ln.lstrip())]
            lines[i] = "%s{fw_last_combat_loss >= 4:" % indent
            lines.insert(i, "// P1: nav-gate sect113")
            return True
    raise PatchError("sect113: draft threshold line not found")


def process_knot(sid, text):
    """Return (new_text, applied_counts) for one knot. Raises PatchError."""
    lines = text.split("\n")
    counts = collections.Counter()
    counts["combat-tracker"] = wrap_combat_loss_tracker(lines)
    if apply_temp_mod(lines, sid):
        counts["temp-mods"] += 1
        remove_todo(lines, "temp-mods", sid, expect=True)
    if sid in HAND_MENU:
        if apply_hand_menu(lines, sid):
            counts["hand-rnt"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
            if sid in HAND_DEDUPE_MECH_SKILL:
                if remove_todo(lines, "mech-skill", sid, expect=True):
                    counts["mech-skill-dedupe"] += 1
    elif sid == 92:
        if apply_hand92(lines, sid):
            counts["hand-rnt"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
    if sid in HAND_DEFERRED:
        counts["hand-rnt-deferred"] += 1
    if apply_nav_divert(lines, sid):
        counts["nav-mech"] += 1
        remove_todo(lines, "nav-mech", sid, expect=True)
    if apply_nav_gate(lines, sid):
        counts["nav-mech-gate"] += 1
        remove_todo(lines, "nav-mech", sid, expect=True)
    if apply_nav113(lines, sid):
        counts["nav-mech"] += 1
        remove_todo(lines, "nav-mech", sid, expect=True)
    if sid in LINK1_VERDICT_SECTS:
        if remove_todo(lines, "1-link-other", sid, expect=False):
            counts["1-link-other"] += 1
    return "\n".join(lines), counts


def todo_census(data):
    """Return {todo_class: count} over all chunks (counts only)."""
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
    except FileNotFoundError as exc:
        print("ERROR: missing chunk %s" % exc.filename, file=sys.stderr)
        return 1
    before = todo_census(data)
    applied = collections.Counter()
    try:
        for fname in CHUNKS:
            head, spans = split_knots(data[fname])
            knots = {}
            for sid, s, e in spans:
                new_text, counts = process_knot(sid, data[fname][s:e])
                knots[sid] = new_text
                applied.update(counts)
            out = [head]
            for sid, _s, _e in spans:
                out.append(knots[sid])
            data[fname] = "".join(out)
    except PatchError as exc:
        print("ERROR: enrich_p1: %s" % exc, file=sys.stderr)
        return 1
    save_chunks(FULL, data)
    after = todo_census(data)
    total_after = sum(after.values())
    print("enrich_p1: TODOs remaining=%d classes=%s" % (
        total_after,
        ",".join("%s=%d" % (k, after[k]) for k in sorted(after)) or "none"))
    print("enrich_p1 applied: %s" % ",".join(
        "%s=%d" % (k, applied[k]) for k in sorted(applied)) or "none")
    print("enrich_p1 before: %s" % ",".join(
        "%s=%d" % (k, before[k]) for k in sorted(before)) or "none")
    return 0


if __name__ == "__main__":
    sys.exit(main())
