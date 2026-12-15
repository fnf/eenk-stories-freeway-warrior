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
BOLD_LABEL_RE = re.compile(r"\*\*(.+)\*\*(?:<br>)?\s*->\s*sect\d+\s*$")

MISSILE_GATE = "missile_weapon_count() > 0"
CLOSE_GATE = "close_weapon_count() > 0"
# Sufficient ammunition for one firing of a carried missile
# weapon (any kind): coded translation where the printed
# fallback branch also covers insufficient ammunition
# (final review, decisions.log (ah); Books 2-4 shape).
ANY_FIRE = "(can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4))"

# sect -> (temp_cs_mod value, temp_cs_mod_rounds; 0 rounds = whole combat)
TEMP_MODS = {
    32: (-3, 0),
    83: (2, 0),
    142: (-2, 1),
    259: (-4, 0),
    275: (-2, 2),
    306: (2, 0),
}

# Sect -> weapon-bonus delay rounds (fw_weapon_delay_rounds set/clear
# around the sect's single combat call).
WEAPON_DELAY = {109: 1, 129: 1, 130: 1, 183: 1, 206: 1, 212: 1,
                341: 2, 275: 2}

# Sect -> ENDURANCE lost on entry, before the sect's roll.
ENTRY_LOSS = {10: 3, 118: 3, 263: 4}

# Sect -> ENDURANCE lost on entry, before the sect's combat
# call (final review (ah): printed unconditional loss at the
# head of combats 30/122/316; inserted before the combat-loss
# tracker so fw_last_combat_loss stays combat-only).
ENTRY_LOSS_COMBAT = {30: 2, 122: 2, 316: 2}

# Sect -> (round threshold, [fast target, slow target]) post-combat
# round-count gates. Sect286 sums both combats (fw_rounds_total).
ROUND_GATES = {16: (3, [113, 291]), 32: (4, [187, 230]),
               64: (3, [113, 291]), 81: (3, [314, 192]),
               259: (4, [187, 230]), 286: (7, [3, 316])}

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

# Quiet (silent-boring) classification for HAND_MENU sects,
# decisions.log (z): supersedes the (m) "loud pick always prints"
# presentation for the sects below. Every branch of each listed
# sect is a pure range (sect34: pick-vs-Perception compare) plus
# turn-to, with no outcome text, no END loss and no post text in
# the source choices, so branch labels and the pick line are
# suppressed and only the silent roll + conditional diverts
# print. A future HAND_MENU sect must be classified here (or in
# HAND_LOUD) before apply_hand_menu will code it.
HAND_SILENT = [34, 108, 145, 155, 166, 173, 177, 178, 211, 227, 230,
               268, 284, 298, 329]
HAND_LOUD = []
# Prompt sentences the draft leaves in silent hand knots (the
# draft silent calc cannot see these shapes): generic RNT /
# skill-sum instruction sentences, stripped at sentence level
# from prose lines only. HAND_PROMPT_DROPS pins the measured
# per-sect drop count (all other silent hand sects: 0, the draft
# stripper already removed their prompt sentences); a mismatch
# fails loud so a draft change forces a deliberate pin update.
HAND_PROMPT_RES = [
    re.compile(r"^\s*pick a number from the random number table\b",
               re.IGNORECASE),
    re.compile(r"^\s*add together\b.*\b(levels?|skills?|totals?)\b",
               re.IGNORECASE),
]
HAND_PROMPT_DROPS = {34: 1}

# Nav-mech possess-fact conditional diverts: sect -> (condition,
# [then target, else target]). The PAIR sentinel means the
# either-of-two-items temp-flag block emitted by nav_divert_block.
PAIR_TELESCOPE_BINOCULARS = "PAIR_TELESCOPE_BINOCULARS"
NAV_DIVERT = {
    31: ("backpack_items ? FlexibleSaw", [346, 294]),
    51: (ANY_FIRE, [130, 212]),
    65: ("backpack_items ? CBRadio", [116, 99]),
    68: (ANY_FIRE, [135, 288]),
    70: (ANY_FIRE, [292, 238]),
    74: ("backpack_items ? CBRadio", [253, 158]),
    76: ("missile_weapons ? Pistol", [287, 32]),
    94: ("backpack_items ? Rope", [181, 246]),
    99: ("backpack_items ? HEGrenade", [276, 311]),
    100: ("backpack_items ? CBRadio", [304, 73]),
    116: (ANY_FIRE, [143, 183]),
    196: (PAIR_TELESCOPE_BINOCULARS, [34, 147]),
    203: (ANY_FIRE, [130, 71]),
    235: ("backpack_items ? SolarTorch", [24, 117]),
    247: ("missile_weapons ? Shotgun", [37, 208]),
    248: ("backpack_items ? CBRadio", [116, 99]),
    262: (ANY_FIRE, [132, 250]),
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
    290: {0: ANY_FIRE},
    # Final review (ah): printed enough-food fact (three Meals
    # -> sect133, else sect322); choice 0 gates on meals >= 3.
    232: {0: "meals >= 3"},
    307: {0: MISSILE_GATE},
    309: {0: MISSILE_GATE},
    320: {0: "can_fire(3)"},
    322: {0: MISSILE_GATE},
}
# Final review (ah): sect232's draft knot carries no nav-mech
# TODO (menu-choice form), so its TODO removal is expect=False.
NAV_GATE_NO_TODO = {232}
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
    six lines, allowing temp-mod/weapon-delay set lines between) by the P1
    before-marker is left alone. Returns number of calls wrapped this run.
    """
    out = []
    wrapped = 0
    for ln in lines:
        m = COMBAT_LINE_RE.match(ln)
        already = any("P1: combat-loss before" in ln for ln in out[-6:])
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


def apply_entry_loss(lines, sid):
    """Loud ENDURANCE loss on entry, before the sect's roll line."""
    if sid not in ENTRY_LOSS:
        return False
    if any("P1: entry-loss sect%d" % sid in ln for ln in lines):
        return False
    n = ENTRY_LOSS[sid]
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip() == "~ temp roll = roll_rnt()"]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: entry-loss needs a unique roll line" % sid)
    block = [
        "~ fw_end = fw_end - %d // P1: entry-loss sect%d" % (n, sid),
        "**You lose %d ENDURANCE. (ENDURANCE: {fw_end})**" % n,
        "~ check_death()",
        "{fw_dead:",
        "    -> game_over",
        "}",
    ]
    lines[idxs[0]:idxs[0]] = block
    return True


def apply_entry_loss_combat(lines, sid):
    """Loud ENDURANCE loss on entry, before the combat tracker."""
    if sid not in ENTRY_LOSS_COMBAT:
        return False
    if any("P1: entry-loss-combat sect%d" % sid in ln for ln in lines):
        return False
    n = ENTRY_LOSS_COMBAT[sid]
    at = None
    for i, ln in enumerate(lines):
        if "// P1: combat-loss before" in ln:
            at = i
            break
    if at is None:
        idxs = [i for i, ln in enumerate(lines)
                if COMBAT_LINE_RE.match(ln)]
        if len(idxs) != 1:
            raise PatchError(
                "sect%d: combat entry-loss needs exactly 1 combat call"
                % sid)
        at = idxs[0]
    block = [
        "~ fw_end = fw_end - %d " % n
        + "// P1: entry-loss-combat sect%d" % sid,
        "**You lose %d ENDURANCE. (ENDURANCE: {fw_end})**" % n,
        "~ check_death()",
        "{fw_dead:",
        "    -> game_over",
        "}",
    ]
    lines[at:at] = block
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


def hand_menu_block(lines, idxs, spec, sid, silent=False):
    """Roll block replacing the draft menu.

    Loud (default shape): label prose lines (moved from the draft
    menu) plus the loud pick. Silent (decisions.log (z), boring
    branches only): labels are validated against the draft menu
    but never emitted, and no pick line prints -- only the silent
    roll, any adjust, and the conditional diverts. Diverts,
    bounds and adjust logic are identical either way.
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
    out.append("~ temp roll = %s" % spec["expr"])
    if "adjust" in spec:
        cond, amt = spec["adjust"]
        out.append("{%s:" % cond)
        out.append("    ~ roll = roll + %d" % amt)
        out.append("}")
    if not silent:
        out.append("**You pick {roll}.**")
    out.extend(branches_block(spec))
    return out


def strip_hand_prompts(lines, sid):
    """Drop residual RNT prompt sentences from prose lines.

    Silent hand sects only: the draft stripper cannot see every
    shape (e.g. a pick-vs-skill compare knot). Sentence-level,
    prose lines only; code/choice/bold lines are untouched and a
    line with no drop is kept byte-identical. The drop count
    must match HAND_PROMPT_DROPS (default 0) or PatchError.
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
            "presentation (decisions.log (z))" % sid)
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != spec["targets"]:
        raise PatchError("sect%d: hand menu targets drifted" % sid)
    block = hand_menu_block(lines, idxs, spec, sid, silent=silent)
    lines[idxs[0]:idxs[-1] + 1] = block
    if silent:
        strip_hand_prompts(lines, sid)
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


def apply_hand10(lines, sid):
    """Sect10 roll: 0->10, then roll + fw_end gates 148/272."""
    if sid != 10:
        return False
    if any("P1: hand-rnt sect10" in ln for ln in lines):
        return False
    ridx = None
    for i, ln in enumerate(lines):
        if ln.strip() == "~ temp roll = roll_rnt()":
            ridx = i
            break
    if ridx is None:
        raise PatchError("sect10: roll line not found")
    start = None
    for j in range(ridx + 1, len(lines)):
        if lines[j].strip().startswith("{"):
            start = j
            break
    if start is None:
        raise PatchError("sect10: conditional block not found")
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
        raise PatchError("sect10: conditional block unbalanced")
    span = lines[ridx:end + 1]
    divs = [int(m.group(1)) for ln in span for m in DIVERT_RE.finditer(ln)]
    if divs != [148, 272]:
        raise PatchError("sect10: roll block targets drifted")
    block = [
        "// P1: hand-rnt sect10",
        "~ temp roll = roll_rnt()",
        "{roll == 0:",
        "    ~ roll = 10",
        "}",
        "~ roll = roll + fw_end",
    ]
    for ln in span:
        if "You pick" in ln:
            block.append(ln)
            break
    block.extend([
        "{roll <= 14:",
        "    -> sect148",
        "- else:",
        "    -> sect272",
        "}",
    ])
    lines[ridx:end + 1] = block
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
    if sid == 286:
        cond = "fw_rounds_total <= %d" % thresh
    else:
        cond = "combat_rounds <= %d" % thresh
    out.append("%s{%s:" % (indent, cond))
    out.append("%s    -> sect%d" % (indent, targets[0]))
    out.append("%s- else:" % indent)
    out.append("%s    -> sect%d" % (indent, targets[1]))
    out.append("%s}" % indent)
    lines[idxs[0]:idxs[-1] + 1] = out
    return True


def apply_rounds286(lines, sid):
    """Accumulate fw_rounds_total over sect286's two combats."""
    if sid != 286:
        return False
    if any("P1: rounds-total reset sect286" in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 2:
        raise PatchError("sect286: rounds-total needs exactly 2 combat calls")
    combat_set = set(idxs)
    out = []
    for i, ln in enumerate(lines):
        m = COMBAT_LINE_RE.match(ln)
        indent = m.group(1) if m else ""
        if i == idxs[0]:
            out.append("%s~ fw_rounds_total = 0 "
                       "// P1: rounds-total reset sect286" % indent)
        out.append(ln)
        if i in combat_set:
            out.append("%s~ fw_rounds_total = fw_rounds_total + "
                       "combat_rounds // P1: rounds-total add sect286"
                       % indent)
    lines[:] = out
    return True


def apply_sect25(lines, sid):
    """One-round combat; first-round gloss/eloss gate replaces menu."""
    if sid != 25:
        return False
    if any("P1: sect25 gate" in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != [266, 157]:
        raise PatchError("sect25: menu targets drifted")
    indent = CHOICE_RE.match(lines[idxs[0]]).group(1)
    block = _moved_bold_labels(lines, idxs, sid, indent)
    block.append("%s{fw_combat_first_eloss > fw_combat_first_gloss:" % indent)
    block.append("%s    -> sect266" % indent)
    block.append("%s- else:" % indent)
    block.append("%s    -> sect157" % indent)
    block.append("%s}" % indent)
    lines[idxs[0]:idxs[-1] + 1] = block
    cidxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(cidxs) != 1:
        raise PatchError("sect25: needs exactly 1 combat call")
    i = cidxs[0]
    cindent = COMBAT_LINE_RE.match(lines[i]).group(1)
    lines[i:i] = [
        "%s// P1: sect25 gate" % cindent,
        "%s~ fw_combat_ignore_if_player_outdamaged = 1 "
        "// P1: sect25 void flag" % cindent,
        "%s~ combat_round_limit = 1 // P1: sect25 one-round limit" % cindent,
    ]
    return True


def apply_foot97(lines, sid):
    """Sect97 footnote gate: under 1 Medi-kit unit diverts direct."""
    if sid != 97:
        return False
    if any("P1: footnote sect97 gate" in ln for ln in lines):
        return False
    divs = [int(m.group(1)) for ln in lines for m in DIVERT_RE.finditer(ln)]
    if 283 not in divs or 44 not in divs:
        raise PatchError("sect97: footnote gate targets missing")
    ridx = None
    for i, ln in enumerate(lines):
        if ln.strip() == "~ temp roll = roll_rnt()":
            ridx = i
            break
    if ridx is None:
        raise PatchError("sect97: roll line not found")
    indent = lines[ridx][:len(lines[ridx]) - len(lines[ridx].lstrip())]
    lines[ridx:ridx] = [
        "%s{medikit_units < 1: // P1: footnote sect97 gate" % indent,
        "%s    -> sect283" % indent,
        "%s}" % indent,
    ]
    return True


def process_knot(sid, text):
    """Return (new_text, applied_counts) for one knot. Raises PatchError."""
    lines = text.split("\n")
    counts = collections.Counter()
    if any("// P2:" in ln for ln in lines):
        counts["already-applied"] += 1
        return text, counts
    counts["combat-tracker"] = wrap_combat_loss_tracker(lines)
    if apply_temp_mod(lines, sid):
        counts["temp-mods"] += 1
        remove_todo(lines, "temp-mods", sid, expect=True)
    if apply_weapon_delay(lines, sid):
        counts["weapon-delay"] += 1
    if apply_entry_loss(lines, sid):
        counts["entry-loss"] += 1
    if apply_entry_loss_combat(lines, sid):
        counts["entry-loss-combat"] += 1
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
    elif sid == 10:
        if apply_hand10(lines, sid):
            counts["hand-rnt"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=False)
    if sid in HAND_DEFERRED:
        counts["hand-rnt-deferred"] += 1
    if apply_sect25(lines, sid):
        counts["sect25-gate"] += 1
    if apply_foot97(lines, sid):
        counts["footnote-gate"] += 1
    if apply_round_gate(lines, sid):
        counts["round-gate"] += 1
    if apply_rounds286(lines, sid):
        counts["rounds-total"] += 1
    if apply_nav_divert(lines, sid):
        counts["nav-mech"] += 1
        # Sect31 draft carries no nav-mech TODO (mech-item only).
        remove_todo(lines, "nav-mech", sid, expect=(sid != 31))
    if apply_nav_gate(lines, sid):
        counts["nav-mech-gate"] += 1
        remove_todo(lines, "nav-mech", sid,
                    expect=sid not in NAV_GATE_NO_TODO)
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
