#!/usr/bin/env python3
"""Phase 2 structural enrichment for Book 4 (enrich_p1). Original code.

Real idempotent patcher for the draft chunks (decisions.log (e)-(g)):
combat flag set/clear wraps around the sect's single combat call
(weapon-delay rounds, ignore-first / ignore-two-rounds player
losses, a printed weapon-bonus override, loud entry ENDURANCE
losses the draft left uncoded, and one immediate round-limit
leg), hand-RNT coding (skill totals through the fw_skill_test
tunnel with silent-boring presentation, two parity rolls, and
the four END-total candidate rolls of decisions.log (g) whose
draft pure-pick blocks are replaced by the tunnel), nav-mech
gates (conditional diverts for possess-fact pairs, gated-choice
prefixes for wish options), and 1-link-other verdict removals.
Phase 3 content classes (mech-item, mech-ammo, mech-water,
mech-medikit, mech-meal, and mech-skill with no hand-rnt roll
coded here) are left untouched, except the mech-skill dedupe
for rolls coded here (same printed roll, coded once).

Every table below was re-derived from this book's draft chunks
and printed sections (Materials/04 - California Countdown); no
other book's section tables are used. Transforms carry P1
markers or exact-match guards, so running this pass twice
produces identical output, and running draft --force then this
pass reproduces the same chunks.

Book 4 rulings recorded in decisions.log (e)-(g), in brief: new
skill kinds 21 (ENDURANCE+Perception) and 22 (ENDURANCE alone)
are added to rules.ink (Book 2 kinds 17/18 and Book 3 kinds
19/20 are NOT re-added; kind 19 stays a Phase 3 need); the
sects 16/28/284/312 cluster is print-reachable only by turning
to the sect337 answer number, so it stays disconnected and is
orphan-listed per the Book 1/2 precedent (sect337's coded leg
remains the cannot-solve destination); unlisted-item disjuncts
and bonuses (no LIST state) stay inert, following the Book 2/3
unlisted-item pattern.

Run from the repo root with no args, as
``python book04/tools/enrich_p1.py`` (build.py step).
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
# Sufficient ammunition for one firing of a carried missile
# weapon (any kind): the printed Book 4 fact at sect218. A
# "round of fire" is kind-coded in the rules (Machine Pistol
# = 6 rounds), so can_fire(any kind) is the coded translation,
# as in Book 2/3.
ANY_FIRE = "(can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4))"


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


# sect -> (temp_cs_mod value, temp_cs_mod_rounds; 0 rounds = whole
# combat). Census: no printed temporary Cs modifier in this book.
TEMP_MODS = {}

# Sect -> weapon-bonus delay rounds (fw_weapon_delay_rounds
# set/clear around the sect's single combat call): bonus
# suppressed for the opening rounds, available from the next
# round. Printed form: "unable to use a close combat weapon
# until the second/third round" -> delay 1/2.
WEAPON_DELAY = {24: 1, 119: 1, 122: 1, 140: 2, 193: 1, 268: 2}

# Sect -> round-1 player ENDURANCE losses ignored
# (combat_ignore_first set/clear around the sect's single
# combat call).
IGNORE_FIRST = {5: 1, 181: 1, 205: 1, 285: 1, 313: 1}
# Sect -> opening-round player ENDURANCE losses ignored
# (fw_combat_ignore_rounds set/clear; engine flag carried
# from Book 2/3).
IGNORE_ROUNDS = {89: 2, 239: 2, 284: 2}

# Sect -> last round in which evasion is offered
# (fw_combat_evasion_last_round set/clear). Census: none.
# Sect140 prints "unable to evade ... until the start of the
# third round" but gives no evaded destination (win-only leg),
# so no evasion is offered there either; its weapon-delay leg
# is coded above (decisions.log (e)).
EVASION_LAST = {}

# Sect -> printed weapon bonus overriding the carried default
# for this fight only (fw_weapon_bonus set/clear around the
# combat call; the draft combat arg stays -1 so the carried
# default is replaced by this value while set). Sect234
# prints the empty weapon used during the combat as Club (2).
WEAPON_BONUS = {234: 2}

# Sect -> ENDURANCE lost on entry, before the sect's roll line
# (draft left these unconditional losses uncoded; sect170's
# loss precedes its END-total test, sect330's precedes its
# Phase 3 mech-skill roll). Sect111's identical loss is coded
# in its HAND_MENU "pre" block (its draft knot has no roll
# line to anchor on).
ENTRY_LOSS = {170: 2, 330: 3}
# Sect -> ENDURANCE lost on entry, before the sect's combat call.
ENTRY_LOSS_COMBAT = {119: 1}
# Sect -> [ENDURANCE amounts] lost unconditionally in prose,
# coded before the sect's first unmarked fw_end-lose line.
# Census: none (no second parenthetical loss in this book).
EXTRA_LOSS = {}

# Sect -> (round threshold, [fast target, slow target])
# post-combat round-count gates on combat_rounds. Census:
# none (the one duration leg, sect275, is the immediate form
# below).
ROUND_GATES = {}

# Sect -> (round limit, [win target, survived target])
# immediate round-limit legs: the fight ends when the limit
# round resolves (combat_round_limit + combat_win_at_limit,
# so a kill in the limit round still wins) and the survived
# leg diverts at once, instead of fighting on to a decision.
# Sect275 prints the immediate-exit form (fight still in
# progress at the start of the fifth round: do not continue),
# the Book 3 sect176 shape.
ROUND_LIMITS = {
    275: (4, [161, 128]),
}

# Hand-RNT skill-total sects: the printed roll is coded through
# the fw_skill_test tunnel (kind code per the rules.ink kind
# list); "le" holds cumulative upper bounds on
# fw_skill_test_total for the conditional diverts; "targets"
# holds the matching printed destinations in order. Optional
# "pre" lines run before the roll (sect111's uncoded entry
# loss). Sect22's and sect111's printed item bonuses name
# items with no LIST state in this book, so they stay inert
# (the Book 3 sect26 unlisted-alternative pattern) and no
# "after" adjustment is coded for them.
HAND_MENU = {
    22: {"kind": 5, "le": [9], "targets": [130, 277]},
    34: {"kind": 1, "le": [9], "targets": [186, 233]},
    42: {"kind": 1, "le": [9], "targets": [328, 271]},
    43: {"kind": 3, "le": [5, 9], "targets": [162, 292, 12]},
    44: {"kind": 21, "le": [29], "targets": [140, 279]},
    63: {"kind": 2, "le": [7, 10], "targets": [58, 201, 329]},
    65: {"kind": 1, "le": [9], "targets": [194, 264]},
    68: {"kind": 1, "le": [9], "targets": [313, 192]},
    70: {"kind": 11, "le": [9], "targets": [205, 132]},
    82: {"kind": 1, "le": [9], "targets": [94, 37]},
    111: {"kind": 3, "le": [9], "targets": [273, 72],
          "pre": entry_loss_block(2, 111)},
    123: {"kind": 1, "le": [9], "targets": [194, 264]},
    221: {"kind": 3, "le": [5, 9], "targets": [162, 292, 12]},
    223: {"kind": 2, "le": [7, 10], "targets": [58, 201, 329]},
    224: {"kind": 13, "le": [25, 29], "targets": [333, 170, 102]},
    254: {"kind": 1, "le": [9], "targets": [94, 37]},
    316: {"kind": 6, "le": [9, 14], "targets": [113, 294, 255]},
    348: {"kind": 2, "le": [7, 10], "targets": [58, 201, 329]},
}
# Same printed rolls carried a mech-skill TODO: coded once
# above, so both markers go (dedupe rule). Sect44 carries no
# mech-skill TODO.
HAND_DEDUPE_MECH_SKILL = [22, 34, 42, 43, 63, 65, 68, 70, 82, 111,
                          123, 221, 223, 224, 254, 316, 348]
# Hand-RNT comparison sects: census none in this book.
HAND_COMPARE = {}
# Hand-RNT parity sect: sect -> [even target, odd target].
HAND_PARITY = {86: [197, 73], 222: [73, 197]}
# Quiet (silent-boring) classification: every branch of each
# menu/parity sect is a pure range/parity on the printed roll
# plus turn-to, with no outcome text, no END loss and no post
# text in the source choices, so branch labels and any pick
# line are suppressed and only the silent roll, the
# tunnel/comparison and the conditional diverts run.
HAND_SILENT = list(HAND_MENU) + list(HAND_COMPARE) + list(HAND_PARITY)
HAND_LOUD = []
# Prompt sentences the draft might leave in silent hand knots:
# generic RNT / skill-sum instruction sentences, stripped at
# sentence level from prose lines only. HAND_PROMPT_DROPS pins
# the measured per-sect drop count (every silent hand-menu /
# parity sect here already had its prompts stripped by the
# draft); a mismatch fails loud so a draft change forces a
# deliberate pin update.
HAND_PROMPT_RES = [
    re.compile(r"^\s*(then\s+|now,?\s+)?pick a number from the random number table\b",
               re.IGNORECASE),
    re.compile(r"^\s*add together\b.*\b(levels?|skills?|totals?|scores?)\b",
               re.IGNORECASE),
]
HAND_PROMPT_DROPS = {}

# Hand-RNT loss-equals-pick sects: census none in this book.
HAND_LOSS = {}

# END-total candidate rolls (decisions.log (g)): sects whose
# draft knots already carry a silent pure-pick roll block with
# a placeholder cutoff instead of the printed skill total, and
# which carry no hand-rnt TODO (sects 190/272 carry no TODO at
# all; sects 170/175 carry mech-item, coded in Phase 3). The
# printed roll is re-coded in place through fw_skill_test
# (kinds 21/22); targets are the printed destinations in the
# draft block's order. Sect272 retains its prompt and
# threshold prose sentences in the draft, pinned below.
CANDIDATE_SKILL_RNT = {
    170: {"kind": 22, "le": [24], "targets": [269, 77]},
    175: {"kind": 22, "le": [24], "targets": [261, 5]},
    190: {"kind": 21, "le": [26], "targets": [159, 291]},
    272: {"kind": 21, "le": [17], "targets": [63, 149]},
}
CANDIDATE_PROMPT_DROPS = {272: 2}
CANDIDATE_THRESH_DROPS = {272: 2}
THRESH_PROSE_RE = re.compile(
    r"^\s*If (your|the) (final )?total\b", re.IGNORECASE)

# Nav-mech possess-fact conditional diverts: sect -> (condition,
# [then target, else target]). A list condition means the
# either-of-listed-items temp-flag block emitted by
# nav_divert_block. Unlisted disjuncts named in print beside
# the coded items (sect19 lighter; sects 96/115/300 viewer)
# have no LIST state and stay inert.
NAV_DIVERT = {
    19: (["SolarTorch", "BoxOfMatches"], [190, 44]),
    96: (["Binoculars", "Telescope"], [49, 223]),
    115: (["Binoculars", "Telescope"], [276, 301]),
    207: ("missile_weapons ? Rifle", [36, 154]),
    218: (ANY_FIRE, [34, 119]),
    300: (["Binoculars", "Telescope"], [251, 338]),
    318: ("backpack_items ? CBRadio", [43, 221]),
    # Review round (j): sect213 possess-fact divert missed at the
    # port (its menu legs carried the print targets 118/244 but
    # stayed ungated self-report choices).
    213: ("backpack_items ? FireExtinguisher", [118, 244]),
}
# Nav-mech three-way fact divert: census none in this book.
NAV_DIVERT3 = {}
# Nav-mech wish/item gated menu choices: sect -> {choice index:
# gate condition}. Ungated choices stay unconditional. Firing
# wishes gate on missile possession where the print gates on
# possession (sects 59/196/259/282/314); the ammunition spend
# itself stays Phase 3 content. Sect8's second choice gates
# on having no close combat weapon left.
NAV_GATE = {
    8: {1: "close_weapon_count() == 0"},
    # Review round (k): print "wish ... and are able to do so"
    # firing wishes (census: exactly these 9 sects in print).
    # Sect33's wish is choice 1 (choice 0 is the dive); sect36
    # is rifle-specific (sect95 charges fw_shoot(4)). The rest
    # are kind-unspecified and gate on ANY_FIRE, the sect218
    # coded translation (possess a missile weapon + sufficient
    # ammunition for one round of fire), as in Books 2/3.
    33: {1: ANY_FIRE},
    36: {0: "can_fire(4)"},
    37: {0: ANY_FIRE},
    91: {0: ANY_FIRE},
    94: {0: ANY_FIRE},
    157: {0: ANY_FIRE},
    217: {0: ANY_FIRE},
    328: {0: ANY_FIRE},
    331: {0: ANY_FIRE},
    # Review round (l): sect173's wish to give the Crazies some
    # Medi-kit units diverts to sect265, which prints a fixed
    # "erase three units" charge. Gate the choice on holding
    # the full three (the sect36 able-fire shape): below three
    # units the printed charge cannot be made and the give
    # prose would play free. Both legs converge on sect29
    # (265 -> 29), so no route is lost by hiding the choice.
    173: {0: "medikit_units >= 3"},
    41: {3: "backpack_items ? HEGrenade"},
    59: {0: MISSILE_GATE},
    130: {2: "backpack_items ? HEGrenade"},
    198: {3: "backpack_items ? HEGrenade"},
    259: {0: MISSILE_GATE},
    282: {0: MISSILE_GATE},
    304: {0: "backpack_items ? HEGrenade"},
    314: {0: MISSILE_GATE},
}
# Review round (k): the 9 able-fire gate sects above carry no
# draft nav-mech TODO (untodoed hand-overs, the sect213 shape),
# so their TODO removal is expect=False; every port-era gate
# keeps the fail-loud expect.
# Review round (l) adds sect173 (likewise no draft TODO; its
# only marker is the P2 verdict-only line).
NAV_GATE_NO_TODO = {33, 36, 37, 91, 94, 157, 173, 217, 328, 331}
# Sect196 partial gate: choices 0 (HE Grenade, LIST) and 2
# (missile weapon) coded here; choice 1 (tear-gas grenade)
# has no LIST state and stays player-selectable per the
# unlisted-item pattern, so the nav-mech marker goes with the
# ruling recorded in decisions.log (f).
NAV_GATE_PARTIAL = {
    196: {0: "backpack_items ? HEGrenade", 2: MISSILE_GATE},
}

# 1-link-other verdicts: inert divert, TODO removed by verdict
# only. No code change in these sects. Sect337's coded leg is
# the cannot-solve destination of the answer-number puzzle
# (decisions.log (g)); sects 16/284/312 are its orphan cluster.
LINK1_VERDICT_SECTS = [16, 47, 60, 69, 99, 113, 134, 159, 167, 203,
                       206, 215, 255, 265, 294, 312, 322, 337, 341]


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


def apply_extra_loss(lines, sid):
    """Loud unconditional ENDURANCE losses before the first
    unmarked draft fw_end-lose line (or fail loud if none)."""
    if sid not in EXTRA_LOSS:
        return False
    if any("P1: entry-loss sect%d" % sid in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines)
            if ln.strip().startswith("~ fw_end = fw_end -")
            and "// P1:" not in ln]
    if len(idxs) != 1:
        raise PatchError(
            "sect%d: extra-loss needs exactly 1 unmarked lose line" % sid)
    blk = []
    for n in EXTRA_LOSS[sid]:
        blk.extend(entry_loss_block(n, sid))
    lines[idxs[0]:idxs[0]] = blk
    return True


def _combat_flag_wrap(lines, sid, table, var, label):
    """Set/clear a caller-set combat global around the combat call."""
    if sid not in table:
        return False
    if any("P1: %s set sect%d" % (label, sid) in ln for ln in lines):
        return False
    idxs = [i for i, ln in enumerate(lines) if COMBAT_LINE_RE.match(ln)]
    if len(idxs) != 1:
        raise PatchError("sect%d: %s needs exactly 1 combat call" % (sid, label))
    i = idxs[0]
    indent = COMBAT_LINE_RE.match(lines[i]).group(1)
    lines[i:i] = ["%s~ %s = %d // P1: %s set sect%d"
                  % (indent, var, table[sid], label, sid)]
    lines[i + 2:i + 2] = ["%s~ %s = 0 // P1: %s clear sect%d"
                          % (indent, var, label, sid)]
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
    """Set/clear fw_weapon_delay_rounds around the combat call."""
    return _combat_flag_wrap(lines, sid, WEAPON_DELAY,
                             "fw_weapon_delay_rounds", "weapon-delay")


def apply_ignore_first(lines, sid):
    """Set/clear combat_ignore_first around the combat call."""
    return _combat_flag_wrap(lines, sid, IGNORE_FIRST,
                             "combat_ignore_first", "ignore-first")


def apply_ignore_rounds(lines, sid):
    """Set/clear fw_combat_ignore_rounds around the combat call."""
    return _combat_flag_wrap(lines, sid, IGNORE_ROUNDS,
                             "fw_combat_ignore_rounds", "ignore-rounds")


def apply_evasion_last(lines, sid):
    """Set/clear fw_combat_evasion_last_round around the call."""
    return _combat_flag_wrap(lines, sid, EVASION_LAST,
                             "fw_combat_evasion_last_round", "evasion-last")


def apply_weapon_bonus(lines, sid):
    """Set/clear the printed weapon-bonus override (fw_weapon_bonus)."""
    return _combat_flag_wrap(lines, sid, WEAPON_BONUS,
                             "fw_weapon_bonus", "weapon-bonus")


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
    Optional spec["pre"] lines precede the roll, spec["after"]
    lines follow the tunnel call.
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
    out.extend(spec.get("pre", []))
    out.append("~ temp roll = roll_rnt()")
    out.append("-> fw_skill_test(roll, %d) ->" % spec["kind"])
    out.extend(spec.get("after", []))
    if not silent:
        out.append("**You pick {roll}.**")
    out.extend(branches_block(spec))
    return out


def strip_hand_prompts(lines, sid, drops_table):
    """Drop residual RNT prompt sentences from prose lines.

    Silent hand sects only: the draft stripper cannot see every
    shape. Sentence-level, prose lines only; code/choice/bold
    lines are untouched and a line with no drop is kept
    byte-identical. The drop count must match the pinned table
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
    want = drops_table.get(sid, 0)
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
        strip_hand_prompts(lines, sid, HAND_PROMPT_DROPS)
    return True


def apply_hand_compare(lines, sid):
    """Silent comparison roll: cond on the pick/skill total."""
    spec = HAND_COMPARE.get(sid)
    if spec is None:
        return False
    if any("P1: hand-rnt compare sect%d" % sid in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != spec["draft_targets"]:
        raise PatchError("sect%d: hand compare draft targets drifted" % sid)
    out = ["// P1: hand-rnt compare sect%d silent (boring turn-to, "
           "no stakes text)" % sid,
           "~ temp roll = roll_rnt()"]
    out.extend(spec.get("pre", []))
    out.append("{%s:" % spec["cond"])
    out.append("    -> sect%d" % spec["targets"][0])
    out.append("- else:")
    out.append("    -> sect%d" % spec["targets"][1])
    out.append("}")
    lines[idxs[0]:idxs[-1] + 1] = out
    strip_hand_prompts(lines, sid, HAND_PROMPT_DROPS)
    return True


def apply_hand_parity(lines, sid):
    """Silent parity roll: even pick vs odd pick."""
    targets = HAND_PARITY.get(sid)
    if targets is None:
        return False
    if any("P1: hand-rnt parity sect%d" % sid in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != targets:
        raise PatchError("sect%d: hand parity targets drifted" % sid)
    out = ["// P1: hand-rnt parity sect%d silent (boring turn-to, "
           "no stakes text)" % sid,
           "~ temp roll = roll_rnt()",
           "{roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8:",
           "    -> sect%d" % targets[0],
           "- else:",
           "    -> sect%d" % targets[1],
           "}"]
    lines[idxs[0]:idxs[-1] + 1] = out
    strip_hand_prompts(lines, sid, HAND_PROMPT_DROPS)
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
        '{" "}**You lose {p1_loss} ENDURANCE. (ENDURANCE: {fw_end})**',
        "~ check_death()",
        "{fw_dead:",
        "    -> game_over",
        "}",
    ])
    lines[ridx + 2:ridx + 2] = block
    return True


def apply_candidate_skill_rnt(lines, sid):
    """Re-code a draft pure-pick roll block as the printed
    END-total test through fw_skill_test (silent presentation:
    any draft pick line inside the block goes with it)."""
    spec = CANDIDATE_SKILL_RNT.get(sid)
    if spec is None:
        return False
    if any("P1: skill-test sect%d" % sid in ln for ln in lines):
        return False
    ridxs = [i for i, ln in enumerate(lines)
             if ln.strip() == "~ temp roll = roll_rnt()"]
    if len(ridxs) != 1:
        raise PatchError("sect%d: candidate needs a unique roll line" % sid)
    ridx = ridxs[0]
    bend = None
    for j in range(ridx + 1, len(lines)):
        if lines[j].startswith("}"):
            bend = j
            break
    if bend is None:
        raise PatchError("sect%d: candidate roll block end not found" % sid)
    tgts = []
    for ln in lines[ridx + 1:bend + 1]:
        if ln.strip().startswith("//"):
            continue
        for m in DIVERT_RE.finditer(ln):
            tgts.append(int(m.group(1)))
    if tgts != spec["targets"]:
        raise PatchError("sect%d: candidate roll block targets drifted" % sid)
    new = ["-> fw_skill_test(roll, %d) -> // P1: skill-test sect%d"
           % (spec["kind"], sid)]
    new.extend(branches_block(spec))
    lines[ridx + 1:bend + 1] = new
    strip_hand_prompts(lines, sid, CANDIDATE_PROMPT_DROPS)
    # Threshold prose lines the draft left as plain text
    # (sect272) go with the silent coding; count is pinned.
    kept = []
    tdrops = 0
    for ln in lines:
        s = ln.strip()
        if (s and not s.startswith(("//", "+", "~", "{", "}", "-", "->"))
                and THRESH_PROSE_RE.match(s)):
            tdrops += 1
            continue
        kept.append(ln)
    want = CANDIDATE_THRESH_DROPS.get(sid, 0)
    if tdrops != want:
        raise PatchError(
            "sect%d: candidate threshold-prose drops %d != pinned %d"
            % (sid, tdrops, want))
    lines[:] = kept
    return True


def nav_divert_block(sid, cond, targets):
    out = ["// P1: nav-gate sect%d" % sid]
    if isinstance(cond, (list, tuple)):
        out.append("~ temp nav_item = 0")
        for item in cond:
            out.append("{backpack_items ? %s:" % item)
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


def apply_nav_divert3(lines, sid):
    entry = NAV_DIVERT3.get(sid)
    if entry is None:
        return False
    conds, targets = entry
    if any("P1: nav-gate3 sect%d" % sid in ln for ln in lines):
        return False
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != targets:
        raise PatchError("sect%d: nav3 menu targets drifted" % sid)
    # Sequential single-condition diverts (a multi-branch
    # conditional on list-query conditions does not parse).
    out = ["// P1: nav-gate3 sect%d" % sid,
           "{%s:" % conds[0],
           "    -> sect%d" % targets[0],
           "}",
           "{%s:" % conds[1],
           "    -> sect%d" % targets[1],
           "}",
           "-> sect%d" % targets[2],
           ]
    lines[idxs[0]:idxs[-1] + 1] = out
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


def apply_round_limit(lines, sid):
    """Immediate round-limit leg: round-limit flags around the
    combat call and a combat_result gate replacing the win/lose
    menu (win in the limit round still wins via win-at-limit)."""
    entry = ROUND_LIMITS.get(sid)
    if entry is None:
        return False
    if any("P1: round-limit-gate sect%d" % sid in ln for ln in lines):
        return False
    limit, targets = entry
    _combat_flag_wrap(lines, sid, {sid: limit}, "combat_round_limit",
                      "round-limit")
    _combat_flag_wrap(lines, sid, {sid: 1}, "combat_win_at_limit",
                      "win-at-limit")
    idxs = find_choice_lines(lines)
    choice_range_check(lines, idxs, sid)
    if choice_targets(lines, idxs) != targets:
        raise PatchError("sect%d: round-limit menu targets drifted" % sid)
    indent = CHOICE_RE.match(lines[idxs[0]]).group(1)
    out = _moved_bold_labels(lines, idxs, sid, indent)
    out.append("%s// P1: round-limit-gate sect%d" % (indent, sid))
    out.append('%s{combat_result == "win":' % indent)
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
    if apply_extra_loss(lines, sid):
        counts["extra-loss"] += 1
    if apply_temp_mod(lines, sid):
        counts["temp-mods"] += 1
        remove_todo(lines, "temp-mods", sid, expect=True)
    if apply_weapon_delay(lines, sid):
        counts["weapon-delay"] += 1
    if apply_ignore_first(lines, sid):
        counts["ignore-first"] += 1
    if apply_ignore_rounds(lines, sid):
        counts["ignore-rounds"] += 1
    if apply_evasion_last(lines, sid):
        counts["evasion-last"] += 1
    if apply_weapon_bonus(lines, sid):
        counts["weapon-bonus"] += 1
    if sid in HAND_MENU:
        if apply_hand_menu(lines, sid):
            counts["hand-rnt"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
            if sid in HAND_DEDUPE_MECH_SKILL:
                if remove_todo(lines, "mech-skill", sid, expect=True):
                    counts["mech-skill-dedupe"] += 1
    elif sid in HAND_COMPARE:
        if apply_hand_compare(lines, sid):
            counts["hand-rnt-compare"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
    elif sid in HAND_PARITY:
        if apply_hand_parity(lines, sid):
            counts["hand-rnt-parity"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
    elif sid in HAND_LOSS:
        if apply_hand_loss(lines, sid):
            counts["hand-rnt-loss"] += 1
            remove_todo(lines, "hand-rnt", sid, expect=True)
    if apply_candidate_skill_rnt(lines, sid):
        counts["candidate-skill-rnt"] += 1
    if apply_round_limit(lines, sid):
        counts["round-limit"] += 1
    if apply_round_gate(lines, sid):
        counts["round-gate"] += 1
    if apply_nav_divert(lines, sid):
        counts["nav-mech"] += 1
        # Sect213's draft knot carries no nav-mech TODO at all
        # (review round (j) hand-over row, like sect45's thresh
        # row in enrich_p2), so its removal is expect=False;
        # every other nav divert keeps the fail-loud expect.
        remove_todo(lines, "nav-mech", sid, expect=(sid != 213))
    if apply_nav_divert3(lines, sid):
        counts["nav-mech3"] += 1
        remove_todo(lines, "nav-mech", sid, expect=True)
    if sid in NAV_GATE:
        applied_gate = apply_nav_gate(lines, sid, NAV_GATE[sid])
        if applied_gate:
            counts["nav-mech-gate"] += 1
        # expect=False: a re-run finds the gate prefix already
        # in place (apply returns False) and the marker gone.
        # Review round (k) sects carry no draft TODO at all (see
        # NAV_GATE_NO_TODO), so they never expect the line.
        remove_todo(lines, "nav-mech", sid,
                    expect=applied_gate and sid not in NAV_GATE_NO_TODO)
    if sid in NAV_GATE_PARTIAL:
        applied_gate = apply_nav_gate(lines, sid, NAV_GATE_PARTIAL[sid])
        if applied_gate:
            counts["nav-mech-gate-partial"] += 1
        remove_todo(lines, "nav-mech", sid, expect=applied_gate)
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
