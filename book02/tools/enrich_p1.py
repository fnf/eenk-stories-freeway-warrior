#!/usr/bin/env python3
"""Phase 1 structural enrichment for Book 2 (enrich_p1). Original code.

Real idempotent patcher for the draft chunks (decisions.log (e)):
temp-mod set/clear around combat calls, weapon-delay rounds,
ignore-first-round combat flag, loud entry ENDURANCE losses the
draft left uncoded, post-combat round-count gates, hand-RNT roll
coding (RNT+skill totals through the fw_skill_test tunnel with
silent-boring presentation, and loud pick-equals-loss rolls),
nav-mech gates (conditional diverts for possess-fact pairs,
gated-choice prefixes for wish/item options), and 1-link-other
verdict removals. Phase 3 content classes (mech-item, mech-ammo,
mech-water, mech-medikit, mech-meal, and mech-skill with no
hand-rnt roll coded here) are left untouched, except the
mech-skill dedupe for rolls coded here (same printed roll,
coded once).

Every table below was re-derived from this book's draft chunks
and printed sections; no other book's section tables are used.
Transforms carry P1 markers or exact-match guards, so running
this pass twice produces identical output, and running draft
--force then this pass reproduces the same chunks. Explicit
deferrals (placeholder and TODO left untouched, fail-loud
anchors elsewhere): sect166 (temp-mod starting at round 3; the
temp-mod lifecycle counts from round 1), sect65 (printed
rounds-wished bonus with no printed bounds; its firing cost is
Phase 3 content), sects 115/315/234/345 and the third choice of
sect346 (possession gates on items with no LIST state), sect225
(compound two-firings sufficiency gate whose per-kind reading is
not printed), and the two-round ignore-losses sub-mechanics of
sects 157/158/255/286 (no engine flag for a two-round or
enemy-side window). This book prints no last-combat-loss gate,
so no combat-loss tracker wrap is emitted.

Run from the repo root with no args, as
``python book02/tools/enrich_p1.py`` (build.py step).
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
BOLD_LABEL_RE = re.compile(r"\*\*(.+)\*\*(?:<br>)?\s*->\s*sect\d+\s*$")

MISSILE_GATE = "missile_weapon_count() > 0"
ANY_FIRE = "(can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4))"
CLOSE_GATE = "close_weapon_count() > 0"

# sect -> (temp_cs_mod value, temp_cs_mod_rounds; 0 rounds = whole combat)
TEMP_MODS = {
    21: (2, 2),
    136: (2, 0),
    240: (2, 0),
    242: (2, 0),
    339: (2, 0),
}
# Sect166: printed modifier starts at round 3, which the
# round-1-counting temp-mod lifecycle cannot express. Deferred.
TEMP_DEFERRED = [166]

# Sect -> weapon-bonus delay rounds (fw_weapon_delay_rounds set/clear
# around the sect's single combat call): bonus suppressed for the
# opening rounds, available from the next round.
WEAPON_DELAY = {119: 2}

# Sect -> round-1 ENDURANCE losses ignored (combat_ignore_first
# set/clear around the sect's single combat call).
IGNORE_FIRST = {302: 1}
# Two-round ignore-losses sub-mechanics (sect157 enemy-side;
# sects 158/255/286 player-side): no engine flag covers a
# two-round or enemy-side window. Deferred sub-mechanics; the
# round gates of sects 158/255 below are still coded.
IGNORE_DEFERRED = [157, 158, 255, 286]

# Sect -> ENDURANCE lost on entry, before the sect's roll line.
ENTRY_LOSS = {55: 6, 86: 3, 209: 2}
# Sect -> ENDURANCE lost on entry, before the sect's combat call.
ENTRY_LOSS_COMBAT = {119: 1, 186: 3, 256: 2}

# Sect -> (round threshold, [fast target, slow target]) post-combat
# round-count gates on combat_rounds.
ROUND_GATES = {
    140: (4, [284, 313]),
    158: (4, [237, 336]),
    240: (3, [77, 337]),
    255: (4, [237, 336]),
    335: (7, [91, 17]),
}

# Hand-RNT skill-total sects: the printed roll is coded through
# the fw_skill_test tunnel (kind code per the rules.ink kind
# list); "le" holds cumulative upper bounds on
# fw_skill_test_total for the conditional diverts; "targets"
# holds the matching printed destinations in order.
HAND_MENU = {
    20: {"kind": 9, "le": [10, 15], "targets": [182, 326, 108]},
    43: {"kind": 6, "le": [8, 12], "targets": [235, 258, 26]},
    95: {"kind": 13, "le": [19], "targets": [297, 197]},
    306: {"kind": 9, "le": [9], "targets": [54, 178]},
    310: {"kind": 2, "le": [8, 12], "targets": [140, 28, 87]},
}
# Same printed roll carried a mech-skill TODO: coded once above,
# so both markers go (dedupe rule).
HAND_DEDUPE_MECH_SKILL = [20, 43, 95, 306, 310]
# Hand-RNT loss-equals-pick sects: sect -> (added points, target).
# The pick (0 counts as 10) plus the added points is lost loudly,
# then the single printed destination follows.
HAND_LOSS = {
    246: (1, 332),
    272: (0, 350),
}
# Sect246's mech-skill TODO flags this same printed roll (the
# sect's only roll): coded once here, so that marker goes too.
HAND_LOSS_DEDUPE_MECH_SKILL = [246]
# Sect65: explicit deferral (see docstring). Untouched here.
HAND_DEFERRED = [65]

# Quiet (silent-boring) classification for HAND_MENU sects: every
# branch of each listed sect is a pure range on the printed
# total plus turn-to, with no outcome text, no END loss and no
# post text in the source choices, so branch labels and any pick
# line are suppressed and only the silent roll, the tunnel call
# and the conditional diverts run. A future HAND_MENU sect must
# be classified here (or in HAND_LOUD) before apply_hand_menu
# will code it.
HAND_SILENT = [20, 43, 95, 306, 310]
HAND_LOUD = []
# Prompt sentences the draft might leave in silent hand knots:
# generic RNT / skill-sum instruction sentences, stripped at
# sentence level from prose lines only. HAND_PROMPT_DROPS pins
# the measured per-sect drop count (all silent hand sects here:
# 0, the draft stripper already removed their prompt sentences);
# a mismatch fails loud so a draft change forces a deliberate
# pin update.
HAND_PROMPT_RES = [
    re.compile(r"^\s*pick a number from the random number table\b",
               re.IGNORECASE),
    re.compile(r"^\s*add together\b.*\b(levels?|skills?|totals?)\b",
               re.IGNORECASE),
]
HAND_PROMPT_DROPS = {}

# Nav-mech possess-fact conditional diverts: sect -> (condition,
# [then target, else target]). The PAIR sentinel means the
# either-of-two-items temp-flag block emitted by nav_divert_block.
PAIR_BINOCULARS_TELESCOPE = "PAIR_BINOCULARS_TELESCOPE"
NAV_DIVERT = {
    83: ("medikit_units >= 1", [320, 135]),
    114: ("backpack_items ? SignalFlare", [294, 98]),
    133: (PAIR_BINOCULARS_TELESCOPE, [296, 224]),
    205: ("backpack_items ? CBRadio", [220, 46]),
    211: (PAIR_BINOCULARS_TELESCOPE, [33, 169]),
    274: (PAIR_BINOCULARS_TELESCOPE, [208, 41]),
    301: ("(missile_weapons ? Shotgun and ammo_12g >= 1) or "
          "(missile_weapons ? Rifle and ammo_762 >= 1)", [330, 206]),
    303: ("backpack_items ? CBRadio", [220, 46]),
    304: (PAIR_BINOCULARS_TELESCOPE, [82, 125]),
    344: (PAIR_BINOCULARS_TELESCOPE, [296, 224]),
}
# Nav-mech wish/item gated menu choices: sect -> {choice index:
# gate condition}. Ungated choices stay unconditional. Firing
# wishes gate on can_fire(kind) (kinds 1..4 per rules.ink); the
# ammunition spend itself stays Phase 3 content.
NAV_GATE = {
    # Final review: wishes whose printed fallback also covers
    # exhausted ammunition gate on ANY_FIRE (8/148/177/200/268/
    # 282), not possession only (Book 1 (ah) twin ruling).
    8: {0: ANY_FIRE},
    10: {0: "can_fire(4)"},
    27: {0: "can_fire(1)"},
    94: {0: "backpack_items ? FlexibleSaw",
         1: "backpack_items ? HEGrenade"},
    142: {0: "can_fire(2)"},
    144: {0: "ammo_9mm >= 6",
          1: "ammo_9mm >= 1 and ammo_9mm < 6"},
    148: {0: ANY_FIRE},
    162: {0: MISSILE_GATE},
    175: {0: MISSILE_GATE},
    177: {0: ANY_FIRE},
    200: {0: ANY_FIRE},
    221: {0: "backpack_items ? HEGrenade"},
    252: {0: "backpack_items ? CBRadio"},
    268: {0: ANY_FIRE},
    282: {0: ANY_FIRE},
    319: {0: "can_fire(3)"},
    333: {0: "medikit_units >= 1"},
    338: {0: "backpack_items ? HEGrenade"},
    343: {0: MISSILE_GATE, 1: CLOSE_GATE},
}
# Sect346 partial gates: choices 0/1 coded here; choice 2 gates
# on an item with no LIST state, so the nav-mech TODO stays as
# the explicit deferral for that subpart.
NAV_GATE_PARTIAL = {
    346: {0: "backpack_items ? HEGrenade",
          1: "backpack_items ? SignalFlare"},
}
# Whole-sect nav-mech deferrals (see docstring): TODOs stay.
NAV_DEFERRED = [115, 225, 234, 315, 345]

# 1-link-other verdicts: inert divert, TODO removed by verdict
# only. No code change in these sects.
LINK1_VERDICT_SECTS = [129, 130, 139, 155, 183, 232, 328]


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


def entry_loss_block(n, sid, indent=""):
    """Loud entry-loss lines for n points (marker-keyed)."""
    return [
        "%s~ fw_end = fw_end - %d // P1: entry-loss sect%d" % (indent, n, sid),
        "%s**You lose %d ENDURANCE. (ENDURANCE: {fw_end})**" % (indent, n),
        "%s~ check_death()" % indent,
        "%s{fw_dead:" % indent,
        "%s    -> game_over" % indent,
        "%s}" % indent,
    ]


def apply_entry_loss(lines, sid):
    """Loud ENDURANCE loss on entry, before the sect's roll line."""
    if sid not in ENTRY_LOSS:
        return False
    if any("P1: entry-loss sect%d" % sid in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip() == "~ temp roll = roll_rnt()"]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: entry-loss needs a unique roll line" % sid)
    lines[idxs[0]:idxs[0]] = entry_loss_block(ENTRY_LOSS[sid], sid)
    return True


def apply_entry_loss_combat(lines, sid):
    """Loud ENDURANCE loss on entry, before the sect's combat call."""
    if sid not in ENTRY_LOSS_COMBAT:
        return False
    if any("P1: entry-loss sect%d" % sid in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: combat entry-loss needs exactly 1 combat call" % sid)
    indent = COMBAT_LINE_RE.match(lines[idxs[0]]).group(1)
    lines[idxs[0]:idxs[0]] = entry_loss_block(
        ENTRY_LOSS_COMBAT[sid], sid, indent)
    return True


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


def apply_weapon_delay(lines, sid):
    """Set/clear fw_weapon_delay_rounds around the sect's combat call."""
    if sid not in WEAPON_DELAY:
        return False
    if any("P1: weapon-delay set sect%d" % sid in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: weapon-delay needs exactly 1 combat call" % sid)
    i = idxs[0]
    indent = COMBAT_LINE_RE.match(lines[i]).group(1)
    lines[i:i] = ["%s~ fw_weapon_delay_rounds = %d "
                  "// P1: weapon-delay set sect%d"
                  % (indent, WEAPON_DELAY[sid], sid)]
    lines[i + 2:i + 2] = ["%s~ fw_weapon_delay_rounds = 0 "
                          "// P1: weapon-delay clear sect%d"
                          % (indent, sid)]
    return True


def apply_ignore_first(lines, sid):
    """Set/clear combat_ignore_first around the sect's combat call."""
    if sid not in IGNORE_FIRST:
        return False
    if any("P1: ignore-first set sect%d" % sid in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: ignore-first needs exactly 1 combat call" % sid)
    i = idxs[0]
    indent = COMBAT_LINE_RE.match(lines[i]).group(1)
    lines[i:i] = ["%s~ combat_ignore_first = %d "
                  "// P1: ignore-first set sect%d"
                  % (indent, IGNORE_FIRST[sid], sid)]
    lines[i + 2:i + 2] = ["%s~ combat_ignore_first = 0 "
                          "// P1: ignore-first clear sect%d"
                          % (indent, sid)]
    return True


def branches_block(spec):
    """Conditional-divert block on fw_skill_test_total (no prose)."""
    tgts = spec["targets"]
    his = spec["le"]
    var = "fw_skill_test_total"
    if len(his) == 1:
        return ["{%s <= %d:" % (var, his[0]),
                "    -> sect%d" % tgts[0],
                "- else:",
                "    -> sect%d" % tgts[1],
                "}"]
    out = ["{"]
    for hi, tgt in zip(his, tgts):
        out.append("- %s <= %d:" % (var, hi))
        out.append("    -> sect%d" % tgt)
    out.append("- else:")
    out.append("    -> sect%d" % tgts[-1])
    out.append("}")
    return out


def hand_menu_block(lines, idxs, spec, sid, silent=False):
    """Roll block replacing the draft menu.

    Silent (boring branches only): labels are validated against
    the draft menu but never emitted, and no pick line prints --
    only the silent roll, the skill-test tunnel call (which
    itself prints nothing), and the conditional diverts.
    """
    if silent:
        out = ["// P1: hand-rnt sect%d silent (boring turn-to, "
               "no stakes text)" % sid]
    else:
        out = ["// P1: hand-rnt sect%d" % sid]
    for i in idxs:
        m = BOLD_LABEL_RE.search(lines[i])
        if not m:
            raise PatchError("sect%d: choice label not found" % sid)
        if not silent:
            out.append("**%s**" % m.group(1))
    out.append("~ temp roll = roll_rnt()")
    out.append("-> fw_skill_test(roll, %d) ->" % spec["kind"])
    if not silent:
        out.append("**You pick {roll}.**")
    out.extend(branches_block(spec))
    return out


def strip_hand_prompts(lines, sid):
    """Drop residual RNT prompt sentences from prose lines.

    Silent hand sects only: the draft stripper cannot see every
    shape. Sentence-level, prose lines only; code/choice/bold
    lines are untouched and a line with no drop is kept
    byte-identical. The drop count must match HAND_PROMPT_DROPS
    (default 0) or PatchError.
    """
    drops = 0
    out = []
    for ln in lines:
        s = ln.strip()
        if (not s or s.startswith("**") or s.startswith(
                ("~", "{", "}", "-", "//", "+", "*", "->", "#"))):
            out.append(ln)
            continue
        sents = re.split(r"(?<=[.!?])\s+", s)
        kept = [x for x in sents
                if not any(rx.search(x) for rx in HAND_PROMPT_RES)]
        n = len(sents) - len(kept)
        drops += n
        if n == 0:
            out.append(ln)
        elif kept:
            indent = ln[:len(ln) - len(ln.lstrip())]
            out.append(indent + " ".join(kept))
        # else: the whole line was a prompt sentence; drop it.
    want = HAND_PROMPT_DROPS.get(sid, 0)
    if drops != want:
        raise PatchError(
            "sect%d: hand prompt drops %d != pinned %d" % (sid, drops, want))
    lines[:] = out
    return drops


def apply_hand_menu(lines, sid):
    spec = HAND_MENU.get(sid)
    if spec is None:
        return False
    if any("P1: hand-rnt sect%d" % sid in ln for ln in lines):
        return False
    if sid in HAND_SILENT:
        silent = True
    elif sid in HAND_LOUD:
        silent = False
    else:
        raise PatchError(
            "sect%d: hand-menu sect unclassified for quiet/loud "
            "presentation" % sid)
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != spec["targets"]:
        raise PatchError("sect%d: hand menu targets drifted" % sid)
    block = hand_menu_block(lines, idxs, spec, sid, silent=silent)
    lines[idxs[0]:idxs[-1] + 1] = block
    if silent:
        strip_hand_prompts(lines, sid)
    return True


def apply_hand_loss(lines, sid):
    """Loud pick-equals-loss roll: lose pick (+added), then divert."""
    spec = HAND_LOSS.get(sid)
    if spec is None:
        return False
    if any("P1: hand-rnt loss sect%d" % sid in ln for ln in lines):
        return False
    added, target = spec
    ridxs = [i for i, ln in enumerate(lines)
             if ln.strip() == "~ temp roll = roll_rnt()"]
    if len(ridxs) != 1:
        raise PatchError("sect%d: hand-loss needs a unique roll line" % sid)
    ridx = ridxs[0]
    if (ridx + 1 >= len(lines)
            or "You pick {roll}" not in lines[ridx + 1]):
        raise PatchError("sect%d: hand-loss pick line not found" % sid)
    divs = [int(m.group(1)) for ln in lines for m in DIVERT_RE.finditer(ln)]
    if divs.count(target) != 1:
        raise PatchError("sect%d: hand-loss printed destination missing" % sid)
    block = ["~ temp p1_loss = roll // P1: hand-rnt loss sect%d" % sid,
             "{roll == 0:",
             "    ~ p1_loss = 10",
             "}"]
    if added:
        block.append("~ p1_loss = p1_loss + %d" % added)
    block.extend([
        "~ fw_end = fw_end - p1_loss",
        '{""}**You lose {p1_loss} ENDURANCE. (ENDURANCE: {fw_end})**',
        "~ check_death()",
        "{fw_dead:",
        "    -> game_over",
        "}",
    ])
    lines[ridx + 2:ridx + 2] = block
    return True


def nav_divert_block(sid, cond, targets):
    out = ["// P1: nav-gate sect%d" % sid]
    if cond == PAIR_BINOCULARS_TELESCOPE:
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


def apply_nav_gate(lines, sid, gates):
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


def _moved_bold_labels(lines, idxs, sid, indent):
    out = []
    for i in idxs:
        m = BOLD_LABEL_RE.search(lines[i])
        if not m:
            raise PatchError("sect%d: choice label not found" % sid)
        out.append("%s**%s**" % (indent, m.group(1)))
    return out


def apply_round_gate(lines, sid):
    """Post-combat round-count gate replacing the win/lose menu."""
    entry = ROUND_GATES.get(sid)
    if entry is None:
        return False
    if any("P1: round-gate sect%d" % sid in ln for ln in lines):
        return False
    thresh, targets = entry
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != targets:
        raise PatchError("sect%d: round-gate menu targets drifted" % sid)
    indent = CHOICE_RE.match(lines[idxs[0]]).group(1)
    out = _moved_bold_labels(lines, idxs, sid, indent)
    out.append("%s// P1: round-gate sect%d" % (indent, sid))
    out.append("%s{combat_rounds <= %d:" % (indent, thresh))
    out.append("%s    -> sect%d" % (indent, targets[0]))
    out.append("%s- else:" % indent)
    out.append("%s    -> sect%d" % (indent, targets[1]))
    out.append("%s}" % indent)
    lines[idxs[0]:idxs[-1] + 1] = out
    return True


def process_knot(sid, text):
    """Return (new_text, applied_counts) for one knot. Raises PatchError."""
    lines = text.split("\n")
    counts = collections.Counter()
    if any("// P2:" in ln for ln in lines):
        counts["already-applied"] += 1
        return text, counts
    if apply_entry_loss(lines, sid):
        counts["entry-loss"] += 1
    if apply_entry_loss_combat(lines, sid):
        counts["entry-loss-combat"] += 1
    if apply_temp_mod(lines, sid):
        counts["temp-mods"] += 1
        remove_todo(lines, "temp-mods", sid, expect=True)
    if apply_weapon_delay(lines, sid):
        counts["weapon-delay"] += 1
    if apply_ignore_first(lines, sid):
        counts["ignore-first"] += 1
    if sid in HAND_MENU:
        if apply_hand_menu(lines, sid):
            counts["hand-rnt"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
            if sid in HAND_DEDUPE_MECH_SKILL:
                if remove_todo(lines, "mech-skill", sid, expect=True):
                    counts["mech-skill-dedupe"] += 1
    elif sid in HAND_LOSS:
        if apply_hand_loss(lines, sid):
            counts["hand-rnt-loss"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
            if sid in HAND_LOSS_DEDUPE_MECH_SKILL:
                if remove_todo(lines, "mech-skill", sid, expect=True):
                    counts["mech-skill-dedupe"] += 1
    if apply_round_gate(lines, sid):
        counts["round-gate"] += 1
    if apply_nav_divert(lines, sid):
        counts["nav-mech"] += 1
        remove_todo(lines, "nav-mech", sid, expect=True)
    if sid in NAV_GATE:
        if apply_nav_gate(lines, sid, NAV_GATE[sid]):
            counts["nav-mech-gate"] += 1
            remove_todo(lines, "nav-mech", sid, expect=True)
    if sid in NAV_GATE_PARTIAL:
        if apply_nav_gate(lines, sid, NAV_GATE_PARTIAL[sid]):
            counts["nav-mech-gate-partial"] += 1
        counts["nav-mech-deferred-partial"] += 1
    if sid in LINK1_VERDICT_SECTS:
        if remove_todo(lines, "1-link-other", sid, expect=False):
            counts["1-link-other"] += 1
    if sid in TEMP_DEFERRED:
        counts["temp-deferred"] += 1
    if sid in HAND_DEFERRED:
        counts["hand-rnt-deferred"] += 1
    if sid in NAV_DEFERRED:
        counts["nav-mech-deferred"] += 1
    if sid in IGNORE_DEFERRED:
        counts["ignore-deferred"] += 1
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
