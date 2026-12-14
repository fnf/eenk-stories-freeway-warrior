#!/usr/bin/env python3
"""Freeway Warrior diagnostic gate: signals cross-check vs generated ink. No prose.

Everything is derived live from ingest_output/signals.tsv + the generated chunks + qa_config:
- signal flag counts/sect lists per column (numbers only);
- true combat knots (combat calls) vs the combat signal and vs cfg
  expected_combat_list when present (mismatch fails);
- ammo/meal/water/medikit/rnt signal sects must carry a code token
  (cfg signal_nocode_allow excuses measured flavour mentions);
- allow_evasion combat sects listed from the combat calls;
- terminals (knots with no sect divert) counted vs death signals
  (INFO overlap counts only);
- orphan_allow sects incoming/outgoing (sect numbers only);
- any TODO(...) left in generated ink fails.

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

ap = argparse.ArgumentParser(description="Freeway Warrior diagnostic qa_signals")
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
fails = []

# orphan_allow incoming/outgoing (sect numbers only)
incoming = collections.defaultdict(list)
outgoing = {}
for sid, lines in knots.items():
    tgts = []
    for ln in lines:
        for m in _common.DIVERT_RE.finditer(_common.strip_ink_comment(ln)):
            tgts.append(int(m.group(1)))
            incoming[int(m.group(1))].append(sid)
    outgoing[sid] = tgts
for sid in cfg.get("orphan_allow", []):
    print(f"sect{sid} incoming={sorted(incoming.get(sid, []))} outgoing={outgoing.get(sid, [])}")

sig_path = BOOK_DIR / "ingest_output" / "signals.tsv"
sig = collections.defaultdict(list)
try:
    with open(sig_path, encoding="utf-8") as f:
        hdr = f.readline().rstrip("\n").split("\t")
    with open(sig_path, encoding="utf-8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            try:
                sid = int(list(row.values())[0])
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
print(f"signals cols={hdr}")
for k in sorted(sig):
    sects = sorted(set(sig[k]))
    print(f"  {k}: count={len(sects)} sects={sects}")

COMBAT_RE = re.compile(r'->\s*combat\s*\(".*?",\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+)')
combat_true = sorted(s for s in knots if COMBAT_RE.search(txts_code[s]))
allow_sects = sorted({s for s in knots for m in COMBAT_RE.finditer(txts[s]) if m.group(3) == "1"})
print(f"combat true_knots={combat_true} count={len(combat_true)}")
print(f"combat allow_evasion_sects={allow_sects}")
exp = cfg.get("expected_combat_list")
if exp is not None and sorted(exp) != combat_true:
    fails.append(f"combat_list_mismatch got={combat_true} exp={sorted(exp)}")
combat_sig = sorted(set(sig.get("combat", [])))
print(f"combat signal_only={sorted(set(combat_sig) - set(combat_true))} "
      f"true_no_signal={sorted(set(combat_true) - set(combat_sig))}")
if sorted(set(combat_true) - set(combat_sig)):
    fails.append("combat_true_no_signal")

CODE_RE = {
    "ammo": re.compile(r"add_9mm\(|add_762\(|add_12g\(|fire_weapon\(|can_fire\(|ammo_9mm\s*=|ammo_762\s*=|ammo_12g\s*=|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\("),
    "meal": re.compile(r"require_meal\(|\bmeals\s*=\s*meals\s*[+-]|\bmeals\s*(>=|<=|>|<|==)|fw_offer_meal|fw_give_meals\("),
    "water": re.compile(r"require_drink\(|water_drinks\s*=\s*water_drinks\s*[+-]|fw_offer_drink|fw_refill_water|fw_empty_canteen|fw_give_drinks\("),
    "medikit": re.compile(r"use_medikit\(|\bmedikit_units\b|fw_offer_medikit|fw_spend_medikit|fw_give_medikit\(|fw_refill_water_cost1"),
    "rnt": re.compile(r"roll_rnt\(\)"),
}
allow = cfg.get("signal_nocode_allow", {}) or {}
for cat, code_re in CODE_RE.items():
    sects = sorted(set(sig.get(cat, [])))
    uncovered = [s for s in sects if not code_re.search(txts_code.get(s, ""))]
    allowed = sorted(set(allow.get(cat, [])))
    bad = [s for s in uncovered if s not in allowed]
    print(f"{cat}: signal={len(sects)} uncovered={bad} allow={allowed}")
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

terminals = sorted(s for s in knots if not outgoing[s])
death_sig = sorted(set(sig.get("death", [])))
print(f"terminals count={len(terminals)} sects={terminals}")
print(f"INFO death_signal={len(death_sig)} overlap_terminals={len(set(death_sig) & set(terminals))}")

todo_total = sum(len(_common.TODO_RE.findall(t)) for t in txts.values())
print(f"TODO census={todo_total}")
if todo_total:
    fails.append(f"todo={todo_total}")

print(f"QA_SIGNALS book={BOOK} {'PASS' if not fails else 'FAIL:' + ','.join(fails)}")
sys.exit(1 if fails else 0)
