#!/usr/bin/env python3
"""Freeway Warrior diagnostic: per-knot detail dump. No prose output.

Gate/resource sections print extracted condition numbers/tokens
only. The script fails (exit 1) when any TODO(...) remains in
generated ink; otherwise exit 0."""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common

ap = argparse.ArgumentParser(description="Freeway Warrior diagnostic qa_detail")
_common.add_book_args(ap)
args = ap.parse_args()
BOOK_DIR = _common.resolve_book_dir(args, __file__)
_cfg = _common.load_qa_config(BOOK_DIR)
BOOK = str(_cfg.get("book") or BOOK_DIR.name[4:])
print(f"BOOK {BOOK} dir={BOOK_DIR.name} (diagnostic; exits 1 on any remaining TODO)")

DIVERT_RE = _common.DIVERT_RE
CHOICE_RE = _common.CHOICE_RE
knots, _ = _common.load_knots(BOOK_DIR)

print("CHOICE_LABEL lengths >85 (sid: max_len, n_choices):")
for sid in sorted(knots):
    labs = []
    for ln in knots[sid]:
        m = CHOICE_RE.match(ln)
        if m:
            lab = re.sub(r"^\{[^}]*\}\s*", "", m.group(1).strip()).strip()
            bm = re.match(r"^\[(.*?)\]\s*\*\*(.*?)\*\*(?:<br>)?\s*$", lab)
            if bm:
                lab = bm.group(1).strip()
            labs.append(len(lab))
    if labs and max(labs) > 85:
        print(f"  sect{sid}: max={max(labs)} lens={labs} n={len(labs)}")

print("\nORPHAN_ALLOW sects outgoing (sect numbers only):")
for _sid in _cfg.get("orphan_allow", []):
    if _sid in knots:
        print(f"  sect{_sid}: targets={[int(m.group(1)) for ln in knots[_sid] for m in DIVERT_RE.finditer(_common.strip_ink_comment(ln))]}")
print("\nDUP divert knots (total>distinct):")
for sid in sorted(knots):
    t = [int(m.group(1)) for ln in knots[sid] for m in DIVERT_RE.finditer(ln)]
    if len(t) != len(set(t)):
        print(f"  sect{sid}: total={len(t)} distinct={len(set(t))} targets={t}")

HASDISC_RE = _common.HASDISC_RE
print("\nGATED skills/resources per knot (condition tokens only):")
for sid in sorted(knots):
    conds = []
    for ln in knots[sid]:
        if ln.strip().startswith("+"):
            conds.extend(re.findall(r"\b(?:fw_driving|fw_shooting|fw_fieldcraft|fw_stealth_eff\(\)|fw_perception|fw_end|fw_cs|meals|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g)\s*(?:>=|<=|>|<|==)\s*-?\d+", ln))
    if conds:
        print(f"  sect{sid}: {sorted(set(conds))}")

print("\nRNT structure per knot (thresholds + targets, numbers only):")
for sid in sorted(knots):
    txt = "\n".join(knots[sid])
    if "roll_rnt()" in txt:
        targets = [int(m.group(1)) for ln in knots[sid] for m in DIVERT_RE.finditer(ln)]
        conds = re.findall(r"roll\d*\s*(<=|>=|>|<|==)\s*(\d+)", txt)
        print(f"  sect{sid}: targets={targets} conds={conds} n_roll_calls={txt.count('roll_rnt()')}")

COMBAT_RE = re.compile(r'->\s*combat\s*\(".*?",\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(-?\d+),\s*(-?\d+)')
print("\nCOMBAT stats (CS/END/allow/after/bonus, numbers only):")
for sid in sorted(knots):
    for ln in knots[sid]:
        m = COMBAT_RE.search(ln)
        if m:
            print(f"  sect{sid}: CS={m.group(1)} END={m.group(2)} allow={m.group(3)} after={m.group(4)} bonus={m.group(5)}")

print("\nRESOURCE gates (thresholds, numbers only):")
for sid in sorted(knots):
    txt = "\n".join(knots[sid])
    vals = sorted(set(re.findall(r"\b(?:meals|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g)\s*(?:>=|<=|>|<)\s*\d+", txt)))
    if vals:
        print(f"  sect{sid}: {vals}")

print("\nSTAT gates (fw_* condition tokens + numbers only):")
for sid in sorted(knots):
    txt = "\n".join(knots[sid])
    conds = re.findall(r"fw_(?:end|cs|driving|shooting|fieldcraft|stealth|perception)\s*(?:>=|<=|>|<|==)\s*-?\d+", txt)
    spends = re.findall(r"(?:require_meal|require_drink|use_medikit|fire_weapon)\s*\([^)]*\)", txt)
    if conds or spends:
        print(f"  sect{sid}: conds={conds} spends={spends}")

print("\nMEDIKIT restore knots (use_medikit call sites):")
sr = [s for s in knots if "use_medikit" in "\n".join(knots[s])]
print(f"  count={len(sr)} sects={sorted(sr)}")

LOSE_RE = re.compile(r"fw_end\s*=\s*fw_end\s*-\s*(\d+)")
print("\nLOSE END code (numbers only):")
for sid in sorted(knots):
    vals = LOSE_RE.findall("\n".join(knots[sid]))
    if vals:
        print(f"  sect{sid}: lose={vals}")

_todo_total = sum(len(_common.TODO_RE.findall("\n".join(knots[s]))) for s in knots)
print(f"\nTODO census={_todo_total}")
print(f"QA_DETAIL book={BOOK} {'PASS' if not _todo_total else 'FAIL:todo=' + str(_todo_total)}")
sys.exit(1 if _todo_total else 0)
