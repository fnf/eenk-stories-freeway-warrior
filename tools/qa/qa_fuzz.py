#!/usr/bin/env python3
"""Fuzz walk for Freeway Warrior: random-walk divert graph + RNT/combat coverage. No prose.

Reads build/full/sections_*.ink only. Counts/section-numbers only.
Exit 0 pass, 1 fail (softlocks, static RNT_UNIT miss), 2 usage/env error.

MODELING ASSUMPTIONS:
- STATEFUL walk (info-only reporting; gates unchanged): each walk rolls
  creation Close Combat Skill/ENDURANCE from the book rules.ink offsets
  (RNT + 10 / RNT + 20 by default), starts with full Water Canteen
  (4 drinks), Three Meals and a Machine Pistol ammo load (coverage
  approximations below), a Survival Skill preset (all skills at base 3
  plus the +4 allocation: one balanced preset and five single-focus
  presets), then applies per-sect indent-0 literal END losses/gains/
  full-restores, require_meal/require_drink instructed consumption
  (-3 END when the resource is empty), fire_weapon ammunition charges
  (kind 2 charges 6 rounds, others 1), and CRT combat sims
  (engine/crt.ink parsed at runtime) with combat_result routing when
  the outcome target is parseable. END<=0 ends the walk (dead_end).
  The gated-reachability loop below stays stateless (stateful=False).
  Approximations: item LIST state is not modelled (item-gated choices
  are widened traversable when their condition cannot be evaluated
  against the walk state), Stealth load/missile penalties are not
  applied (fw_stealth_eff() reads as base Stealth), variable END
  forms are counted but not applied, and the creation loadout above
  is optimistic by design (coverage, not balance).
- COMBAT model (mirrors engine/toolkit.ink): 6-arg combat(foe, cs, end,
  allow_evasion, after_rounds, weapon_bonus); Combat Ratio = CCS +
  weapon bonus - enemy CCS; both losses unscaled table values;
  weapon bonus is the 6th argument when >= 0, else a literal
  fw_weapon_bonus set before the call, else the carried Hunting
  Knife +2; literal temp_cs_mod (with its rounds window), round
  limits, win-at-limit, ignore-first and ignore-all flags set before
  the call are modelled with toolkit precedence. Evade rounds
  resolve at the effective CS with enemy loss ignored.
Seeds are stable via hashlib: same seed set every run.
"""
import argparse
import collections
import itertools
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common


def main():
    ap = argparse.ArgumentParser(description="unified qa_fuzz")
    _common.add_book_args(ap)
    ap.add_argument("n", nargs="?", default=None, help="N per config (default 200)")
    ap.add_argument("--n", dest="n_flag", type=int, default=None)
    args = ap.parse_args()
    try:
        if args.n_flag is not None:
            n_per = int(args.n_flag)
        elif args.n is not None:
            n_per = int(args.n)
        else:
            n_per = 200
    except ValueError:
        n_per = 200
    book_dir = _common.resolve_book_dir(args, __file__)
    cfg = _common.load_qa_config(book_dir)
    book = cfg.get("book", "?")
    stitch_mode = cfg.get("stitch_mode", "none")
    negation = bool(cfg.get("negation", False))
    extra_divs = bool(cfg.get("extra_divs_reachable", False))
    fw_model = bool(cfg.get("fw_combat_model", False))

    DIVERT_RE = _common.DIVERT_RE
    CHOICE_RE = _common.CHOICE_RE
    _strip = _common.strip_ink_comment
    CHOICE_ANY_RE = _common.CHOICE_ANY_RE
    STITCH_RE = _common.STITCH_RE
    HASDISC_RE = _common.HASDISC_RE
    SKILL_COND_RE = _common.SKILL_COND_RE
    COMBAT_ANY_RE = re.compile(cfg.get("combat_call_re", r"->\s*combat\("))

    knots, order = _common.load_knots(book_dir)
    print(f"BOOK {book} dir={book_dir.name} stitch={stitch_mode} negation={negation} extra_divs={extra_divs}")

    # --- stateful-walk census: creation offsets from rules.ink (modes) ---
    _rules_txt = ""
    _rp = book_dir / "rules.ink"
    if _rp.exists():
        _rules_txt = _rp.read_text(encoding="utf-8", errors="replace")

    def _mode_off(pat, default):
        vals = [int(x) for x in re.findall(pat, _rules_txt)]
        return collections.Counter(vals).most_common(1)[0][0] if vals else default

    def _mode_off_var(var, default):
        v = _mode_off(r"%s\s*=\s*roll_rnt\(\)\s*\+\s*(\d+)" % re.escape(var), None)
        if v is not None:
            return v
        # temp-var form: ~ temp r = roll_rnt() ... ~ fw_x = r + N
        for tv in re.findall(r"(\w+)\s*=\s*roll_rnt\(\)", _rules_txt):
            v = _mode_off(r"%s\s*=\s*%s\s*\+\s*(\d+)" % (re.escape(var), re.escape(tv)), None)
            if v is not None:
                return v
        return default

    cs_off = _mode_off_var("fw_cs", 10)
    def _fixed_val(var):
        # Only unindented assignments count: wizard stepper clamps
        # (indented, guarded by the variable's own lower-bound
        # condition) must not masquerade as a creation-fixed value
        # (review round (k): the fw_end=1 clamps outvoted the
        # rolled creation offset and crippled the walk at END 1).
        vals = []
        _prev = ""
        for _ln in _rules_txt.splitlines():
            if _ln[:1] not in (" ", "\t"):
                _m = re.match(r"~?\s*\b%s\s*=\s*(\d+)\s*(?://.*)?$" % re.escape(var), _ln)
                if _m and int(_m.group(1)) > 0 \
                        and not re.search(r"\{\s*%s\s*<" % re.escape(var), _prev):
                    vals.append(int(_m.group(1)))
            _prev = _ln
        return collections.Counter(vals).most_common(1)[0][0] if vals else None
    _end_rolled = _mode_off_var("fw_end", None)
    if _end_rolled is not None:
        # Rolled creation form found: a fixed literal elsewhere
        # (veteran entry default) must not override the roll.
        end_off = _end_rolled
        end_fixed = None
    else:
        end_off = _mode_off(r"fw_end_max\s*=\s*roll_rnt\(\)\s*\+\s*(\d+)", 20)
        end_fixed = _fixed_val("fw_end")
        if end_fixed is not None:
            end_off = end_fixed
    # (No third rolled stat and no currency in this series.)
    # --- CRT tables parsed from engine/crt.ink; ratio bands are a
    # hardcoded mirror of crt.ink ratio_to_col (keep in sync;
    # qa_full's crt_hash gate pins the table itself) ---
    crt_enemy = crt_fw = None
    _ratio_bands = [(None, -11, 0), (-10, -9, 1), (-8, -7, 2), (-6, -5, 3),
                    (-4, -3, 4), (-2, -1, 5), (0, 0, 6), (1, 2, 7), (3, 4, 8),
                    (5, 6, 9), (7, 8, 10), (9, 10, 11), (11, None, 12)]

    def _ratio_to_col(ratio):
        for lo, hi, col in _ratio_bands:
            if (lo is None or ratio >= lo) and (hi is None or ratio <= hi):
                return col
        return 6

    try:
        _crt_txt = (book_dir / cfg.get("crt_path", "../engine/crt.ink")).read_text(
            encoding="utf-8", errors="replace")

        def _crt_table(anchor):
            tbl = [[0] * 10 for _ in range(13)]
            part = _crt_txt.split(anchor, 1)[1].split("=== function", 1)[0]
            rnt = None
            for ln in part.splitlines():
                m = re.search(r"-\s*rnt\s*==\s*(\d+)", ln)
                if m:
                    rnt = int(m.group(1))
                    continue
                m = re.search(r"-\s*col\s*==\s*(\d+):\s*~ v = (\d+)", ln)
                if m and rnt is not None:
                    tbl[int(m.group(1))][rnt] = int(m.group(2))
            return tbl

        crt_enemy = _crt_table("crt_enemy_loss")
        crt_fw = _crt_table("crt_fw_loss")
        if sum(sum(r) for r in crt_enemy) == 0 or sum(sum(r) for r in crt_fw) == 0:
            crt_enemy = crt_fw = None
    except Exception:
        crt_enemy = crt_fw = None

    def _parse_combat_calls(stxt):
        calls = []
        for m in re.finditer(r"->\s*(combat\w*)\s*\(", stxt):
            i = m.end()
            depth = 1
            instr = False
            j = i
            while j < len(stxt) and depth:
                ch = stxt[j]
                if instr:
                    if ch == '"':
                        instr = False
                elif ch == '"':
                    instr = True
                elif ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                j += 1
            raw = stxt[i:j - 1]
            args = []
            cur = ""
            instr = False
            cdepth = 0
            for ch in raw:
                if instr:
                    cur += ch
                    if ch == '"':
                        instr = False
                elif ch == '"':
                    instr = True
                    cur += ch
                elif ch == "(":
                    cdepth += 1
                    cur += ch
                elif ch == ")":
                    cdepth -= 1
                    cur += ch
                elif ch == "," and cdepth == 0:
                    args.append(cur.strip())
                    cur = ""
                else:
                    cur += ch
            if cur.strip():
                args.append(cur.strip())

            def _lit(k):
                return (int(args[k]) if k < len(args)
                        and re.fullmatch(r"-?\d+", args[k]) else None)

            calls.append({"variant": m.group(1), "ecs": _lit(1),
                          "eend": _lit(2), "allow_evade": _lit(3) or 0,
                          "after_rounds": _lit(4) or 0,
                          "wbonus": _lit(5)})
        return calls

    def parse_knot(sid):
        lines = knots[sid]
        txt = "\n".join(lines)
        stitch_map = {}
        if stitch_mode in ("basic", "fixed"):
            cur_stitch = None
            for ln in lines:
                if stitch_mode == "fixed":
                    s0 = ln.strip()
                    if s0.startswith("+") or s0.startswith("==="):
                        cur_stitch = None
                sm = STITCH_RE.match(ln.strip())
                if sm:
                    cur_stitch = sm.group(1)
                    stitch_map[cur_stitch] = []
                    continue
                if cur_stitch is not None:
                    for dm in DIVERT_RE.finditer(_strip(ln)):
                        stitch_map[cur_stitch].append(int(dm.group(1)))
        choices = []
        if stitch_mode == "none":
            for ln in lines:
                m = CHOICE_RE.match(_strip(ln))
                if m:
                    cond_label = m.group(1)
                    tgt = int(m.group(2))
                    _cm = re.search(r"\{([^{}]+)\}", cond_label)
                    disc = _cm.group(1).strip() if _cm else None
                    req = None
                    choices.append((tgt, disc, req))
        else:
            for ln in lines:
                m = CHOICE_ANY_RE.match(_strip(ln))
                if m:
                    cond_label = m.group(1)
                    raw_tgt = m.group(2)
                    ms = re.match(r"sect(\d+)", raw_tgt)
                    if ms:
                        tgt = int(ms.group(1))
                    else:
                        sects = stitch_map.get(raw_tgt, [])
                        uniq = list(dict.fromkeys(sects))
                        if len(uniq) != 1:
                            continue
                        tgt = uniq[0]
                    _cm = re.search(r"\{([^{}]+)\}", cond_label)
                    disc = _cm.group(1).strip() if _cm else None
                    req = None
                    choices.append((tgt, disc, req))
        div_targets = [int(m.group(1)) for ln in lines for m in DIVERT_RE.finditer(_strip(ln))]
        has_rnt = "roll_rnt()" in txt
        has_mandatory = False
        mand_cond = None
        if not choices and len(div_targets) == 2:
            _mm = re.search(r"\{\s*([^{}]*fw_[^{}]*?)\s*:", txt)
            if _mm:
                has_mandatory = True
                mand_cond = _mm.group(1).strip()
        rnt_conds = re.findall(r"roll\d*\s*(<=|>=|>|<|==)\s*(\d+)", txt)
        has_combat = bool(COMBAT_ANY_RE.search(txt))
        has_capped = "combat_capped(" in txt
        has_evade = 'combat_result == "evaded"' in txt
        _stxt = "\n".join(_strip(ln) for ln in lines)
        end_loss = end_gain = end_var = 0
        end_full = False
        for ln in lines:
            if ln[:1].isspace():
                continue
            s = _strip(ln).strip()
            if re.search(r"\bfw_end\s*=\s*fw_end_max\b", s):
                end_full = True
            m = re.match(r"~?\s*fw_end\s*=\s*fw_end\s*([+-])\s*(.+)$", s)
            if m:
                expr = m.group(2).strip()
                if re.fullmatch(r"\d+", expr):
                    if m.group(1) == "-":
                        end_loss += int(expr)
                    else:
                        end_gain += int(expr)
                else:
                    end_var += 1
        drinks_req = re.findall(r"require_drink\s*\(\s*\)", _stxt)
        fire_calls = [int(x) for x in re.findall(r"fire_weapon\s*\(\s*(\d+)\s*\)", _stxt)]
        meals_req = re.findall(r"require_meal\s*\(\s*\)", _stxt)
        # Freeway effect tunnels (review round (k)): offers fold
        # into the require_* consumption model; charges, spends,
        # refills, restores and gives are applied in _apply_entry.
        meals_req = meals_req + re.findall(r"fw_offer_meal\b", _stxt)
        drinks_req = drinks_req + re.findall(r"fw_offer_drink\b", _stxt)
        shoot_calls = [int(x) for x in re.findall(r"fw_shoot\(\s*(\d+)\s*\)", _stxt)]
        shoot_var = len(re.findall(r"fw_shoot\(\s*fw_last_fired_kind\s*\)", _stxt))
        shoot_n_calls = [(int(k), int(n)) for k, n in
                         re.findall(r"fw_shoot_n\(\s*(\d+)\s*,\s*(\d+)\s*\)", _stxt)]
        shoot_n_var = [int(k) for k in
                       re.findall(r"fw_shoot_n\(\s*(\d+)\s*,\s*fw_p2_rounds\s*\)", _stxt)]
        spend_med = len(re.findall(r"fw_spend_medikit\b", _stxt))
        refill = bool(re.search(r"fw_refill_water(?:_cost1)?\b", _stxt))
        refill_cost1 = bool(re.search(r"fw_refill_water_cost1\b", _stxt))
        restore_amt = sum(int(x) for x in
                          re.findall(r"fw_restore_end\(\s*(\d+)\s*\)", _stxt))
        give_meals = sum(int(x) for x in
                         re.findall(r"fw_give_meals\(\s*(\d+)\s*\)", _stxt))
        give_drinks = sum(int(x) for x in
                          re.findall(r"fw_give_drinks\(\s*(\d+)\s*\)", _stxt))
        give_medikit = sum(int(x) for x in
                           re.findall(r"fw_give_medikit\(\s*(\d+)\s*\)", _stxt))
        give_ammo = [(int(c), int(n)) for c, n in
                     re.findall(r"fw_give_ammo\(\s*(\d+)\s*,\s*(\d+)\s*\)", _stxt)]
        skill_calls = [int(k) for k in
                       re.findall(r"fw_skill_test\(\s*\w+\s*,\s*(\d+)\s*\)", _stxt)]
        skill_adj_const = sum(int(x) for x in re.findall(
            r"fw_skill_test_total\s*=\s*fw_skill_test_total\s*\+\s*(\d+)", _stxt))
        _adj_rm = re.search(
            r"fw_skill_test_total\s*=\s*fw_skill_test_total\s*\+\s*fw_p2_rounds\s*\*\s*(\d+)", _stxt)
        skill_adj_rounds_mult = int(_adj_rm.group(1)) if _adj_rm else 0
        rounds_menu_vals = [int(x) for x in re.findall(
            r"fw_p2_rounds\s*=\s*(\d+)", _stxt) if int(x) > 0]
        p1_pick_roll = bool(re.search(r"p1_pick\s*=\s*roll_rnt\(\)", _stxt))
        p1_loss_roll = bool(re.search(r"p1_loss\s*=\s*roll_rnt\(\)", _stxt))
        counted_dec = {}
        for _cv in ("meals", "medikit_units", "water_drinks"):
            _n = len(re.findall(r"\b%s\s*=\s*%s\s*-\s*1\b" % (_cv, _cv), _stxt))
            if _n:
                counted_dec[_cv] = _n
        # Ordered conditional-divert tiers ({cond: -> A - cond2: -> B
        # - else: -> C} blocks) for mandatory routing in the walk.
        tiers = []
        tiers_else = None
        _tl = _stxt.split("\n")
        for _i, _ln in enumerate(_tl):
            _s = _ln.strip()
            _cm = re.match(r"^-?\s*\{([^{}]+):\s*$", _s) or \
                re.match(r"^-\s+([^{}:\n]+):\s*$", _s)
            if not _cm:
                continue
            _cond = _cm.group(1).strip()
            for _j in range(_i + 1, min(len(_tl), _i + 4)):
                _dm = re.search(r"->\s*sect(\d+)", _tl[_j])
                if _dm and _cond != "else":
                    tiers.append((_cond, int(_dm.group(1))))
                    break
                if _tl[_j].strip().startswith(("-", "+", "}")):
                    break
            if _cond == "else" and tiers_else is None:
                for _j in range(_i + 1, min(len(_tl), _i + 4)):
                    _dm = re.search(r"->\s*sect(\d+)", _tl[_j])
                    if _dm:
                        tiers_else = int(_dm.group(1))
                        break
                    if _tl[_j].strip().startswith(("-", "+", "}")):
                        break
        tiers_route = bool(tiers) and tiers_else is not None and (
            "fw_skill_test(" in _stxt or has_mandatory
            or any(not re.fullmatch(r"roll\d*\s*(<=|>=|>|<|==)\s*\d+",
                                    _c.strip()) for _c, _ in tiers))
        heal0 = False
        combats = _parse_combat_calls(_stxt)
        _cm = re.search(r"->\s*combat\w*\s*\(", _stxt)
        _pfx = _stxt[:_cm.start()] if _cm else ""
        _ig = re.findall(r"fw_ignore_end_loss\s*=\s*(\d+)", _pfx)
        _lm = re.findall(r"combat_round_limit\s*=\s*(\d+)", _pfx)
        _wl = re.findall(r"combat_win_at_limit\s*=\s*(\d+)", _pfx)
        _if = re.findall(r"combat_ignore_first\s*=\s*(\d+)", _pfx)
        _dl = re.findall(r"fw_weapon_delay_rounds\s*=\s*(\d+)", _pfx)
        _ir = re.findall(r"fw_combat_ignore_rounds\s*=\s*(\d+)", _pfx)
        _el = re.findall(r"fw_combat_evasion_last_round\s*=\s*(\d+)", _pfx)
        _wb = re.findall(r"fw_weapon_bonus\s*=\s*(-?\d+)", _pfx)
        _tm = re.findall(r"temp_cs_mod\s*=\s*(-?\d+)(?!\w)", _pfx)
        _tr = re.findall(r"temp_cs_mod_rounds\s*=\s*(\d+)", _pfx)
        for _cb in combats:
            _cb["fw_ignore_end_loss"] = bool(_ig and _ig[-1] == "1")
            _cb["round_limit"] = int(_lm[-1]) if _lm else 0
            _cb["win_at_limit"] = bool(_wl and _wl[-1] == "1")
            _cb["ignore_first"] = bool(_if and _if[-1] == "1")
            _cb["weapon_delay"] = int(_dl[-1]) if _dl else 0
            _cb["ignore_rounds"] = int(_ir[-1]) if _ir else 0
            _cb["evasion_last"] = int(_el[-1]) if _el else 0
            _cb["weapon_bonus_pre"] = int(_wb[-1]) if _wb else 0
            _cb["temp_cs_mod"] = int(_tm[-1]) if _tm else 0
            _cb["temp_cs_mod_rounds"] = int(_tr[-1]) if _tr else 0
        route = {}
        _rms = list(re.finditer(r'combat_result\s*==\s*"(win|evaded|dead|timeout|survived)"',
                                _stxt))
        for _ri, m in enumerate(_rms):
            # Slice to the next result gate (cap 600 chars): the
            # old fixed 160-char window missed the win diverts
            # at Book 3 sects 57/322 (191/203 chars past the
            # gate) and borrowed the next choice's divert for
            # the dead gate. A divert preceded by a fresh "+"
            # choice line belongs to that other choice, not to
            # this gate, so it is not taken as this route.
            _rend = _rms[_ri + 1].start() if _ri + 1 < len(_rms) else len(_stxt)
            _slice = _stxt[m.end():min(_rend, m.end() + 600)]
            dm = re.search(r"->\s*sect(\d+)", _slice)
            if dm and not re.search(r"(^|\n)\s*\+", _slice[:dm.start()]):
                route.setdefault(m.group(1), int(dm.group(1)))
        return {"choices": choices, "divs": div_targets, "has_rnt": has_rnt,
                "rnt_conds": rnt_conds, "mandatory": has_mandatory,
                "mand_cond": mand_cond, "has_combat": has_combat,
                "has_capped": has_capped, "has_evade": has_evade,
                "txt_has_gameover": "-> game_over" in txt,
                "end_loss": end_loss, "end_gain": end_gain,
                "end_full": end_full, "end_var": end_var,
                "drinks_req": drinks_req, "fire_calls": fire_calls,
                "meals_req": meals_req,
                "shoot_calls": shoot_calls, "shoot_var": shoot_var,
                "shoot_n_calls": shoot_n_calls, "shoot_n_var": shoot_n_var,
                "spend_med": spend_med, "refill": refill,
                "refill_cost1": refill_cost1, "restore_amt": restore_amt,
                "give_meals": give_meals, "give_drinks": give_drinks,
                "give_medikit": give_medikit, "give_ammo": give_ammo,
                "skill_calls": skill_calls,
                "skill_adj_const": skill_adj_const,
                "skill_adj_rounds_mult": skill_adj_rounds_mult,
                "rounds_menu_vals": rounds_menu_vals,
                "p1_pick_roll": p1_pick_roll, "p1_loss_roll": p1_loss_roll,
                "counted_dec": counted_dec,
                "tiers": tiers, "tiers_else": tiers_else,
                "tiers_route": tiers_route,
                "heal0": heal0, "combats": combats, "route": route}

    info = {s: parse_knot(s) for s in knots}

    _cb_total = sum(len(v["combats"]) for v in info.values())
    _cb_var = sum(1 for v in info.values() for c in v["combats"]
                  if c["ecs"] is None or c["eend"] is None)
    _ev_var = sum(v["end_var"] for v in info.values())
    _fixed_note = (f" end_fixed={end_fixed}" if end_fixed is not None else "")
    print(f"STATEFUL census (info only): cs_off={cs_off} end_off={end_off} fw_model={fw_model}{_fixed_note} "
          f"crt={'ok' if crt_enemy else 'MISSING'} combats={_cb_total} "
          f"combat_var={_cb_var} end_var_lines={_ev_var}")

    all_gated = []
    for s, v in info.items():
        if v["choices"] and all(d is not None for _, d, _ in v["choices"]):
            all_gated.append(s)
    print(f"ALL_GATED_CHOICE knots (potential softlock if state lacks the gated resource/skill): {all_gated} (info only)")
    fully_gated = []
    for s, v in info.items():
        if v["choices"]:
            ungated = [t for t, d, g in v["choices"] if d is None and g is None]
            if not ungated:
                fully_gated.append(s)
    print(f"FULLY_GATED (no ungated fallback): {fully_gated} (info only)")
    print(f"MANDATORY gates: {sorted([s for s, v in info.items() if v['mandatory']])} (info only)")
    print("RNT both-outcomes check (threshold splits):")
    for s in sorted([x for x in knots if info[x]['has_rnt']]):
        print(f"  sect{s}: conds={info[s]['rnt_conds']} divs={info[s]['divs']}")


    state_stats = {"record": True, "dead_by_sect": collections.Counter(),
                   "no_stateful_choice": 0, "end_at_terminal": [], "combat_sims": 0,
                   "combat_var_eend": 0, "combat_var_ecs": 0}

    def _cond_val(var, st):
        if var == "fw_cs":
            return st.get("cs", 0)
        if var == "fw_end":
            return st.get("end", 0)
        if var == "fw_end_max":
            return st.get("end_max", 0)
        if var == "fw_stealth_eff()":
            return st.get("fw_stealth", 3)
        if var == "fw_stealth_eff":
            return st.get("fw_stealth", 3)
        if var in st:
            return st[var]
        return None

    def _skill_add(kind, st):
        # Mirror of rules.ink fw_skill_test kind adds (review round
        # (k)); effective Stealth uses base Stealth (the walk does
        # not track Backpack load), an info-only approximation.
        _sv = lambda _n: st.get(_n, 0)
        _eff = st.get("fw_stealth", 3)
        _end = st.get("end", 0)
        return {
            1: _sv("fw_shooting"), 2: _sv("fw_driving"), 3: _eff,
            4: _sv("fw_perception"), 5: _sv("fw_fieldcraft"),
            6: _sv("fw_shooting") + _eff, 7: _sv("fw_driving") + _eff,
            8: _sv("fw_fieldcraft") + _sv("fw_perception"),
            9: _sv("fw_driving") + _sv("fw_perception"),
            10: _eff + _sv("fw_perception"),
            11: _sv("fw_shooting") + _sv("fw_perception"),
            12: _sv("fw_fieldcraft") + _eff,
            13: _end + _eff, 14: _sv("medikit_units"),
            15: _sv("fw_shooting") + _sv("fw_p2_rounds"),
            16: 1 if _eff >= 4 else 0,
            # Book 2 kinds 17/18 (final review): 18's weapon
            # adjustment is set by menu choice bodies the walk
            # does not track, so it reads 0 unless assigned in
            # the walked text (approximation, info-only walk).
            17: _sv("fw_driving") + _sv("fw_shooting"),
            18: _sv("fw_shooting") + _sv("fw_p2_weapon_adj"),
            19: _end + _sv("fw_driving"), 20: _end + _sv("fw_stealth"),
            21: _end + _sv("fw_perception"), 22: _end,
            # Book 4 kind 23 (sect343): Field Craft +3 with a
            # Flexible Saw / Bolt Cutters held; the walk does not
            # track Backpack contents, so the possession bonus is
            # ignored here (conservative: success leg harder).
            23: _sv("fw_fieldcraft"),
        }.get(kind, 0)

    def _eval_cond(cond, st):
        # Unknown/unparseable atoms widen to traversable (True), the
        # same over-approximation discipline as the state BFS.
        if not cond:
            return True
        c = str(cond).strip()
        neg = False
        if c.startswith("not "):
            neg = True
            c = c[4:].strip().strip("()").strip()
        m = re.fullmatch(r"(.+?)\s*(>=|<=|>|<|==)\s*(-?\d+|[A-Za-z_]\w*(?:\(\))?)", c)
        if not m:
            return True
        val = 0
        for _term in m.group(1).split("+"):
            _tv = _cond_val(_term.strip(), st)
            if _tv is None:
                return True
            val += _tv
        _rhs = m.group(3)
        if re.fullmatch(r"-?\d+", _rhs):
            num = int(_rhs)
        else:
            num = _cond_val(_rhs.strip(), st)
            if num is None:
                return True
        op = m.group(2)
        res = {">=": val >= num, "<=": val <= num, ">": val > num,
               "<": val < num, "==": val == num}[op]
        return (not res) if neg else res

    def _sim_combat(cb, preset, rng, st):
        """CRT-sim one parsed combat call; mutates st['end'].
        Returns win/evaded/dead/timeout/survived/skip."""
        if crt_enemy is None:
            return "skip"
        if cb["ecs"] is None:
            if state_stats["record"]:
                state_stats["combat_var_ecs"] += 1
            return "skip"
        if state_stats["record"]:
            state_stats["combat_sims"] += 1
            if cb["eend"] is None:
                state_stats["combat_var_eend"] += 1
        foe_end = cb["eend"] if cb["eend"] is not None else 24
        bonus = cb.get("wbonus")
        if bonus is None or bonus < 0:
            bonus = cb.get("weapon_bonus_pre") or 2
        for rnd in range(1, 201):
            evading = (bool(cb["allow_evade"])
                       and (cb.get("after_rounds", 0) <= 0 or rnd > cb["after_rounds"])
                       and (cb.get("evasion_last", 0) <= 0 or rnd <= cb.get("evasion_last", 0))
                       and rng.random() < 0.5)
            eff = st["cs"] + (0 if rnd <= cb.get("weapon_delay", 0) else bonus)
            if cb.get("temp_cs_mod_rounds", 0) <= 0 or rnd <= cb.get("temp_cs_mod_rounds", 0):
                eff += cb.get("temp_cs_mod", 0)
            col = _ratio_to_col(eff - cb["ecs"])
            rnt = rng.randint(0, 9)
            el = crt_enemy[col][rnt]
            ll = crt_fw[col][rnt]
            if cb.get("fw_ignore_end_loss"):
                ll = 0
            if cb.get("ignore_first") and rnd == 1:
                ll = 0
            if cb.get("ignore_rounds") and rnd <= cb["ignore_rounds"]:
                ll = 0
            if ll >= 999:
                st["end"] = 0
                return "dead"
            st["end"] -= ll
            if st["end"] <= 0:
                return "dead"
            if evading:
                return "evaded"
            foe_end = 0 if el >= 999 else max(0, foe_end - el)
            if cb.get("win_at_limit") and foe_end <= 0:
                return "win"
            if cb.get("round_limit") and rnd >= cb["round_limit"]:
                return "survived"
            if foe_end <= 0:
                return "win"
        return "timeout"

    def _apply_entry(cur, preset, rng, st):
        """Apply one sect-entry state step. Returns (dead_bool, route_cur)."""
        v = info[cur]
        if v["end_full"]:
            st["end"] = st["end_max"]
        if v["end_gain"]:
            st["end"] = min(st["end_max"], st["end"] + v["end_gain"])
        if v["end_loss"]:
            st["end"] -= v["end_loss"]
        if st["end"] <= 0:
            return True, None
        if v.get("rounds_menu_vals"):
            st["fw_p2_rounds"] = rng.choice(v["rounds_menu_vals"])
        if v.get("p1_pick_roll"):
            st["p1_pick"] = rng.randint(0, 9)
        if v.get("p1_loss_roll"):
            st["p1_loss"] = rng.randint(0, 9)
        for _kind in v.get("skill_calls", []):
            _pick = rng.randint(0, 9)
            st["fw_skill_test_pick"] = _pick
            st["fw_skill_test_total"] = _pick + _skill_add(_kind, st)
        if v.get("skill_calls"):
            st["fw_skill_test_total"] = st.get("fw_skill_test_total", 0) \
                + v.get("skill_adj_const", 0) \
                + st.get("fw_p2_rounds", 0) * v.get("skill_adj_rounds_mult", 0)
        for _req in v["meals_req"]:
            if st.get("meals", 0) > 0:
                st["meals"] -= 1
            else:
                st["end"] -= 3
            if st["end"] <= 0:
                return True, None
        if v.get("refill"):
            if v.get("refill_cost1"):
                if st.get("medikit_units", 0) > 0:
                    st["medikit_units"] -= 1
                    st["water_drinks"] = 4
            else:
                st["water_drinks"] = 4
        for _req in v.get("drinks_req", []):
            if st.get("water_drinks", 0) > 0:
                st["water_drinks"] -= 1
            else:
                st["end"] -= 3
            if st["end"] <= 0:
                return True, None
        if v.get("give_meals"):
            st["meals"] = st.get("meals", 0) + v["give_meals"]
        if v.get("give_drinks"):
            st["water_drinks"] = min(4, st.get("water_drinks", 0) + v["give_drinks"])
        if v.get("give_medikit"):
            st["medikit_units"] = min(12, st.get("medikit_units", 0) + v["give_medikit"])
        for _cal, _n in v.get("give_ammo", []):
            _ak = {1: "ammo_9mm", 2: "ammo_762", 3: "ammo_12g"}.get(_cal)
            if _ak:
                st[_ak] = st.get(_ak, 0) + _n
        if v.get("restore_amt"):
            st["end"] = min(st["end_max"], st["end"] + v["restore_amt"])
        for _cv, _n in v.get("counted_dec", {}).items():
            st[_cv] = max(0, st.get(_cv, 0) - _n)
        for _ in range(v.get("spend_med", 0)):
            if st.get("medikit_units", 0) > 0:
                st["medikit_units"] -= 1
        def _charge(_k, _n=1):
            _cost = (6 if _k == 2 else 1) * _n
            if _k in (1, 2):
                st["ammo_9mm"] = max(0, st.get("ammo_9mm", 0) - _cost)
            elif _k == 3:
                st["ammo_12g"] = max(0, st.get("ammo_12g", 0) - _cost)
            elif _k == 4:
                st["ammo_762"] = max(0, st.get("ammo_762", 0) - _cost)
            else:
                return
            st["fw_last_fired_kind"] = _k
        for _kind in v.get("fire_calls", []):
            _charge(_kind)
        for _kind in v.get("shoot_calls", []):
            _charge(_kind)
        for _ in range(v.get("shoot_var", 0)):
            if st.get("fw_last_fired_kind") in (1, 2, 3, 4):
                _charge(st["fw_last_fired_kind"])
        for _k, _n in v.get("shoot_n_calls", []):
            _charge(_k, _n)
        for _k in v.get("shoot_n_var", []):
            _n = st.get("fw_p2_rounds", 0)
            _cost = (6 if _k == 2 else 1) * _n
            _have = (st.get("ammo_9mm", 0) if _k in (1, 2)
                     else st.get("ammo_12g", 0) if _k == 3
                     else st.get("ammo_762", 0))
            if _n > 0 and _have >= _cost:
                _charge(_k, _n)
            elif _n > 0:
                st["fw_p2_rounds"] = 0
        route_cur = None
        for cb in v["combats"]:
            outcome = _sim_combat(cb, preset, rng, st)
            if outcome == "dead":
                return True, None
            if outcome in ("win", "evaded", "timeout", "survived") and outcome in v["route"]:
                route_cur = v["route"][outcome]
        if route_cur is not None and rng.random() >= 0.65:
            route_cur = None
        return False, route_cur

    def walk(start, preset, rng, max_steps=200, stateful=True):
        path = [start]
        cur = start
        _preset = preset if isinstance(preset, dict) else {}
        if stateful:
            st = {"cs": cs_off + rng.randint(0, 9),
                  "end_max": (end_fixed if end_fixed is not None
                              else end_off + rng.randint(0, 9)),
                  "meals": 3, "water_drinks": 4, "medikit_units": 0,
                  "ammo_9mm": 30, "ammo_762": 0, "ammo_12g": 0,
                  "fw_last_fired_kind": 0, "fw_p2_rounds": 0,
                  "fw_skill_test_total": 0, "fw_skill_test_pick": 0,
                  "p1_pick": 0, "p1_loss": 0}
            for _sk in ("fw_driving", "fw_shooting", "fw_fieldcraft",
                        "fw_stealth", "fw_perception"):
                st[_sk] = int(_preset.get(_sk, 3))
            st["end"] = st["end_max"]
        else:
            st = {"cs": 0, "end_max": 0, "end": 0, "meals": 0,
                  "water_drinks": 0, "medikit_units": 0,
                  "ammo_9mm": 0, "ammo_762": 0, "ammo_12g": 0,
                  "fw_last_fired_kind": 0, "fw_p2_rounds": 0,
                  "fw_skill_test_total": 0, "fw_skill_test_pick": 0,
                  "p1_pick": 0, "p1_loss": 0}
            for _sk in ("fw_driving", "fw_shooting", "fw_fieldcraft",
                        "fw_stealth", "fw_perception"):
                st[_sk] = int(_preset.get(_sk, 3))
        for _ in range(max_steps):
            v = info[cur]
            if stateful:
                _dead, _route = _apply_entry(cur, preset, rng, st)
                if _dead:
                    if state_stats["record"]:
                        state_stats["dead_by_sect"][cur] += 1
                    return path + ["game_over"], "dead_end"
                if _route is not None:
                    cur = _route
                    path.append(cur)
                    continue
            if not v["choices"] and not v["divs"]:
                if state_stats["record"]:
                    state_stats["end_at_terminal"].append(st["end"])
                return path, "terminal"
            if v["choices"]:
                avail = []
                for tgt, cond, _req in v["choices"]:
                    if cond is not None and not _eval_cond(cond, st):
                        continue
                    avail.append(tgt)
                if extra_divs:
                    for d in set(v["divs"]):
                        if d not in set(t for t, _, _ in v["choices"]):
                            avail.append(d)
                if not avail:
                    if stateful and v["choices"]:
                        if state_stats["record"]:
                            state_stats["no_stateful_choice"] += 1
                        return path, "no_stateful_choice"
                    return path, "softlock_no_choice"
                cur = rng.choice(avail)
                path.append(cur)
                continue
            if v.get("tiers_route"):
                _tgt = v.get("tiers_else")
                for _cond, _t in v["tiers"]:
                    if _eval_cond(_cond, st):
                        _tgt = _t
                        break
                if _tgt is not None:
                    cur = _tgt
                    path.append(cur)
                    continue
            if v["has_rnt"]:
                divs = v["divs"]
                conds = v["rnt_conds"]
                if len(divs) == 1:
                    cur = divs[0]
                    path.append(cur)
                    continue
                elif len(divs) == 2 and len(conds) >= 1:
                    try:
                        thr = int(conds[0][1])
                        op = conds[0][0]
                    except Exception:
                        thr = 4
                        op = "<="
                    r = rng.randint(0, 9)
                    if op == "<=":
                        cur = divs[0] if r <= thr else divs[1]
                    elif op == ">=":
                        cur = divs[0] if r >= thr else divs[1]
                    else:
                        cur = rng.choice(divs)
                    path.append(cur)
                    continue
                elif len(divs) == 3:
                    try:
                        t0 = int(conds[0][1])
                        t1 = int(conds[1][1])
                    except Exception:
                        cur = rng.choice(divs)
                        path.append(cur)
                        continue
                    r = rng.randint(0, 9)
                    if r <= t0:
                        cur = divs[0]
                    elif r <= t1:
                        cur = divs[1]
                    else:
                        cur = divs[2]
                    path.append(cur)
                    continue
                else:
                    cur = rng.choice(divs)
                    path.append(cur)
                    continue
            if v["mandatory"]:
                if _eval_cond(v["mand_cond"], st):
                    cur = v["divs"][0]
                else:
                    cur = v["divs"][1]
                path.append(cur)
                continue
            divs = v["divs"]
            if len(divs) == 0:
                return path, "terminal_no_div"
            elif len(divs) == 1:
                cur = divs[0]
                path.append(cur)
                continue
            else:
                cur = rng.choice(list(set(divs)))
                path.append(cur)
                continue
        return path, "max_steps"

    _skill_vars = ("fw_driving", "fw_shooting", "fw_fieldcraft",
                   "fw_stealth", "fw_perception")

    def _preset(focus=None):
        d = {k: 3 for k in _skill_vars}
        if focus:
            d[focus] += 4
        else:
            for k in ("fw_driving", "fw_shooting", "fw_fieldcraft", "fw_stealth"):
                d[k] += 1
        return d

    configs = [("balanced", _preset())] + [("focus-" + k[3:], _preset(k)) for k in _skill_vars]

    total_runs = 0
    visit_counts = collections.Counter()
    terminal_hits = collections.Counter()
    softlocks = []
    softlock_sects = set()
    rnt_outcomes = collections.defaultdict(set)
    unreachable = set(knots.keys())
    samples = []
    for cfg_name, dset in configs:
        rng = random.Random(_common.stable_seed(cfg_name))
        for _ in range(n_per):
            total_runs += 1
            path, reason = walk(1, dset, rng)
            for s in path:
                if isinstance(s, int):
                    visit_counts[s] += 1
                    unreachable.discard(s)
            last = path[-1]
            if reason == "terminal" and isinstance(last, int):
                terminal_hits[last] += 1
            # Final series review: the stateful walk reports an
            # all-choices-gated dead end as "no_stateful_choice",
            # which the old startswith("softlock") collection
            # never matched (the gate was dead code). Collect it
            # and exact-match the sect set against the per-book
            # fuzz_softlock_allow pin (preset-model limitations
            # only; a new all-gated sect fails loud).
            if reason.startswith("softlock") or reason == "no_stateful_choice":
                softlocks.append((cfg_name, path[-1] if path else None))
                if path and isinstance(path[-1], int):
                    softlock_sects.add(path[-1])
            for a, b in zip(path, path[1:]):
                if isinstance(a, int) and isinstance(b, int) and info[a]['has_rnt']:
                    rnt_outcomes[a].add(b)
            if len(samples) < 5 and total_runs % 200 == 1:
                samples.append((cfg_name, path[:20], reason))

    print(f"\nFUZZ total_runs={total_runs} configs={len(configs)} N_per={n_per}")
    _nsec = _common.book_section_count(book_dir, 350)
    print(f"VISIT coverage: visited={len(visit_counts)}/{_nsec} = {len(visit_counts) / _nsec * 100:.1f}% (info only)")
    print(f"UNVISITED count={len(unreachable)} list={sorted(unreachable)} (info only, sampling)")
    least = sorted(visit_counts.items(), key=lambda x: x[1])[:20]
    most = sorted(visit_counts.items(), key=lambda x: -x[1])[:10]
    print(f"LEAST visited (sid,hits): {least}")
    print(f"MOST visited (sid,hits): {most}")
    print(f"TERMINAL hits distribution: {dict(sorted(terminal_hits.items()))} total_terminal_hits={sum(terminal_hits.values())}")
    _dead_terms = sorted(s for s in terminal_hits
                         if info.get(s, {}).get("txt_has_gameover"))
    _vivo_terms = sorted(s for s in terminal_hits
                         if not info.get(s, {}).get("txt_has_gameover"))
    print(f"TERMINAL split (info only): dead(game_over)={_dead_terms} "
          f"hits={sum(terminal_hits[s] for s in _dead_terms)} "
          f"non_dead={_vivo_terms} hits={sum(terminal_hits[s] for s in _vivo_terms)}")
    _ss = state_stats
    _eat = sorted(_ss["end_at_terminal"])
    _eat_med = _eat[len(_eat) // 2] if _eat else -1
    _eat_min = _eat[0] if _eat else -1
    _eat_low = sum(1 for x in _eat if x <= 5)
    _dead_top = sorted(_ss["dead_by_sect"].items(), key=lambda kv: -kv[1])[:10]
    print(f"STATEFUL (info only): dead_end_runs={sum(_ss['dead_by_sect'].values())} "
          f"dead_top={_dead_top} no_stateful_choice_runs={_ss['no_stateful_choice']} "
          f"terminal_end_min={_eat_min} terminal_end_median={_eat_med} "
          f"terminal_end_le5={_eat_low}/{len(_eat)} combat_sims={_ss['combat_sims']} "
          f"combat_var_ecs={_ss['combat_var_ecs']} combat_var_eend={_ss['combat_var_eend']}")
    print(f"SOFTLOCKS count={len(softlocks)} list={softlocks[:20]}")
    print("RNT both-outcomes (walk sampling, info only; gate is RNT_UNIT below):")
    for s in sorted([x for x in knots if info[x]['has_rnt']]):
        divs = set(info[s]['divs'])
        hit = rnt_outcomes.get(s, set())
        if hit == divs or (len(divs) == 1 and len(hit) == 1):
            both = "OK"
        elif visit_counts.get(s, 0) == 0:
            both = "UNVISITED"
        else:
            both = "PARTIAL"
        print(f"  sect{s}: expected={sorted(divs)} hit={sorted(hit)} {both}")
    print("\nSAMPLE paths (section numbers only, truncated 20):")
    for cfg_name, path, reason in samples:
        print(f"  {cfg_name}: {path} end={reason}")
    state_stats["record"] = False
    print("\nGATED reachability (info only):")
    per_cfg = {}
    for cfg_name, dset in configs:
        rng = random.Random(_common.stable_seed(cfg_name))
        vc = set()
        for _ in range(n_per):
            path, _ = walk(1, dset, rng, stateful=False)
            for s in path:
                if isinstance(s, int):
                    vc.add(s)
        per_cfg[cfg_name] = vc
        print(f"  {cfg_name}: visited={len(vc)}")
    if "all-full" in per_cfg and "all-empty" in per_cfg:
        gated_only = sorted(per_cfg["all-full"] - per_cfg["all-empty"])
        print(f"GATED_ONLY (full but not empty): count={len(gated_only)} list={gated_only}")
    else:
        print(f"GATED_ONLY (skill-preset mode): presets={len(per_cfg)} (info only)")
    print("\nCOMBAT branch coverage (evade vs win targets, info only):")
    for s in sorted([x for x in knots if info[x]['has_evade']]):
        print(f"  sect{s}: divs={info[s]['divs']} visited={visit_counts.get(s, 0)}")

    mix_skip = set(cfg.get("rnt_mix_skip", []))
    loop_skip = set(cfg.get("rnt_unit_loop_skip", []))

    _ROLL_BLOCK_COND_RE = re.compile(
        r"\b(?:roll\d*|fw_skill_test_total)\s*(<=|>=|>|<|==)\s*(\d+)")
    _RNT_COND_RE = re.compile(r"roll\d*\s*(<=|>=|>|<|==)\s*(\d+)")

    def _scoped_rnt(lines):
        # RNT_UNIT inputs scoped to roll-controlled conditional
        # blocks only: outermost {...} groups carrying a comparison
        # on roll*/fw_skill_test_total. Non-roll gates in the same
        # knot (e.g. a medikit footnote gate or fw_dead entry block
        # before the roll block) contribute no divs/conds. Conds are
        # aggregated across roll-controlled groups (a roll-adjust
        # group with no divert still contributes its cond, as
        # before). Falls back to whole-knot divs/conds when no
        # roll-controlled group carries a sect divert (1-way cost
        # knots), preserving prior behaviour there. The walk parser
        # (parse_knot) is unchanged.
        text = "\n".join(_strip(ln) for ln in lines)
        blocks = []
        depth = 0
        start = None
        instr = False
        for idx, ch in enumerate(text):
            if instr:
                if ch == '"':
                    instr = False
            elif ch == '"':
                instr = True
            elif ch == "{":
                if depth == 0:
                    start = idx
                depth += 1
            elif ch == "}":
                if depth > 0:
                    depth -= 1
                    if depth == 0 and start is not None:
                        blocks.append(text[start:idx + 1])
                        start = None
        divs = []
        conds = []
        for blk in blocks:
            bconds = _ROLL_BLOCK_COND_RE.findall(blk)
            if not bconds:
                continue
            conds.extend(bconds)
            divs.extend(int(m.group(1)) for m in DIVERT_RE.finditer(blk))
        if not divs:
            divs = [int(m.group(1)) for ln in lines
                    for m in DIVERT_RE.finditer(_strip(ln))]
            conds = _RNT_COND_RE.findall(chr(10).join(lines))
        return divs, conds

    def rnt_unit_test():
        rnt_sids = sorted([x for x in knots if info[x]['has_rnt']])
        print("RNT_UNIT static 0-9 enumeration (deterministic, not walk-based):")
        passed = 0
        skipped = 0
        for sid in rnt_sids:
            txt = chr(10).join(knots[sid])
            nroll = txt.count('roll_rnt()')
            if sid in mix_skip:
                print(f"  sect{sid} mixed 1-gated+2-way RNT (manually verified) OK (by-design skip)")
                passed += 1
                skipped += 1
                continue
            divs, conds = _scoped_rnt(knots[sid])
            if len(divs) == 1:
                ok = (nroll >= 1)
                if ok:
                    passed += 1
                print(f"  sect{sid} 1-way cost: conds={conds} divs={divs} nroll={nroll} all0-9->{divs[0]} {'OK' if ok else 'MISS'}")
                continue
            if len(divs) == 2 and len(conds) >= 1:
                op, thr_s = conds[0][0], conds[0][1]
                try:
                    thr = int(thr_s)
                except Exception:
                    thr = None
                hit = set()
                cover = {}
                if thr is not None and op in ('<=', '>=', '>', '<', '=='):
                    for r in range(10):
                        if op == '<=':
                            take_first = (r <= thr)
                        elif op == '>=':
                            take_first = (r >= thr)
                        elif op == '>':
                            take_first = (r > thr)
                        elif op == '<':
                            take_first = (r < thr)
                        else:
                            take_first = (r == thr)
                        tgt = divs[0] if take_first else divs[1]
                        hit.add(tgt)
                        cover.setdefault(tgt, []).append(r)
                ok = (hit == set(divs))
                if ok:
                    passed += 1
                print(f"  sect{sid} 2-way {op}{thr}: divs={divs} hit={sorted(hit)} cover={ {k: (min(v), max(v), len(v)) for k, v in cover.items()} } {'OK' if ok else 'MISS'}")
                continue
            if len(divs) == 3:
                try:
                    t0 = int(conds[0][1])
                    t1 = int(conds[1][1])
                    assert conds[0][0] == '<=' and conds[1][0] == '<='
                except Exception:
                    print(f"  sect{sid} 3-way parse FAIL conds={conds} divs={divs}")
                    continue
                hit = set()
                cover = {}
                for r in range(10):
                    if r <= t0:
                        tgt = divs[0]
                    elif r <= t1:
                        tgt = divs[1]
                    else:
                        tgt = divs[2]
                    hit.add(tgt)
                    cover.setdefault(tgt, []).append(r)
                ok = (hit == set(divs))
                if ok:
                    passed += 1
                print(f"  sect{sid} 3-way <={t0}/<={t1}: divs={divs} hit={sorted(hit)} cover={ {k: (min(v), max(v), len(v)) for k, v in cover.items()} } {'OK' if ok else 'MISS'}")
                continue
            if sid in loop_skip:
                print(f"  sect{sid} loop (RNT for outcome not branch, verified) OK (by-design skip)")
                passed += 1
                skipped += 1
                continue
            if len(divs) >= 4 and len(conds) == len(divs) - 1 and all(op == '<=' for op, _ in conds):
                try:
                    thrs = [int(thr) for _, thr in conds]
                except Exception:
                    print(f"  sect{sid}: N-way parse FAIL conds={conds} divs={divs}")
                    continue
                hit = set()
                cover = {}
                for r in range(10):
                    tgt = None
                    for i, thr in enumerate(thrs):
                        if r <= thr:
                            tgt = divs[i]
                            break
                    if tgt is None:
                        tgt = divs[-1]
                    hit.add(tgt)
                    cover.setdefault(tgt, []).append(r)
                ok = (hit == set(divs))
                if ok:
                    passed += 1
                print(f"  sect{sid} N-way {len(divs)}-way <=thrs{thrs}: divs={divs} hit={sorted(hit)} {'OK' if ok else 'MISS'}")
                continue
            print(f"  sect{sid}: UNHANDLED conds={conds} divs={divs} MISS")
        print(f"RNT_UNIT summary: {passed}/{len(rnt_sids)} both/all-outcomes OK (static 0-9; enforced={passed - skipped} skipped={skipped})")
        return passed, len(rnt_sids)

    rnt_pass, rnt_total = rnt_unit_test()
    # Freeway Warrior: per-book directed checks are authored fresh per book
    # (bookNN/qa_config.py driven, added at book 01). The generic
    # divert-graph walk, RNT-unit, softlock and stateful coverage gates
    # above are the portable core of this tool.
    directed_ok = True
    print(f"DETERMINISTIC summary: RNT_UNIT {rnt_pass}/{rnt_total} + DIRECTED_SKIPPED={'OK' if directed_ok else 'FAIL'}")

    fails = []
    _allow_sl = cfg.get("fuzz_softlock_allow")
    if _allow_sl is not None:
        if sorted(softlock_sects) != sorted(int(x) for x in _allow_sl):
            fails.append("fuzz_softlock_allow symdiff=%s" % sorted(softlock_sects ^ set(int(x) for x in _allow_sl)))
    elif softlocks:
        fails.append(f"softlocks={len(softlocks)}")
    if rnt_pass != rnt_total:
        fails.append(f"rnt_unit={rnt_pass}/{rnt_total}")
    if not directed_ok:
        fails.append("directed=FAIL")
    print(f"QA_FUZZ book={book} {'PASS' if not fails else 'FAIL: ' + ','.join(fails)}")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
