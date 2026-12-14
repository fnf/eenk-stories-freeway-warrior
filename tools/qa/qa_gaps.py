#!/usr/bin/env python3
"""Freeway Warrior diagnostic gate: live signal-vs-code gap census. No prose.

- ammo/meal/water/medikit/rnt signal sects must carry a matching code token
  (cfg signal_nocode_allow excuses measured flavour mentions);
- true combat knots must all carry the combat signal;
- any TODO(...) left in generated ink fails (census);
- skill/endurance signal sects without a code token are INFO
  only (threshold/flavour mentions).

Exit 0 pass, 1 fail, 2 usage/env error. Sect numbers/counts only.
"""
import argparse
import collections
import csv
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common

ap = argparse.ArgumentParser(description="Freeway Warrior diagnostic qa_gaps")
_common.add_book_args(ap)
args = ap.parse_args()
BOOK_DIR = _common.resolve_book_dir(args, __file__)
cfg = _common.load_qa_config(BOOK_DIR)
BOOK = str(cfg.get("book") or BOOK_DIR.name[4:])
print(f"BOOK {BOOK} dir={BOOK_DIR.name} (diagnostic gate)")

knots, _ = _common.load_knots(BOOK_DIR)
txts = {sid: chr(10).join(lines) for sid, lines in knots.items()}
txts_code = {sid: chr(10).join(_common.strip_ink_comment(_ln) for _ln in lines)
             for sid, lines in knots.items()}

sig_path = BOOK_DIR / "ingest_output" / "signals.tsv"
sig = collections.defaultdict(list)
try:
    with open(sig_path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            first = list(row.values())[0]
            try:
                sid = int(first)
            except Exception:
                continue
            for k, v in row.items():
                if k.lower() in ("id", "sid", "section", "num", "from"):
                    continue
                if v and v.strip() not in ("", "0", "False", "false"):
                    sig[k].append(sid)
except Exception as exc:
    print(f"ERROR signals.tsv unreadable: {type(exc).__name__}", file=sys.stderr)
    sys.exit(2)

CODE_RE = {
    "ammo": re.compile(r"add_9mm\(|add_762\(|add_12g\(|fire_weapon\(|can_fire\(|ammo_9mm\s*=|ammo_762\s*=|ammo_12g\s*=|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\("),
    "meal": re.compile(r"require_meal\(|\bmeals\s*=\s*meals\s*[+-]|\bmeals\s*(>=|<=|>|<|==)|fw_offer_meal|fw_give_meals\("),
    "water": re.compile(r"require_drink\(|water_drinks\s*=\s*water_drinks\s*[+-]|fw_offer_drink|fw_refill_water|fw_empty_canteen|fw_give_drinks\("),
    "medikit": re.compile(r"use_medikit\(|\bmedikit_units\b|fw_offer_medikit|fw_spend_medikit|fw_give_medikit\(|fw_refill_water_cost1"),
    "rnt": re.compile(r"roll_rnt\(\)"),
}
allow = cfg.get("signal_nocode_allow", {}) or {}
fails = []

for cat in ("ammo", "meal", "water", "medikit", "rnt"):
    sects = sorted(set(sig.get(cat, [])))
    uncovered = [s for s in sects if not CODE_RE[cat].search(txts_code.get(s, ""))]
    excused = [s for s in uncovered if s in allow.get(cat, [])]
    bad = [s for s in uncovered if s not in allow.get(cat, [])]
    allowed = sorted(set(allow.get(cat, [])))
    print(f"{cat}: signal={len(sects)} uncovered={bad} excused={excused} allow={allowed}")
    if cat in allow:
        # Exact-match stale-allow gate (qa_unvisited style): the
        # allow set must equal the uncovered set, so a stale entry
        # (a sect that became covered) fails like a missing entry.
        stale = [s for s in allowed if s not in uncovered]
        symdiff = sorted(set(uncovered) ^ set(allowed))
        print(f"INFO {cat} allow_exact stale={stale} symdiff={symdiff}")
        if symdiff:
            fails.append(f"{cat}_allow_symdiff={symdiff}")
    elif bad:
        fails.append(f"{cat}_uncovered={bad}")

combat_true = sorted(s for s in knots if re.search(r"->\s*combat\w*\(", txts_code[s]))
combat_sig = sorted(set(sig.get("combat", [])))
missing_sig = [s for s in combat_true if s not in combat_sig]
print(f"combat: true={len(combat_true)} signal={len(combat_sig)} "
      f"signal_only={sorted(set(combat_sig) - set(combat_true))} true_no_signal={missing_sig}")
if missing_sig:
    fails.append(f"combat_no_signal={missing_sig}")

def _nocode(cat, code_re):
    sects = sorted(set(sig.get(cat, [])))
    return [s for s in sects if not code_re.search(txts_code.get(s, ""))]

skill_nocode = _nocode("skill", re.compile(
    r"fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception"))
print(f"INFO skill signal_no_code count={len(skill_nocode)} sects={skill_nocode}")
end_nocode = _nocode("endurance", re.compile(
    r"fw_end\s*=\s*fw_end\s*[+-]|fw_end_max|->\s*combat\w*\(|require_meal\(|require_drink\(|use_medikit\(|fw_end\s*(>=|<=|>|<)"))
print(f"INFO endurance signal_no_code count={len(end_nocode)} sects={end_nocode}")

todo_total = sum(len(_common.TODO_RE.findall(t)) for t in txts.values())
print(f"TODO census={todo_total}")
if todo_total:
    fails.append(f"todo={todo_total}")

print(f"QA_GAPS book={BOOK} {'PASS' if not fails else 'FAIL:' + ','.join(fails)}")
sys.exit(1 if fails else 0)
