#!/usr/bin/env python3
"""Executable Ink harness — drives the REAL compiled Ink runtime.

Vendored for this repo.  The play-session mechanics (scratch variant
compilation, prompted play driving, snapshot/restore) are adapted
from a sibling-series harness (exact path held outside tracked
files per the no-local-paths gate; see decisions.log (v)); the ledger
tracker, tunnel probe scenarios and oracles are Freeway Warrior
retargets (ammo pouch / backpack / END / skills instead of the
sibling currency model).  See book01/decisions.log (v).

Default wired run (what tools/build.py invokes: --book NN only):
builds ONE scratch variant with (a) an FWLEDGER tracker line at every
section head, (b) a tunnel-probe block at the sect1 head that resets
the ledger, calls each Phase 2 tunnel at its refusal/charge boundary
and snapshots the ledger after every scenario (FWPROBE lines), and
(c) the constant-RNT toolkit variant (digit from qa_config
harness_rnt) so the whole run is deterministic; then plays it with
the seeded advance policy for qa_config harness_steps prompts,
checks every ledger observation against the Freeway invariants
(alive END in 1..max, no dead section entry, temp_cs_mod == 0 at
entry, pouch weighted <= 40, backpack <= 10, drinks <= 4, counters
non-negative, at most 2 close / 3 missile weapons, Hunting Knife
mirror consistent), checks every probe snapshot against its exact
expected field values, and verifies snapshot/restore equivalence.

Manual modes: --ledger / --probes / --rnt D / --policy {first,last,
advance,random} / --steps N / --seed N / --snapshot-at N (0 disables
the snapshot).  Any explicit mode flag switches off the wired
defaults (no variant is compiled unless ledger, probes or rnt asks
for one).
Scratch JSON lives in a temp dir (play mode drops a .bin beside the
JSON, so the repo build dir is never touched).  Tool resolution is
$INKCPP_CL / $INKLECATE, else PATH (never a hard-coded local path).

Output is counts/hashes/section tags only — NEVER story text (the
transcript itself stays in memory / the temp dir only).
Exit 0 pass, 1 harness fail, 2 usage/env error.  Stdlib only.
"""
import argparse
import collections
import hashlib
import os
import pathlib
import random
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

FW_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PROMPT = b"?>"
CHOICE_LINE_RE = re.compile(r"^\s*(\d+):\s")
RNT_LINE = "~ return RANDOM(0, 9)"
SECT_HEADER_RE = re.compile(r"^===+\s*sect(\d+)\s*===+\s*$")

_FIELDS = ("E", "EM", "CS", "D", "S", "F", "T", "P", "M", "W", "K",
           "A9", "A7", "A12", "PU", "PN", "CN", "MN", "KN", "HK",
           "HM", "TC", "DE", "ST", "SPR")
_FIELD_NAMES = {"E": "end", "EM": "end_max", "CS": "cs", "D": "driving",
                "S": "shooting", "F": "fieldcraft", "T": "stealth",
                "P": "perception", "M": "meals", "W": "drinks",
                "K": "medikits", "A9": "ammo9", "A7": "ammo762",
                "A12": "ammo12g", "PU": "pack_used", "PN": "pack_n",
                "CN": "close_n", "MN": "missile_n", "KN": "knife",
                "HK": "has_knife", "HM": "has_machete",
                "TC": "temp_cs_mod", "DE": "dead",
                "ST": "skill_total", "SPR": "skill_pick"}


_INK_VARS = {
    "E": "fw_end", "EM": "fw_end_max", "CS": "fw_cs", "D": "fw_driving",
    "S": "fw_shooting", "F": "fw_fieldcraft", "T": "fw_stealth",
    "P": "fw_perception", "M": "meals", "W": "water_drinks",
    "K": "medikit_units", "A9": "ammo_9mm", "A7": "ammo_762",
    "A12": "ammo_12g", "PU": "backpack_count()",
    "PN": "LIST_COUNT(backpack_items)",
    "CN": "close_weapon_count()", "MN": "missile_weapon_count()",
    "KN": "fw_has_knife", "HK": "close_weapons ? HuntingKnife",
    "HM": "fw_has_machete",
    "TC": "temp_cs_mod", "DE": "fw_dead",
    "ST": "fw_skill_test_total", "SPR": "fw_skill_test_pick",
}


def _tracker_line():
    body = ";".join("%s{%s}" % (f, _INK_VARS[f]) for f in _FIELDS)
    return '{" "}FWLEDGER;%s;ENDSNAP' % body


def _probe_line(tag):
    body = ";".join("%s{%s}" % (f, _INK_VARS[f]) for f in _FIELDS)
    return '{" "}FWPROBE;%s;%s;ENDSNAP' % (tag, body)


def _make_snap_re():
    return re.compile(
        r"(FWLEDGER|FWPROBE)(?:;(\w+))?;"
        + ";".join(r"%s(-?\d+|true|false|True|False)" % f for f in _FIELDS)
        + r";ENDSNAP")


_SNAP_RE = _make_snap_re()


def _parse_snaps(stdout_bytes):
    text = stdout_bytes.decode("utf-8", "replace")
    ledgers, probes = [], {}
    for m in _SNAP_RE.finditer(text):
        fields = {}
        for name, val in zip(_FIELDS, m.groups()[2:]):
            fields[_FIELD_NAMES[name]] = \
                (1 if val[:1] in "tT" else 0) if val in \
                ("true", "false", "True", "False") else int(val)
        if m.group(1) == "FWLEDGER":
            ledgers.append(fields)
        else:
            probes[m.group(2)] = fields
    return ledgers, probes


def check_ledger(obs):
    """Freeway ledger invariants over section-entry observations."""
    v = collections.Counter()
    for o in obs:
        if o["dead"] == 1:
            v["dead_at_sect_entry"] += 1
        elif o["end"] < 1:
            v["end_nonpositive_alive"] += 1
        if o["end_max"] > 0 and o["end"] > o["end_max"]:
            v["end_over_max"] += 1
        if o["temp_cs_mod"] != 0:
            v["temp_mod_leak"] += 1
        if o["ammo9"] + 2 * o["ammo762"] + 4 * o["ammo12g"] > 40:
            v["pouch_over_cap"] += 1
        if o["pack_used"] > 10:
            v["pack_over_cap"] += 1
        if o["drinks"] > 4:
            v["drinks_over_cap"] += 1
        if o["medikits"] > 12:
            v["medikits_over_cap"] += 1
        if o["end_max"] > 29 or (0 < o["end_max"] < 20):
            v["end_max_out_of_range"] += 1
        if o["cs"] > 19 or (0 < o["cs"] < 10):
            v["cs_out_of_range"] += 1
        # Legal ceiling is 19 series-wide: fresh 7 (3+4), +4 per
        # completed book; Book 4 veterans enter up to 15 then
        # allocate +4 (review round (k)), so the old >16 line
        # was a latent false positive there (round (l)).
        if max(o["driving"], o["shooting"], o["fieldcraft"],
               o["stealth"], o["perception"]) > 19:
            v["skill_over_19"] += 1
        if min(o["meals"], o["drinks"], o["medikits"], o["ammo9"],
               o["ammo762"], o["ammo12g"], o["pack_n"], o["pack_used"],
               o["driving"], o["shooting"], o["fieldcraft"],
               o["stealth"], o["perception"]) < 0:
            v["counter_negative"] += 1
        if o["close_n"] > 2:
            v["close_weapons_over"] += 1
        if o["missile_n"] > 3:
            v["missile_weapons_over"] += 1
        if o["knife"] != o["has_knife"]:
            v["knife_mirror_mismatch"] += 1
        if o.get("has_machete", 0) not in (0, 1) \
                or (o.get("has_machete", 0) == 1 and o["close_n"] == 0):
            v["machete_mirror_mismatch"] += 1
        for _cf in ("combat_ignore_first", "combat_ignore_rounds",
                    "evasion_last", "weapon_delay", "round_limit",
                    "win_at_limit"):
            if o.get(_cf):
                v["combat_flag_leak"] += 1
        if "weapon_adj" in o and o["weapon_adj"] not in (-1, 0, 2):
            v["weapon_adj_out_of_range"] += 1
        if "p2_rounds" in o and o["p2_rounds"] < 0:
            v["p2_rounds_negative"] += 1
        if "p2_rounds" in o and o["p2_rounds"] > 8:
            v["p2_rounds_over_8"] += 1
        if "last_kind" in o and o["last_kind"] not in (0, 1, 2, 3, 4):
            v["last_kind_out_of_range"] += 1
        if "stealth_extra" in o and o["stealth_extra"] not in (0, 2):
            v["stealth_extra_out_of_range"] += 1
        if o.get("stealth_extra") == 2 and "leviathan" in o and not o["leviathan"]:
            v["leviathan_penalty_without_leviathan"] += 1
        if o.get("leviathan") and "stealth_extra" in o and o["stealth_extra"] != 2:
            v["leviathan_without_penalty"] += 1
    if not obs:
        v["no_observations"] += 1
        return v, {}
    ends = [o["end"] for o in obs]
    summary = {
        "obs": len(obs),
        "end_first": ends[0], "end_last": ends[-1],
        "end_min": min(ends), "end_max_seen": max(ends),
        "pack_used_max": max(o["pack_used"] for o in obs),
        "pouch_max": max(o["ammo9"] + 2 * o["ammo762"]
                         + 4 * o["ammo12g"] for o in obs),
        "dead_obs": sum(1 for o in obs if o["dead"] == 1),
        "temp_max_abs": max(abs(o["temp_cs_mod"]) for o in obs),
        "sha256": hashlib.sha256(
            "".join("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,"
                    "%d,%d,%d,%d,%d;" % (
                        o["end"], o["end_max"], o["cs"], o["driving"],
                        o["shooting"], o["fieldcraft"], o["stealth"],
                        o["perception"], o["meals"], o["drinks"],
                        o["medikits"], o["ammo9"], o["ammo762"],
                        o["ammo12g"], o["pack_used"], o["pack_n"],
                        o["close_n"], o["missile_n"], o["knife"],
                        o["has_knife"], o["dead"])
                    for o in obs).encode()).hexdigest(),
    }
    return v, summary


# ---------------- tunnel probe scenarios ----------------

_RESET = ["~ fw_dead = 0", "~ temp_cs_mod = 0", "~ fw_end_max = 20",
          "~ fw_end = 20", "~ fw_cs = 12", "~ fw_driving = 4",
          "~ fw_shooting = 5", "~ fw_fieldcraft = 3", "~ fw_stealth = 6",
          "~ fw_perception = 4", "~ meals = 0", "~ water_drinks = 0",
          "~ medikit_units = 0", "~ ammo_9mm = 0", "~ ammo_762 = 0",
          "~ ammo_12g = 0", "~ backpack_items = ()",
          "~ close_weapons = ()", "~ missile_weapons = ()",
          "~ fw_has_knife = 0", "~ fw_has_machete = 0",
          "~ combat_ignore_first = 0", "~ fw_combat_ignore_rounds = 0",
          "~ fw_combat_evasion_last_round = 0",
          "~ fw_weapon_delay_rounds = 0", "~ combat_round_limit = 0",
          "~ combat_win_at_limit = 0",
          "~ fw_skill_test_total = 0",
          "~ fw_skill_test_pick = 0", "~ fw_p2_rounds = 0"]


def _scenarios(extra_kinds=(), extras=()):
    """(lines, expected) pairs; expected maps tag -> exact fields."""
    groups = []

    def grp(setup, calls, tag, expect, mid=None):
        lines = list(_RESET) + setup + calls
        exp = {tag: expect}
        if mid is not None:
            mlines, mtag, mexpect = mid
            lines = list(_RESET) + setup + mlines + calls
            exp = {mtag: mexpect, tag: expect}
        groups.append((lines, exp))

    grp(["~ meals = 10"], ["-> fw_give_pack(1) ->"], "P01",
        {"meals": 10, "pack_n": 0, "pack_used": 10})
    grp(["~ meals = 9"], ["-> fw_give_meals(2) ->"], "P02",
        {"meals": 9, "pack_used": 9})
    grp(["~ meals = 9"], ["-> fw_give_meals(1) ->"], "P03",
        {"meals": 10, "pack_used": 10})
    grp(["~ ammo_9mm = 38"], ["-> fw_give_ammo(1, 4) ->"], "P04",
        {"ammo9": 38})
    grp(["~ ammo_762 = 19"], ["-> fw_give_ammo(2, 2) ->"], "P05",
        {"ammo762": 19})
    grp(["~ ammo_12g = 9"], ["-> fw_give_ammo(3, 1) ->"], "P06B",
        {"ammo12g": 10},
        mid=(["-> fw_give_ammo(3, 2) ->"], "P06", {"ammo12g": 9}))
    grp(["~ missile_weapons = (Pistol)", "~ ammo_9mm = 5"],
        ["-> fw_shoot(1) ->"], "P07", {"ammo9": 4, "missile_n": 1})
    grp(["~ missile_weapons = (MachinePistol)", "~ ammo_9mm = 12"],
        ["-> fw_shoot(2) ->"], "P08", {"ammo9": 6})
    grp(["~ missile_weapons = (MachinePistol)", "~ ammo_9mm = 0"],
        ["-> fw_shoot(2) ->"], "P09", {"ammo9": 0})
    grp(["~ missile_weapons = (Shotgun, Rifle)", "~ ammo_12g = 2",
         "~ ammo_762 = 3"],
        ["-> fw_shoot(3) ->", "-> fw_shoot(4) ->"], "P10",
        {"ammo12g": 1, "ammo762": 2})
    grp(["~ missile_weapons = (Pistol)", "~ ammo_9mm = 5"],
        ["-> fw_shoot_n(1, 3) ->"], "P11B", {"ammo9": 2},
        mid=(["-> fw_shoot_n(1, 6) ->"], "P11", {"ammo9": 5}))
    grp(["~ meals = 2"], ["-> fw_offer_meal ->"], "P12",
        {"meals": 1, "end": 20})
    grp(["~ meals = 0"], ["-> fw_offer_meal ->"], "P13",
        {"meals": 0, "end": 17})
    grp(["~ water_drinks = 2"], ["-> fw_offer_drink ->"], "P14",
        {"drinks": 1, "end": 20})
    grp(["~ water_drinks = 0"], ["-> fw_offer_drink ->"], "P15",
        {"drinks": 0, "end": 17})
    grp(["~ medikit_units = 2", "~ fw_end = 10"],
        ["-> fw_offer_medikit ->"], "P16",
        {"medikits": 1, "end": 13})
    grp(["~ medikit_units = 1", "~ fw_end = 19"],
        ["-> fw_offer_medikit ->"], "P17",
        {"medikits": 0, "end": 20})
    grp(["~ medikit_units = 1", "~ fw_end = 20"],
        ["-> fw_offer_medikit ->"], "P18",
        {"medikits": 1, "end": 20})
    grp(["~ water_drinks = 3"], ["-> fw_give_drinks(2) ->"], "P19",
        {"drinks": 4})
    grp(["~ medikit_units = 0", "~ water_drinks = 1"],
        ["-> fw_refill_water_cost1 ->"], "P20",
        {"medikits": 0, "drinks": 1})
    grp(["~ medikit_units = 1", "~ water_drinks = 1"],
        ["-> fw_refill_water_cost1 ->"], "P21",
        {"medikits": 0, "drinks": 4})
    grp([], ["-> fw_skill_test(3, 1) ->"], "P22",
        {"skill_total": 8, "skill_pick": 3, "shooting": 5,
         "driving": 4, "fieldcraft": 3, "stealth": 6, "perception": 4})
    grp(["~ meals = 7", "~ missile_weapons = (Pistol)"],
        ["-> fw_skill_test(2, 3) ->"], "P23", {"skill_total": 6})
    grp(["~ meals = 7", "~ missile_weapons = (Pistol)"],
        ["-> fw_skill_test(2, 16) ->"], "P24", {"skill_total": 3})
    grp(["~ medikit_units = 4"], ["-> fw_skill_test(5, 14) ->"], "P25",
        {"skill_total": 9})
    # Book-gated extra skill kinds (qa_config harness_skill_probe_kinds;
    # kinds 19/20 exist only in Book 3 rules, kinds 21/22 only in
    # Book 4 rules. RESET: END 20, Driving 4, Stealth 6, Perception 4,
    # pick 3. Kind 20 setup fills the Backpack (Meals 10) so effective
    # Stealth would be 3: expected 29 pins raw Stealth. Kind 19 setup
    # raises Driving alone (6): expected 29 pins END+Driving, not
    # END+Perception (Perception stays 4). Kind 21 setup raises
    # Perception alone (7): expected 30 pins END+Perception.
    # Kind 22 setup lowers END to 17 and raises Driving/Perception:
    # expected 20 pins END alone.
    if 19 in extra_kinds:
        grp(["~ fw_driving = 6"], ["-> fw_skill_test(3, 19) ->"], "P32",
            {"skill_total": 29})
    if 20 in extra_kinds:
        grp(["~ meals = 10"], ["-> fw_skill_test(3, 20) ->"], "P33",
            {"skill_total": 29})
    if 21 in extra_kinds:
        grp(["~ fw_perception = 7"], ["-> fw_skill_test(3, 21) ->"], "P62",
            {"skill_total": 30})
    if 22 in extra_kinds:
        grp(["~ fw_end = 17", "~ fw_driving = 7", "~ fw_perception = 7"],
            ["-> fw_skill_test(3, 22) ->"], "P63", {"skill_total": 20})
    if 23 in extra_kinds:
        # Book 4 sect343: Field Craft (RESET 3, raised to 5 here)
        # +3 for a held Flexible Saw: pick 3 + 5 + 3 = 11. Dropping
        # the possession leg reads 8 and fails.
        grp(["~ backpack_items = (FlexibleSaw)", "~ fw_fieldcraft = 5"],
            ["-> fw_skill_test(3, 23) ->"], "P64", {"skill_total": 11})
    if 11 in extra_kinds:
        # Review round (k) Book 4: Shooting + Perception (sects
        # 70/158). RESET Perception is raised alone to 7, so a
        # Shooting+Driving swap reads 12, not the expected 15
        # (pick 3 + Shooting 5 + Perception 7).
        grp(["~ fw_perception = 7"], ["-> fw_skill_test(3, 11) ->"],
            "P65", {"skill_total": 15})
    if 12 in extra_kinds:
        # Review round (k) Book 4: Field Craft + Stealth (sect31).
        # RESET Stealth is raised alone to 9 (empty pack, so the
        # effective value is 9): a Field+Perception swap reads
        # 10, not the expected 15 (pick 3 + Field Craft 3 +
        # Stealth 9).
        grp(["~ fw_stealth = 9"], ["-> fw_skill_test(3, 12) ->"],
            "P66", {"skill_total": 15})
    if 13 in extra_kinds:
        # Review round (k) Book 4: ENDURANCE + Stealth (sects
        # 214/224/245). RESET Stealth raised alone to 9 (END 20):
        # an END+Driving swap reads 27, not the expected 32
        # (pick 3 + END 20 + Stealth 9).
        grp(["~ fw_stealth = 9"], ["-> fw_skill_test(3, 13) ->"],
            "P67", {"skill_total": 32})
    # Final series review: kinds used in Books 1/2 chunks but
    # previously unprobed there (RESET bases in the skill_kinds
    # comment below: pick 3, Driving 4, Shooting 5, Field 3,
    # Stealth 6 effective 6 empty-pack, Perception 4, END 20,
    # fw_p2_rounds 0).
    if 7 in extra_kinds:
        # Driving + effective Stealth (Book 1 sects). Driving
        # raised alone to 6: expected 15 (3+6+6); a
        # Driving+Perception swap reads 13, Shooting+Stealth 14.
        grp(["~ fw_driving = 6"], ["-> fw_skill_test(3, 7) ->"], "P68",
            {"skill_total": 15})
    if 8 in extra_kinds:
        # Field Craft + Perception (Book 1 sects). Perception
        # raised alone to 7: expected 13 (3+3+7); a
        # Field+Stealth swap reads 12, Driving+Perception 14.
        grp(["~ fw_perception = 7"], ["-> fw_skill_test(3, 8) ->"],
            "P69", {"skill_total": 13})
    if 15 in extra_kinds:
        # Shooting + fw_p2_rounds (Books 1/2 sects). Rounds
        # credited 4: expected 12 (3+5+4); dropping the rounds
        # leg reads 8.
        grp(["~ fw_p2_rounds = 4"], ["-> fw_skill_test(3, 15) ->"],
            "P70", {"skill_total": 12})
    if 17 in extra_kinds:
        # Driving + Shooting (Book 2 only, sect307 print total).
        # Both raised (6/7) with a full pack (effective Stealth
        # 3): expected 16 (3+6+7); no other pair reads 16 here.
        grp(["~ fw_driving = 6", "~ fw_shooting = 7", "~ meals = 10"],
            ["-> fw_skill_test(3, 17) ->"], "P71",
            {"skill_total": 16})
    if 18 in extra_kinds:
        # Shooting + fw_p2_weapon_adj (Book 2 only, sect349
        # weapon-kind adjustment). Adjustment 3: expected 11
        # (3+5+3); dropping the adjustment leg reads 8.
        grp(["~ fw_p2_weapon_adj = 3"],
            ["-> fw_skill_test(3, 18) ->"], "P72",
            {"skill_total": 11})
        # The adjustment VAR is Book-2-only, so the shared
        # _RESET cannot clear it: reset it here so the probe
        # value cannot leak into the story playthrough that
        # follows the probe block (ledger WA range check).
        grp(["~ fw_p2_weapon_adj = 0"], [], "P75",
            {"weapon_adj": 0})
    # knife mirror pair shares state (no reset between give and take)
    groups.append((list(_RESET) + ["-> fw_give_close(1) ->",
                                   _probe_line("P26"),
                                   "-> fw_take_close(1) ->",
                                   _probe_line("P27")],
                   {"P26": {"knife": 1, "has_knife": 1, "close_n": 1},
                    "P27": {"knife": 0, "has_knife": 0, "close_n": 0}}))
    grp(["~ missile_weapons = (Pistol, MachinePistol, Shotgun)"],
        ["-> fw_give_missile(4) ->"], "P28", {"missile_n": 3})
    grp(["~ close_weapons = (HuntingKnife, Machete)",
         "~ fw_has_knife = 1", "~ fw_has_machete = 1",
         "~ missile_weapons = (Rifle)"],
        ["-> fw_take_all_weapons ->"], "P29",
        {"close_n": 0, "missile_n": 0, "knife": 0, "has_knife": 0,
         "has_machete": 0})
    grp([], ["-> fw_give_pack(9) ->"], "P30",
        {"pack_n": 1, "pack_used": 1})
    grp([], ["-> fw_give_missile(4) ->"], "P57", {"missile_n": 1})
    grp(["~ missile_weapons = (Pistol, Shotgun)"],
        ["-> fw_take_missile(3) ->"], "P58", {"missile_n": 1})
    grp(["~ backpack_items = (Rope, Binoculars)"],
        ["-> fw_take_all_pack ->"], "P59",
        {"pack_n": 0, "pack_used": 0})
    grp(["~ meals = 2"], ["-> fw_take_all_meals ->"], "P60",
        {"meals": 0})
    # Book-gated extra probe families (qa_config harness_probe_extras;
    # each token names tunnels the book's rules.ink actually carries).
    # Review round (j): executed coverage for tunnels the chunks call.
    extras = set(extras or ())
    if "restore_end" in extras:
        grp(["~ fw_end = 18"], ["-> fw_restore_end(4) ->"], "P34",
            {"end": 20, "end_max": 20})
        grp(["~ fw_end = 10"], ["-> fw_restore_end(4) ->"], "P35",
            {"end": 14})
    if "spend_medikit" in extras:
        grp(["~ medikit_units = 2"], ["-> fw_spend_medikit ->"], "P36",
            {"medikits": 1, "end": 20})
        grp(["~ medikit_units = 0"], ["-> fw_spend_medikit ->"], "P37",
            {"medikits": 0, "end": 20})
    if "take_pack" in extras:
        grp(["~ backpack_items = (Rope)"], ["-> fw_take_pack(9) ->"], "P38",
            {"pack_n": 0, "pack_used": 0})
        grp([], ["-> fw_take_pack(9) ->"], "P39",
            {"pack_n": 0, "pack_used": 0})
    if "give_medikit" in extras:
        grp(["~ medikit_units = 10"], ["-> fw_give_medikit(4) ->"], "P40",
            {"medikits": 10})
        grp(["~ medikit_units = 5"], ["-> fw_give_medikit(4) ->"], "P41",
            {"medikits": 9})
    if "refill_water" in extras:
        grp(["~ water_drinks = 0"], ["-> fw_refill_water ->"], "P42",
            {"drinks": 4})
        grp(["~ water_drinks = 4", "~ medikit_units = 2"],
            ["-> fw_refill_water_cost1 ->"], "P43",
            {"drinks": 4, "medikits": 2})
    if "shoot_n_kinds" in extras:
        grp(["~ missile_weapons = (MachinePistol)", "~ ammo_9mm = 12"],
            ["-> fw_shoot_n(2, 2) ->"], "P44", {"ammo9": 0})
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 1"],
            ["-> fw_shoot_n(3, 2) ->"], "P45", {"ammo12g": 1})
        grp(["~ missile_weapons = (Rifle)", "~ ammo_762 = 2"],
            ["-> fw_shoot_n(4, 2) ->"], "P54", {"ammo762": 0})
    if "shoot_n_rounds" in extras:
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 1",
             "~ fw_p2_rounds = 5"],
            ["-> fw_shoot_n(3, 2) ->"], "P46",
            {"ammo12g": 1, "p2_rounds": 0})
    if "skill_kinds" in extras:
        # RESET: pick 3, Driving 4, Shooting 5, Field 3, Stealth 6
        # (effective 6 with an empty pack), Perception 4, END 20.
        for _tag, _kind, _total in (
                ("P47", 2, 7), ("P48", 4, 7), ("P49", 5, 6),
                ("P50", 6, 14), ("P51", 9, 11), ("P52", 10, 13)):
            grp([], ["-> fw_skill_test(3, %d) ->" % _kind], _tag,
                {"skill_total": _total})
    if "last_fired_kind" in extras:
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 2",
             "~ fw_last_fired_kind = 3"],
            ["-> fw_shoot(fw_last_fired_kind) ->"], "P53",
            {"ammo12g": 1, "last_kind": 3})
    if "shoot_n_max" in extras:
        # Book 3 only: fw_shoot_n fires through eight sequential
        # fire_weapon blocks; n=8 charges fully, n=9 refuses loud
        # with rounds credited 0 (review round (k) guard).
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 8",
             "~ fw_p2_rounds = 8"],
            ["-> fw_shoot_n(3, 8) ->"], "P55",
            {"ammo12g": 0, "p2_rounds": 8})
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 9",
             "~ fw_p2_rounds = 9"],
            ["-> fw_shoot_n(3, 9) ->"], "P56",
            {"ammo12g": 9, "p2_rounds": 0})
    if "combat_flags" in extras:
        # Book 3 only (ledger extra fields carry the flag values):
        # clear_combat_flags() zeroes every caller-set combat flag.
        grp(["~ temp_cs_mod = -2", "~ combat_ignore_first = 1",
             "~ fw_combat_ignore_rounds = 2",
             "~ fw_combat_evasion_last_round = 1",
             "~ fw_weapon_delay_rounds = 2",
             "~ combat_round_limit = 3", "~ combat_win_at_limit = 1"],
            ["~ clear_combat_flags()"], "P61",
            {"temp_cs_mod": 0, "combat_ignore_first": 0,
             "combat_ignore_rounds": 0, "evasion_last": 0,
             "weapon_delay": 0, "round_limit": 0, "win_at_limit": 0})
    if "shoot_n_max6" in extras:
        # Books 1/2 only: fw_shoot_n fires through six sequential
        # fire_weapon blocks; n=6 charges fully, n=7 refuses loud
        # with rounds credited 0 (the n<=6 guard twin of P55/P56).
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 6",
             "~ fw_p2_rounds = 6"],
            ["-> fw_shoot_n(3, 6) ->"], "P73",
            {"ammo12g": 0, "p2_rounds": 6})
        grp(["~ missile_weapons = (Shotgun)", "~ ammo_12g = 7",
             "~ fw_p2_rounds = 7"],
            ["-> fw_shoot_n(3, 7) ->"], "P74",
            {"ammo12g": 7, "p2_rounds": 0})
    # restore a sane loadout so the story play after the probes runs
    # armed (the probe block must not cripple the ledger playthrough)
    grp(["~ close_weapons = (HuntingKnife)", "~ fw_has_knife = 1",
         "~ missile_weapons = (Pistol)", "~ ammo_9mm = 8",
         "~ water_drinks = 4", "~ fw_end = 20"],
        [], "P31",
        {"close_n": 1, "knife": 1, "has_knife": 1, "missile_n": 1,
         "ammo9": 8, "drinks": 4, "end": 20})
    return groups


def _build_probe_lines(extra_kinds=(), extras=()):
    """Deterministic probe block: reset, calls, snapshot per tag."""
    out = []
    expected = {}
    for glines, gexp in _scenarios(extra_kinds, extras):
        tags = list(gexp.keys())
        if tags in (["P26", "P27"],) or set(tags) == {"P26", "P27"}:
            out.extend(glines)  # snapshots embedded for the knife pair
            expected.update(gexp)
            continue
        if len(tags) == 1:
            out.extend(glines)
            out.append(_probe_line(tags[0]))
            expected.update(gexp)
        elif len(tags) == 2:
            # mid scenario: lines = RESET + setup + mid_calls + calls;
            # mid snapshot after the mid tunnel calls (all tunnel
            # lines before the final tunnel block's first line).
            tunnel_idx = [i for i, l in enumerate(glines)
                          if l.startswith("-> fw_")]
            split = tunnel_idx[1] if len(tunnel_idx) > 1 else len(glines)
            out.extend(glines[:split])
            out.append(_probe_line(tags[0]))
            out.extend(glines[split:])
            out.append(_probe_line(tags[1]))
            expected.update(gexp)
    return out, expected


# ---------------- variant build / play ----------------

def resolve_tool(env_name, path_names):
    env = os.environ.get(env_name)
    if env and (pathlib.Path(env).exists() or shutil.which(env)):
        return env
    for name in path_names:
        hit = shutil.which(name)
        if hit:
            return hit
    return None


def resolve_inkcpp():
    return resolve_tool("INKCPP_CL", ("inkcpp_cl", "inkcpp_cl.exe"))


def resolve_inklecate():
    return resolve_tool("INKLECATE",
                        ("inklecate", "inklecate_win", "inklecate2"))


def trailing_choice_count(segment_text):
    nums = []
    for line in reversed(segment_text.splitlines()):
        if not line.strip():
            if nums:
                break
            continue
        m = CHOICE_LINE_RE.match(line)
        if not m:
            break
        nums.append(int(m.group(1)))
    nums.reverse()
    if nums and nums == list(range(1, len(nums) + 1)):
        return len(nums), True
    return 1, False


def trailing_choice_labels(segment_text):
    found = {}
    for line in reversed(segment_text.splitlines()):
        if not line.strip():
            if found:
                break
            continue
        m = CHOICE_LINE_RE.match(line)
        if not m:
            break
        found[int(m.group(1))] = line[m.end():].strip()
    if found and sorted(found) == list(range(1, len(found) + 1)):
        return [found[i] for i in range(1, len(found) + 1)]
    return []


def _advance_pick(labels, count, hist=None):
    if len(labels) != count:
        return 1
    hist = hist or {}
    best_i, best_s = 1, None
    for i, lab in enumerate(labels, 1):
        low = lab.lower()
        if "back" in low or "undo" in low or "cancel" in low:
            score = -100
        else:
            score = -hist.get(lab, 0)
        if best_s is None or score > best_s:
            best_i, best_s = i, score
    return best_i


class PlayResult:
    def __init__(self):
        self.prompts = 0
        self.choice_hist = collections.Counter()
        self.parse_fallbacks = 0
        self.stdout = bytearray()
        self.rc = None
        self.timed_out = False
        self.ended_early = False
        self.snapshot_taken = False


def play_interactive(cpp, json_path, err_path, policy, rng, steps,
                     snapshot_at=None, timeout_s=120):
    res = PlayResult()
    err_fh = open(err_path, "wb")
    proc = subprocess.Popen([cpp, "-p", str(json_path)],
                            stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=err_fh)
    queue_chunks = []

    def pump():
        try:
            while True:
                chunk = proc.stdout.read1(4096)
                if not chunk:
                    break
                queue_chunks.append(chunk)
        except Exception:
            pass

    thread = threading.Thread(target=pump, daemon=True)
    thread.start()
    deadline = time.monotonic() + timeout_s
    seen_chunks = 0
    pending = bytearray()
    pick_hist = {}
    pick_step = [0]
    while True:
        while seen_chunks < len(queue_chunks):
            pending.extend(queue_chunks[seen_chunks])
            seen_chunks += 1
        idx = pending.find(PROMPT)
        if idx >= 0:
            segment = bytes(pending[:idx])
            del pending[:idx + len(PROMPT)]
            res.stdout.extend(segment + PROMPT)
            res.prompts += 1
            count, ok = trailing_choice_count(
                segment.decode("utf-8", "replace"))
            if not ok:
                res.parse_fallbacks += 1
            res.choice_hist[count] += 1
            if snapshot_at is not None and res.prompts == snapshot_at:
                try:
                    proc.stdin.write(b"-1\n")
                    proc.stdin.flush()
                except (BrokenPipeError, ValueError):
                    pass
                res.snapshot_taken = True
                break
            if res.prompts >= steps:
                break
            if policy == "first":
                choice = 1
            elif policy == "last":
                choice = count
            elif policy in ("advance", "veteran"):
                labs = trailing_choice_labels(
                    segment.decode("utf-8", "replace"))
                choice = None
                if policy == "veteran":
                    for _i, _lab in enumerate(labs, 1):
                        if "eteran" in _lab.lower():
                            choice = _i
                            break
                    if choice is None:
                        for _i, _lab in enumerate(labs, 1):
                            if _lab.strip().lower().startswith("done"):
                                choice = _i
                                break
                if choice is None:
                    choice = _advance_pick(labs, count, pick_hist)
                if labs and len(labs) == count:
                    pick_step[0] += 1
                    pick_hist[labs[choice - 1]] = pick_step[0]
            else:
                choice = rng.randint(1, count)
            try:
                proc.stdin.write(("%d\n" % choice).encode())
                proc.stdin.flush()
            except (BrokenPipeError, ValueError):
                break
            continue
        if proc.poll() is not None and seen_chunks >= len(queue_chunks):
            res.ended_early = res.prompts < steps
            break
        if time.monotonic() > deadline:
            res.timed_out = True
            proc.kill()
            break
        time.sleep(0.02)
    try:
        proc.stdin.close()
    except Exception:
        pass
    try:
        res.rc = proc.wait(timeout=15)
    except subprocess.TimeoutExpired:
        proc.kill()
        res.rc = proc.wait()
        res.timed_out = True
    err_fh.close()
    thread.join(timeout=5)
    while seen_chunks < len(queue_chunks):
        res.stdout.extend(queue_chunks[seen_chunks])
        seen_chunks += 1
    return res


def play_fixed(cpp, json_path, snap_path, n_choices, timeout_s=120):
    inputs = ("1\n" * n_choices).encode()
    p = subprocess.run([cpp, "-p", str(snap_path), str(json_path)],
                       input=inputs, capture_output=True,
                       timeout=timeout_s)
    return p.returncode, p.stdout, p.stderr


def build_variant(book, inklecate, td, rnt_digit=None, ledger=False,
                  probes=False, extra_probe_kinds=(), extra_probes=()):
    root = pathlib.Path(td) / "fw"
    engine_dst = root / "engine"
    engine_dst.mkdir(parents=True)
    for ink in (FW_ROOT / "engine").glob("*.ink"):
        shutil.copyfile(ink, engine_dst / ink.name)
    book_dst = root / ("book" + book)
    book_dst.mkdir(parents=True)
    shutil.copyfile(FW_ROOT / ("book" + book) / "rules.ink",
                    book_dst / "rules.ink")
    full_dst = book_dst / "build" / "full"
    full_dst.mkdir(parents=True)
    probe_lines, _exp = (_build_probe_lines(extra_probe_kinds, extra_probes) if probes else ([], {}))
    n_injected = 0
    for ink in (FW_ROOT / ("book" + book) / "build" / "full").glob("*.ink"):
        if ledger and ink.name.startswith("sections_"):
            lines = ink.read_text(encoding="utf-8").splitlines()
            out_lines = []
            for ln in lines:
                out_lines.append(ln)
                m = SECT_HEADER_RE.match(ln.strip())
                if m:
                    if probes and m.group(1) == "1":
                        out_lines.extend(probe_lines)
                    out_lines.append(_tracker_line())
                    n_injected += 1
            if n_injected == 0:
                raise RuntimeError("ledger injection: no sect headers")
            (full_dst / ink.name).write_text(
                "\n".join(out_lines) + "\n", encoding="utf-8")
        elif probes and ink.name.startswith("sections_"):
            lines = ink.read_text(encoding="utf-8").splitlines()
            out_lines = []
            done = False
            for ln in lines:
                out_lines.append(ln)
                m = SECT_HEADER_RE.match(ln.strip())
                if m and m.group(1) == "1" and not done:
                    out_lines.extend(probe_lines)
                    done = True
            (full_dst / ink.name).write_text(
                "\n".join(out_lines) + "\n", encoding="utf-8")
        else:
            shutil.copyfile(ink, full_dst / ink.name)
    if rnt_digit is not None:
        toolkit = engine_dst / "toolkit.ink"
        text = toolkit.read_text(encoding="utf-8")
        if text.count(RNT_LINE) != 1:
            raise RuntimeError("toolkit roll_rnt line count != 1")
        toolkit.write_text(text.replace(RNT_LINE,
                                        "~ return %d" % rnt_digit),
                           encoding="utf-8")
    main_ink = full_dst / ("book" + book + "_full.ink")
    out_json = full_dst / ("book" + book + "_full.json")
    p = subprocess.run([inklecate, "-o", str(out_json), str(main_ink)],
                       cwd=str(full_dst), capture_output=True, timeout=300)
    if p.returncode != 0 or not out_json.exists():
        raise RuntimeError("variant compile failed rc=%s stderr_bytes=%d "
                           "stdout_bytes=%d"
                           % (p.returncode, len(p.stderr), len(p.stdout)))
    return out_json


def _load_cfg(book):
    qa_path = FW_ROOT / ("book" + book) / "qa_config.py"
    cfg = {}
    if qa_path.exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location("qa_config_fw",
                                                      str(qa_path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cfg = dict(mod.QA)
    return cfg


def sha256_hex(data):
    return hashlib.sha256(bytes(data)).hexdigest()


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="qa_ink_harness (executable Ink pilot)")
    ap.add_argument("--book", required=True, help="book number 01..04")
    ap.add_argument("--steps", type=int, default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--policy",
                    choices=("first", "last", "advance", "random"),
                    default=None)
    ap.add_argument("--rnt", type=int, default=None,
                    help="0..9 forces every roll_rnt() to this digit")
    ap.add_argument("--ledger", action="store_true",
                    help="inject FWLEDGER tracker at every sect head")
    ap.add_argument("--probes", action="store_true",
                    help="inject tunnel probe scenarios at sect1 head")
    ap.add_argument("--snapshot-at", type=int, default=None,
                    help="prompt # to snapshot with -1 (0 disables)")
    ap.add_argument("--restore-steps", type=int, default=5)
    args = ap.parse_args(argv)
    if args.book not in ("{:02d}".format(i) for i in range(1, 5)):
        print("ERROR: --book wants 01..04", file=sys.stderr)
        return 2
    if args.rnt is not None and not (0 <= args.rnt <= 9):
        print("ERROR: --rnt wants 0..9", file=sys.stderr)
        return 2
    cfg = _load_cfg(args.book)
    global _FIELDS, _SNAP_RE
    for _short, _expr, _name in cfg.get("harness_ledger_extra_fields", []):
        if _short not in _INK_VARS:
            _FIELDS = _FIELDS + (_short,)
            _INK_VARS[_short] = _expr
            _FIELD_NAMES[_short] = _name
    _SNAP_RE = _make_snap_re()
    if args.seed is None:
        args.seed = int(cfg.get("harness_seed", 1))
    wired = not any([args.ledger, args.probes, args.rnt is not None,
                     args.policy is not None, args.steps is not None,
                     args.snapshot_at is not None])
    if wired:
        args.ledger = True
        args.probes = True
        if args.rnt is None:
            args.rnt = int(cfg.get("harness_rnt", 5))
        if args.policy is None:
            args.policy = "advance"
        if args.steps is None:
            args.steps = int(cfg.get("harness_steps", 300))
        if args.snapshot_at is None:
            args.snapshot_at = 25
    policy = args.policy or "first"
    steps = args.steps if args.steps is not None else 300
    snap_at = args.snapshot_at if args.snapshot_at else None
    cpp = resolve_inkcpp()
    if not cpp:
        print("ERROR: inkcpp_cl not found (set $INKCPP_CL; see "
              "TOOLCHAIN.md)", file=sys.stderr)
        return 2
    book_dir = FW_ROOT / ("book" + args.book)
    src_json = book_dir / "build" / "full" / \
        ("book" + args.book + "_full.json")
    if not src_json.exists():
        print("ERROR: compiled JSON missing: %s (run tools/build.py "
              "--book %s first)" % (src_json, args.book),
              file=sys.stderr)
        return 2

    fails = []
    with tempfile.TemporaryDirectory() as td:
        play_json = src_json
        if args.rnt is not None or args.ledger or args.probes:
            inklecate = resolve_inklecate()
            if not inklecate:
                print("ERROR: inklecate not found (set $INKLECATE)",
                      file=sys.stderr)
                return 2
            try:
                play_json = build_variant(args.book, inklecate, td,
                                          rnt_digit=args.rnt,
                                          ledger=args.ledger,
                                          probes=args.probes,
                                          extra_probe_kinds=[int(k) for k in cfg.get("harness_skill_probe_kinds", [])],
                                          extra_probes=[str(x) for x in cfg.get("harness_probe_extras", [])])
            except Exception as exc:
                print("ERROR: variant build failed: %s" % exc,
                      file=sys.stderr)
                return 2
            print("VARIANT compile_rc=0 rnt=%s ledger=%s probes=%s"
                  % (args.rnt if args.rnt is not None else "off",
                     1 if args.ledger else 0,
                     1 if args.probes else 0))
        scratch = pathlib.Path(td) / "play"
        scratch.mkdir(exist_ok=True)
        json_copy = scratch / play_json.name
        shutil.copyfile(play_json, json_copy)
        rng = random.Random(args.seed)
        res = play_interactive(cpp, json_copy, scratch / "play.err",
                               policy, rng, steps, snapshot_at=None)
        err_bytes = (scratch / "play.err").stat().st_size
        hist = dict(sorted(res.choice_hist.items()))
        print("PLAY prompts=%d choices_hist=%s parse_fallbacks=%d "
              "stdout_bytes=%d stdout_sha256=%s stderr_bytes=%d rc=%s "
              "ended_early=%s timed_out=%s"
              % (res.prompts, hist, res.parse_fallbacks, len(res.stdout),
                 sha256_hex(res.stdout), err_bytes, res.rc,
                 res.ended_early, res.timed_out))
        if res.timed_out:
            fails.append("play_timeout")
        if res.rc != 0:
            fails.append("play_rc=%s" % res.rc)
        if err_bytes:
            fails.append("play_stderr_bytes=%d" % err_bytes)
        if res.prompts == 0:
            fails.append("play_no_prompts")
        over8 = sum(n for size, n in res.choice_hist.items() if size > 8)
        if over8:
            fails.append("choices_over8=%d" % over8)
        obs, probes_seen = _parse_snaps(res.stdout)
        if args.probes:
            _lines, expected = _build_probe_lines(
                [int(k) for k in cfg.get("harness_skill_probe_kinds", [])],
                [str(x) for x in cfg.get("harness_probe_extras", [])])
            bad_tags = []
            for tag in sorted(expected):
                got = probes_seen.get(tag)
                if got is None:
                    bad_tags.append(tag + ":missing")
                    continue
                for field, want in expected[tag].items():
                    if got.get(field) != want:
                        bad_tags.append("%s:%s=%s!=%s"
                                        % (tag, field, got.get(field),
                                           want))
            print("PROBE tags_seen=%d expected=%d mismatches=%s"
                  % (len(probes_seen), len(expected),
                     bad_tags if bad_tags else 0))
            if bad_tags:
                fails.append("probe_mismatch=%d" % len(bad_tags))
            _exp_tags = cfg.get("harness_expected_tags")
            if _exp_tags is not None and len(expected) != int(_exp_tags):
                fails.append("probe_tags_expected=%d!=%d"
                             % (len(expected), int(_exp_tags)))
        if args.ledger:
            viol, summ = check_ledger(obs)
            vtxt = dict(sorted(viol.items())) if viol else 0
            if summ:
                print("LEDGER obs=%d end_first=%d end_last=%d end_min=%d "
                      "end_max_seen=%d pack_used_max=%d pouch_max=%d "
                      "dead_obs=%d temp_max_abs=%d sha256=%s violations=%s"
                      % (summ["obs"], summ["end_first"], summ["end_last"],
                         summ["end_min"], summ["end_max_seen"],
                         summ["pack_used_max"], summ["pouch_max"],
                         summ["dead_obs"], summ["temp_max_abs"],
                         summ["sha256"], vtxt))
            else:
                print("LEDGER obs=0 violations=%s" % (vtxt,))
            for kname in sorted(viol):
                fails.append("ledger_%s=%d" % (kname, viol[kname]))
            _min_obs = int(cfg.get("harness_min_obs", 0) or 0)
            if _min_obs and len(obs) < _min_obs:
                fails.append("obs_below_min=%d<%d" % (len(obs), _min_obs))
        if cfg.get("harness_veteran_play"):
            vet_dir = scratch / "veteran"
            vet_dir.mkdir(exist_ok=True)
            vet_json = vet_dir / json_copy.name
            shutil.copyfile(json_copy, vet_json)
            res_v = play_interactive(
                cpp, vet_json, vet_dir / "vet.err", "veteran",
                random.Random(args.seed), steps, snapshot_at=None)
            err_v = (vet_dir / "vet.err").stat().st_size
            vobs, vprobes = _parse_snaps(res_v.stdout)
            v_mism = 0
            if args.probes:
                _vl, _vexp = _build_probe_lines(
                    [int(k) for k in cfg.get("harness_skill_probe_kinds", [])],
                    [str(x) for x in cfg.get("harness_probe_extras", [])])
                for _tag, _want in _vexp.items():
                    _got = vprobes.get(_tag) or {}
                    v_mism += sum(1 for _f, _w in _want.items()
                                  if _got.get(_f) != _w)
            v_viol = {}
            if args.ledger:
                v_viol, _vsumm = check_ledger(vobs)
            over8_v = sum(n for size, n in res_v.choice_hist.items()
                          if size > 8)
            print("VETERAN prompts=%d obs=%d rc=%s stderr=%d probe_mismatches=%d "
                  "ledger_violations=%s over8=%d ended_early=%s"
                  % (res_v.prompts, len(vobs), res_v.rc, err_v, v_mism,
                     dict(sorted(v_viol.items())) if v_viol else 0,
                     over8_v, res_v.ended_early))
            _min_vobs = int(cfg.get("harness_veteran_min_obs", 0) or 0)
            if _min_vobs and len(vobs) < _min_vobs:
                fails.append("veteran_obs_below_min")
            if (res_v.timed_out or res_v.rc != 0 or err_v
                    or res_v.prompts == 0 or over8_v or v_mism or v_viol):
                fails.append("veteran_play")
        snap_json = scratch / "snap.json"
        shutil.copyfile(json_copy, snap_json)
        snap_path = snap_json.with_suffix(".snap")
        res_snap = None
        if snap_at is not None:
            res_snap = play_interactive(
                cpp, snap_json, scratch / "snap.err", policy,
                random.Random(args.seed), steps, snapshot_at=snap_at)
            res.snapshot_taken = res_snap.snapshot_taken
            res.ended_early = res_snap.ended_early and res.ended_early
        if snap_at is not None:
            snap_bytes = snap_path.stat().st_size \
                if snap_path.exists() else 0
            print("SNAPSHOT at_prompt=%s taken=%s snap_bytes=%d"
                  % (snap_at, res.snapshot_taken, snap_bytes))
            if (not res.snapshot_taken and res.ended_early
                    and res.rc == 0 and not res.timed_out):
                print("SNAPSHOT skipped=(story ended at prompt %d)"
                      % res.prompts)
            elif not res.snapshot_taken or snap_bytes == 0:
                fails.append("snapshot_missing")
            else:
                try:
                    rc_a, out_a, err_a = play_fixed(
                        cpp, snap_json, snap_path, args.restore_steps)
                    rc_b, out_b, err_b = play_fixed(
                        cpp, snap_json, snap_path, args.restore_steps)
                except subprocess.TimeoutExpired:
                    fails.append("restore_timeout")
                    rc_a = rc_b = None
                    out_a = out_b = b""
                    err_a = err_b = b"x"
                print("RESTORE A rc=%s bytes=%d sha256=%s B rc=%s "
                      "bytes=%d sha256=%s equivalent=%s"
                      % (rc_a, len(out_a), sha256_hex(out_a), rc_b,
                         len(out_b), sha256_hex(out_b), out_a == out_b))
                if rc_a != 0 or rc_b != 0:
                    fails.append("restore_rc")
                if err_a or err_b:
                    fails.append("restore_stderr")
                if out_a != out_b:
                    fails.append("restore_diverged")
                if not out_a:
                    fails.append("restore_empty_output")
    status = "PASS" if not fails else "FAIL (%s)" % ",".join(fails)
    print("QA_INK_HARNESS book=%s %s" % (args.book, status))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
