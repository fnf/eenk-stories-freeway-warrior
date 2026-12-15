#!/usr/bin/env python3
"""Monte Carlo combat QA for Freeway Warrior. Live-parses sections_*.ink.

Numbers only: sect IDs + stats. No prose, no enemy names.
Exit 0 iff parse/count asserts pass (or SKIP when disabled for the
book), 1 on assert failure, 2 on usage/env failure.

Model (mirrors engine/toolkit.ink combat()): per trial, fresh
creation rolls (Close Combat Skill = RNT + offset, ENDURANCE =
RNT + offset, offsets parsed from the book's rules.ink with printed
defaults 10/20). Combat Ratio = CCS + weapon bonus - enemy CCS;
both losses are the unscaled Close Combat Results Table values,
parsed at runtime from engine/crt.ink (ratio bands + both loss
tables; no retyped numbers). The weapon bonus is the combat()
6th argument when >= 0, else a literal fw_weapon_bonus set before
the call, else the carried default (+2 Hunting Knife). A literal
temp_cs_mod set before the call (with its temp_cs_mod_rounds
window) is applied. Evade (where allowed) is taken at the earliest
allowed round; that round's enemy loss is ignored and Cal Phoenix
loss still applies. Literal round limits, win-at-limit,
ignore-first and ignore-all flags set before the call are modelled
with the toolkit's precedence (dead > evaded > win-at-limit >
survived > win). K (999) is honoured before losses are applied.

Win rates are report data, never a gate. Per-book expects come
from bookNN/qa_config.py (expected_combat_blocks/knots).
"""
import argparse
import collections
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common


def _run_fw_montecarlo(book_dir, cfg, book, n):
    crt_path = book_dir / cfg.get("crt_path", "../engine/crt.ink")
    try:
        crt_txt = crt_path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        print(f"QA_MONTECARLO book={book} FAIL crt_missing=1")
        return 2
    bands = []
    part = crt_txt.split("function ratio_to_col", 1)[1].split("=== function", 1)[0]
    for ln in part.splitlines():
        m = re.search(r"return\s+(\d+)", ln)
        if not m:
            continue
        lo = hi = None
        for op, val in re.findall(r"ratio\s*(<=|>=|==)\s*(-?\d+)", ln):
            v = int(val)
            if op == "<=":
                hi = v
            elif op == ">=":
                lo = v
            else:
                lo = hi = v
        bands.append((lo, hi, int(m.group(1))))

    def _table(anchor):
        tbl = [[0] * 10 for _ in range(13)]
        seg = crt_txt.split(anchor, 1)[1].split("=== function", 1)[0]
        rnt = None
        for ln in seg.splitlines():
            m = re.search(r"-\s*rnt\s*==\s*(\d+)", ln)
            if m:
                rnt = int(m.group(1))
                continue
            m = re.search(r"-\s*col\s*==\s*(\d+):\s*~ v = (\d+)", ln)
            if m and rnt is not None:
                tbl[int(m.group(1))][rnt] = int(m.group(2))
        return tbl

    try:
        crt_enemy = _table("crt_enemy_loss")
        crt_fw = _table("crt_fw_loss")
    except Exception:
        print(f"QA_MONTECARLO book={book} FAIL crt_parse=1")
        return 2
    if len(bands) != 13 or sum(sum(r) for r in crt_enemy) == 0 or sum(sum(r) for r in crt_fw) == 0:
        print(f"QA_MONTECARLO book={book} FAIL crt_parse=1 bands={len(bands)}")
        return 2

    def ratio_to_col(ratio):
        for lo, hi, col in bands:
            if (lo is None or ratio >= lo) and (hi is None or ratio <= hi):
                return col
        return bands[-1][2]

    # Creation offsets from rules.ink (direct or temp-var roll form).
    rules_txt = ""
    rp = book_dir / "rules.ink"
    if rp.exists():
        rules_txt = rp.read_text(encoding="utf-8", errors="replace")

    def _off(var, default):
        vals = [int(x) for x in re.findall(re.escape(var) + r"\s*=\s*roll_rnt\(\)\s*\+\s*(\d+)", rules_txt)]
        if vals:
            return collections.Counter(vals).most_common(1)[0][0]
        for tv in re.findall(r"(\w+)\s*=\s*roll_rnt\(\)", rules_txt):
            vals = [int(x) for x in re.findall(re.escape(var) + r"\s*=\s*" + re.escape(tv) + r"\s*\+\s*(\d+)", rules_txt)]
            if vals:
                return collections.Counter(vals).most_common(1)[0][0]
        return default

    cs_off = _off("fw_cs", 10)
    end_off = _off("fw_end", 20)

    # Parse combat calls (balanced-paren, quote-aware; foe arg ignored).
    cells = []
    parse_fail = 0
    knots = {}
    order = []
    for cp in _common.chunk_paths(book_dir):
        cur = None
        for ln in cp.read_text(encoding="utf-8", errors="replace").splitlines():
            m = _common.KNOT_RE.match(ln.strip())
            if m:
                cur = int(m.group(1))
                knots[cur] = []
                order.append(cur)
                continue
            if cur is not None:
                knots[cur].append(_common.strip_ink_comment(ln))
    for sid in order:
        stxt = "\n".join(knots[sid])
        # Final series review: combat_capped( cells are invisible
        # to the combat() finder below -- fail closed on the
        # unsupported shape instead of silently skipping it.
        parse_fail += stxt.count("combat_capped(")
        idx = 0
        for m in re.finditer(r"->\s*combat\s*\(", stxt):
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
                return int(args[k]) if k < len(args) and re.fullmatch(r"-?\d+", args[k]) else None

            ecs, eend, allow, after, wbonus = _lit(1), _lit(2), _lit(3), _lit(4), _lit(5)
            if ecs is None or eend is None or allow is None or after is None or wbonus is None or len(args) != 6:
                parse_fail += 1
                continue
            _pfx = stxt[:m.start()]

            def _last_int(pat):
                vals = re.findall(pat, _pfx)
                return int(vals[-1]) if vals else None

            _ignore = _last_int(r"fw_ignore_end_loss\s*=\s*(\d+)") == 1
            _lm = re.findall(r"combat_round_limit\s*=\s*(\d+)", _pfx)
            _limit = int(_lm[-1]) if _lm else 0
            _winat = _last_int(r"combat_win_at_limit\s*=\s*(\d+)") == 1
            _first = _last_int(r"combat_ignore_first\s*=\s*(\d+)") == 1
            _delay = _last_int(r"fw_weapon_delay_rounds\s*=\s*(\d+)") or 0
            _ignr = _last_int(r"fw_combat_ignore_rounds\s*=\s*(\d+)") or 0
            _evlast = _last_int(r"fw_combat_evasion_last_round\s*=\s*(\d+)") or 0
            _bonus_pre = _last_int(r"fw_weapon_bonus\s*=\s*(-?\d+)")
            _temp = _last_int(r"temp_cs_mod\s*=\s*(-?\d+)") or 0
            _temp_rounds = _last_int(r"temp_cs_mod_rounds\s*=\s*(\d+)") or 0
            if wbonus >= 0:
                bonus = wbonus
            elif _bonus_pre:
                bonus = _bonus_pre
            else:
                bonus = 2  # carried Hunting Knife (creation grant)
            cells.append((sid, idx, ecs, eend, allow, after, bonus,
                          _ignore, _limit, _winat, _first, _temp, _temp_rounds,
                          _delay, _ignr, _evlast))
            idx += 1
    exp_blocks = cfg.get("expected_combat_blocks")
    exp_knots = cfg.get("expected_combat_knots")
    got_knots = len({c[0] for c in cells})
    print(f"BOOK {book} FW-MONTECARLO N={n} cells={len(cells)} knots={got_knots} parse_fail={parse_fail} cs_off={cs_off} end_off={end_off}")
    print("STRATEGY ratio-unscaled,weapon-carried-default,evade-earliest,limit+ignore+first+temp+delay+ignr+evlast-modelled")
    fails = []
    if parse_fail:
        fails.append(f"parse_fail={parse_fail}")
    if exp_blocks is not None and len(cells) != exp_blocks:
        fails.append(f"blocks={len(cells)}!={exp_blocks}")
    if exp_knots is not None and got_knots != exp_knots:
        fails.append(f"knots={got_knots}!={exp_knots}")
    if fails:
        print(f"QA_MONTECARLO book={book} FAIL:{','.join(fails)}")
        return 1
    tot_w = tot_t = 0
    zero_sects = []
    zero_evaded_sects = []
    for sid, idx, ecs, eend, allow, after, bonus, _ignore, _limit, _winat, _first, _temp, _temp_rounds, _delay, _ignr, _evlast in cells:
        rng = random.Random(_common.stable_seed(f"sect{sid}#{idx}", salt="qa-montecarlo-fw-v1"))
        counts = {"win": 0, "dead": 0, "evaded": 0, "timeout": 0, "survived": 0}
        rounds_sum = 0
        for _ in range(n):
            cs = cs_off + rng.randint(0, 9)
            end = end_off + rng.randint(0, 9)
            foe = eend
            outcome = "timeout"
            for rnd in range(1, 501):
                evading = (bool(allow) and (after <= 0 or rnd > after)
                           and (_evlast <= 0 or rnd <= _evlast))
                eff = cs + (0 if rnd <= _delay else bonus)
                if _temp_rounds <= 0 or rnd <= _temp_rounds:
                    eff += _temp
                col = ratio_to_col(eff - ecs)
                rnt = rng.randint(0, 9)
                el = crt_enemy[col][rnt]
                ll = crt_fw[col][rnt]
                if _ignore:
                    ll = 0
                if _first and rnd == 1:
                    ll = 0
                if _ignr and rnd <= _ignr:
                    ll = 0
                if ll >= 999:
                    end = 0
                else:
                    end -= ll
                if end <= 0:
                    outcome = "dead"
                    rounds_sum += rnd
                    break
                if evading:
                    outcome = "evaded"
                    rounds_sum += rnd
                    break
                foe = 0 if el >= 999 else max(0, foe - el)
                if _winat and foe <= 0:
                    outcome = "win"
                    rounds_sum += rnd
                    break
                if _limit and rnd >= _limit:
                    outcome = "survived"
                    rounds_sum += rnd
                    break
                if foe <= 0:
                    outcome = "win"
                    rounds_sum += rnd
                    break
            else:
                rounds_sum += 500
            counts[outcome] += 1
        tot_w += counts["win"]
        tot_t += n

        def pct(c):
            return int(round(c * 100 / n)) if n else 0

        print(f"  sect{sid}#{idx} CS={ecs} END={eend} allow={allow} after={after} bonus={bonus} win={pct(counts['win'])}% dead={pct(counts['dead'])}% evaded={pct(counts['evaded'])}% survived={pct(counts['survived'])}% timeout={pct(counts['timeout'])}% avgR={rounds_sum / n:.1f}")
        if counts["win"] == 0:
            zero_sects.append(sid)
            if counts["evaded"] > 0:
                zero_evaded_sects.append(sid)
    overall = int(round(tot_w * 100 / tot_t)) if tot_t else 0
    print(f"OVERALL trials={tot_t} win={overall}% zero_win_sects={sorted(set(zero_sects))} zero_win_evaded_sects={sorted(set(zero_evaded_sects))}")
    print(f"QA_MONTECARLO book={book} PASS (FW baseline; win% is report data)")
    return 0


def main():
    ap = argparse.ArgumentParser(description="qa_montecarlo (Freeway Warrior)")
    _common.add_book_args(ap)
    ap.add_argument("--n", type=int, default=2000, help="sims per cell (default 2000)")
    args = ap.parse_args()
    book_dir = _common.resolve_book_dir(args, __file__)
    cfg = _common.load_qa_config(book_dir)
    book = cfg.get("book", "?")
    if not cfg.get("montecarlo_enabled", False):
        # Final series review: every book wires this gate in
        # book.json, so a missing/false enable is a config
        # error, not a skip (fail closed with usage exit 2).
        print(f"BOOK {book} MONTECARLO FAIL montecarlo_enabled unset/false (fail-closed)")
        sys.exit(2)
    sys.exit(_run_fw_montecarlo(book_dir, cfg, book, int(args.n)))


if __name__ == "__main__":
    main()
