#!/usr/bin/env python3
"""Stateful may-reach BFS over the Freeway Warrior ledger (per-book model).

Vendored for this repo and retargeted to the Freeway Warrior model.
The traversal discipline (may-reach widening, counts/section-numbers
only, strict mode via qa_config) follows the sibling qa_state_bfs
references in the sibling-series tools/qa/ directories (exact
paths held outside tracked files per the no-local-paths gate;
see decisions.log (v)); the state model, tunnel semantics and creation
presets here are Freeway-specific (ammo pouch / backpack / END /
skills), because the sibling models exclude END and weapons and track
a currency purse instead -- the opposite of the invariants asserted
below.  See book01/decisions.log (v) for the abstraction record.

SOUNDNESS (may-reach over-approximation): an "unreachable" or
"no-violation" finding must be trustworthy, so no modelling unknown
may kill a path.  Uncertain conditions branch both ways (three-valued
interval evaluation, censused as UNKNOWN_COND); uncertain effects are
censused (UNKNOWN_EFF) and widened; RNT picks are intervals 0..9;
combat outcomes branch existentially over the CRT gloss range for the
reachable ratio columns (win / dead, plus evaded / survived only when
the sect's own flags allow).  Skill levels are the independent
intervals (Book 1 [3,7]; a per-book qa_config range otherwise - Book 2
veteran entry is entered 0..12 plus the +4 allocation, i.e. [0,16];
the allocate sum constraint is dropped, a widening that only adds
branches).  ENDURANCE maximum is branched at the two
printed extremes 20 and 29 (intermediate maxima produce END values
inside the 29-branch envelope; the cap invariant is checked per
branch).  Medi-kit units are an interval at creation (Book 1 [3,12];
Book 2 veteran-aware [0,12] via qa_config), shifted
by gains/spends and saturated at 40 (above every threshold that reads
the counter, so saturation cannot change any gate outcome; the
the counter, so saturation cannot change any gate outcome; the
non-negative invariant is unaffected).  Backpack item identity is
not tracked (identity-blind): possession reads widen both ways
unless no items are held, give/take branch over both concrete
outcomes subject to the exact held-count interval, and the count
(hence backpack load and the all-or-nothing caps) stays exact;
the must/may fields are the constant widening (none/any).  All
merged entry intervals are then saturated to their full entry
ranges (END on a coarse grid, dead END to (-99,0], Medi-kit units
[0,40], ammunition to the per-kind caps, held items to
[0,10-meals], last-combat-loss [0,29]) so the fixpoint stabilises
immediately; saturation only widens.  What this gate cannot prove: exact
caps still evaluate exactly.  What this gate cannot prove: exact
ENDURANCE/CS values inside an interval, exact Medi-kit counts above
the saturation cap, and skill-allocation correlations (dropped on
purpose).  It proves the ledger invariants listed below on every
abstractly reachable section-entry state, which -- by the widening
above -- covers every concrete reachable state.

STATE KEY (section entry):
(sect, end_lo, end_hi, meals, drinks, med_lo, med_hi,
 ammo9_lo, ammo9_hi, ammo762_lo, ammo762_hi, ammo12g_lo, ammo12g_hi,
 pack_must, pack_may, items_lo, items_hi, close_mask,
 missile_mask, knife_mirror, last_loss_lo, last_loss_hi, fw_dead)
pack_must/pack_may are constant identity-blind widenings
(none/any) and items_lo/items_hi the exact-range held count.  Intra-section locals
(roll picks, skill-test totals, rounds choices, combat result) are
branch state during a section execution and never enter the key:
they are reset per section and read only inside the section that
writes them (censused forms; see decisions.log (v)).

TRANSITIONS: a small interpreter over the built section chunks
(choices, conditional groups, gathers/stitches, literal assignments,
roll_rnt picks as intervals) with the Phase 2 tunnels from
the book's rules.ink modelled once each (give/take pack, close and
missile weapons; counted gains; ammo give/shoot; meal/drink/medikit
offers wrapping the toolkit consequences exactly; refill at one
Medi-kit unit; skill-test totals by kind code, skills read-only).

INVARIANTS ASSERTED on every reachable section-entry state:
ammo pouch weighted total <= 40; backpack count <= 10; alive END in
1..end_max (fw_dead entry is itself a violation); every counter
non-negative (each ammo kind, meals, drinks <= 4, Medi-kit units);
close weapons <= 2 and missile weapons <= 3; Hunting Knife mirror
equals close-list membership.  temp_cs_mod == 0 at section entry is
proved statically (every sect that sets it also clears it in the
same sect, and no tunnel assigns it) and checked at runtime by
qa_ink_harness tracker observations; skills are never written by
tunnels or sections (static census, creation wizard exempt).

OUTPUT (counts and section numbers only): final line
QA_STATE_BFS book=NN PASS|FAIL ...  Strict (cfg state_bfs_strict or
--strict) exits 1 on any invariant violation, expansion-cap
exhaustion, unallowed graph-only/unreachable section, definite
dead-end outside the pinned terminals, or static-check failure.
Exit 2 on usage/env error (inherited from _common).  Stdlib only.
"""
import argparse
import collections
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import _common

DEFAULT_CAP = 4000000
MED_SAT = 40
END_MAX_PRESETS = (20, 29)
CS_LO, CS_HI = 10, 19

# Per-book creation model. The module globals below hold the Book 1
# creation model as defaults; _apply_book_model() retargets them
# (item LIST order from the book's rules.ink, skill interval and
# creation Medi-kit interval from qa_config) before any Branch is
# built. The CLI runs exactly one book per process, so mutating
# these globals in Model.__init__ is safe and keeps every internal
# consumer (Branch, atom intervals, tunnel modelling) unchanged.
# Book 1 has no qa_config overrides and its rules.ink LIST order
# matches the defaults, so Book 1 behaviour is identical.
DEFAULT_SKILL_RANGE = (3, 7)
DEFAULT_CREATION_MED = (3, 12)
DEFAULT_PACK_ITEMS = ["SolarTorch", "HEGrenade", "Binoculars", "Compass",
                      "CBRadio", "SignalFlare", "FlexibleSaw", "GeigerCounter",
                      "Rope", "Telescope"]
DEFAULT_CLOSE_ITEMS = ["HuntingKnife", "Machete"]
DEFAULT_MISSILE_ITEMS = ["Pistol", "MachinePistol", "Shotgun", "Rifle"]

SKILL_LO, SKILL_HI = DEFAULT_SKILL_RANGE
CREATION_MED = DEFAULT_CREATION_MED
PACK_ITEMS = list(DEFAULT_PACK_ITEMS)
PACK_CODE = {name: i + 1 for i, name in enumerate(PACK_ITEMS)}
CLOSE_ITEMS = list(DEFAULT_CLOSE_ITEMS)
MISSILE_ITEMS = list(DEFAULT_MISSILE_ITEMS)
# Pack codes whose give/take carries the flat Stealth penalty
# (Book 2 code 14 Leviathan Missile). Per-book via qa_config
# state_bfs_stealth_pack_codes; empty unless a book opts in, so
# Books 1 and 3 (no such leg in their rules.ink) are unpenalised.
STEALTH_PACK_CODES = ()


def _pack_all_mask():
    return (1 << len(PACK_ITEMS)) - 1


def _apply_book_model(book_dir, cfg):
    """Retarget the module globals above for one book (see notes).

    Item LISTs are derived from the LIST BackpackItems /
    CloseWeapons / MissileWeapons lines in the book's rules.ink
    (codes are 1-based LIST positions, as in those tunnels);
    explicit state_bfs_pack_items / state_bfs_close_items /
    state_bfs_missile_items qa_config lists, when present, win
    over the rules-derived order. Skill and creation Medi-kit
    intervals come from state_bfs_skill_lo/hi and
    state_bfs_creation_med when present. Returns the applied
    parameters (stored on the Model for auditability).
    """
    global PACK_ITEMS, PACK_CODE, CLOSE_ITEMS, MISSILE_ITEMS
    global SKILL_LO, SKILL_HI, CREATION_MED, STEALTH_PACK_CODES
    PACK_ITEMS = list(DEFAULT_PACK_ITEMS)
    CLOSE_ITEMS = list(DEFAULT_CLOSE_ITEMS)
    MISSILE_ITEMS = list(DEFAULT_MISSILE_ITEMS)
    SKILL_LO, SKILL_HI = DEFAULT_SKILL_RANGE
    CREATION_MED = DEFAULT_CREATION_MED
    STEALTH_PACK_CODES = ()
    rules = ""
    try:
        rules = (pathlib.Path(book_dir) / "rules.ink").read_text(
            encoding="utf-8", errors="replace")
    except Exception:
        rules = ""
    derived = {}
    for m in re.finditer(
            r"(?m)^LIST\s+(BackpackItems|CloseWeapons|MissileWeapons)"
            r"\s*=\s*([^\r\n]+)$", rules):
        body = m.group(2).split("//", 1)[0]
        names = [n.strip() for n in body.split(",")
                 if re.fullmatch(r"[A-Za-z_]\w*", n.strip())]
        if names:
            derived[m.group(1)] = names
    if derived.get("BackpackItems"):
        PACK_ITEMS = derived["BackpackItems"]
    if derived.get("CloseWeapons"):
        CLOSE_ITEMS = derived["CloseWeapons"]
    if derived.get("MissileWeapons"):
        MISSILE_ITEMS = derived["MissileWeapons"]
    if cfg.get("state_bfs_pack_items"):
        PACK_ITEMS = list(cfg["state_bfs_pack_items"])
    if cfg.get("state_bfs_close_items"):
        CLOSE_ITEMS = list(cfg["state_bfs_close_items"])
    if cfg.get("state_bfs_missile_items"):
        MISSILE_ITEMS = list(cfg["state_bfs_missile_items"])
    PACK_CODE = {name: i + 1 for i, name in enumerate(PACK_ITEMS)}
    try:
        lo = int(cfg.get("state_bfs_skill_lo", SKILL_LO))
        hi = int(cfg.get("state_bfs_skill_hi", SKILL_HI))
        if lo <= hi:
            SKILL_LO, SKILL_HI = lo, hi
    except (TypeError, ValueError):
        pass
    med = cfg.get("state_bfs_creation_med")
    if isinstance(med, (list, tuple)) and len(med) == 2:
        try:
            mlo, mhi = int(med[0]), int(med[1])
            if mlo <= mhi:
                CREATION_MED = (mlo, mhi)
        except (TypeError, ValueError):
            pass
    spc = cfg.get("state_bfs_stealth_pack_codes")
    if isinstance(spc, (list, tuple)):
        try:
            STEALTH_PACK_CODES = tuple(int(c) for c in spc)
        except (TypeError, ValueError):
            STEALTH_PACK_CODES = ()
    return {"pack_items": list(PACK_ITEMS),
            "close_items": list(CLOSE_ITEMS),
            "missile_items": list(MISSILE_ITEMS),
            "skill_range": (SKILL_LO, SKILL_HI),
            "creation_med": CREATION_MED,
            "stealth_pack_codes": STEALTH_PACK_CODES}
SKILL_VARS = ("fw_driving", "fw_shooting", "fw_fieldcraft",
              "fw_stealth", "fw_perception")

_strip = _common.strip_ink_comment


def _popcount(x):
    return bin(x).count("1")


def _split_args(text):
    """Split a call arg list on top-level commas (string aware)."""
    args, cur, depth, instr = [], "", 0, False
    for ch in text or "":
        if instr:
            cur += ch
            if ch == '"':
                instr = False
        elif ch == '"':
            instr = True
            cur += ch
        elif ch == "(":
            depth += 1
            cur += ch
        elif ch == ")":
            depth -= 1
            cur += ch
        elif ch == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        args.append(cur.strip())
    return args


def _lit_int(text):
    if text is None:
        return None
    text = text.strip()
    return int(text) if re.fullmatch(r"-?\d+", text) else None


# ---------------- condition / expression AST ----------------

_TOKEN_RE = re.compile(r'''
    (?P<str>"[^"]*")
  | (?P<num>\d+)
  | (?P<ident>[A-Za-z_]\w*)
  | (?P<op><=|>=|==|!=|<|>|\+|-|\*|/|\(|\)|\?|,)
''', re.X)


def _tokenize(text):
    toks, i = [], 0
    while i < len(text):
        if text[i].isspace():
            i += 1
            continue
        m = _TOKEN_RE.match(text, i)
        if not m:
            raise ValueError("bad token")
        toks.append(m.group(0))
        i = m.end()
    return toks


class _CondParser:
    def __init__(self, toks):
        self.toks = toks
        self.i = 0

    def peek(self):
        return self.toks[self.i] if self.i < len(self.toks) else None

    def next(self):
        t = self.peek()
        self.i += 1
        return t

    def parse(self):
        node = self.p_or()
        return node

    def p_or(self):
        node = self.p_and()
        while self.peek() == "or":
            self.next()
            node = ("or", node, self.p_and())
        return node

    def p_and(self):
        node = self.p_not()
        while self.peek() == "and":
            self.next()
            node = ("and", node, self.p_not())
        return node

    def p_not(self):
        if self.peek() == "not":
            self.next()
            return ("not", self.p_not())
        return self.p_cmp()

    def p_cmp(self):
        left = self.p_expr()
        if self.peek() in ("<=", ">=", "==", "!=", "<", ">"):
            op = self.next()
            return ("cmp", op, left, self.p_expr())
        return ("truthy", left)

    def p_expr(self):
        node = self.p_term()
        while self.peek() in ("+", "-"):
            op = self.next()
            node = ("bin", op, node, self.p_term())
        return node

    def p_term(self):
        node = self.p_unary()
        while self.peek() in ("*", "/"):
            op = self.next()
            node = ("bin", op, node, self.p_unary())
        return node

    def p_unary(self):
        if self.peek() == "-":
            self.next()
            return ("neg", self.p_unary())
        return self.p_atom()

    def p_atom(self):
        t = self.next()
        if t is None:
            raise ValueError("eof")
        if t == "(":
            node = self.p_or()
            if self.next() != ")":
                raise ValueError("paren")
            return node
        if t.startswith('"'):
            return ("str", t[1:-1])
        if t.isdigit():
            return ("num", int(t))
        if t == "true":
            return ("num", 1)
        if t == "false":
            return ("num", 0)
        # identifier, optional call args, optional ? Item
        if self.peek() == "(":
            self.next()
            args = []
            if self.peek() != ")":
                args.append(self.p_or())
                while self.peek() == ",":
                    self.next()
                    args.append(self.p_or())
            if self.next() != ")":
                raise ValueError("call paren")
            node = ("call", t, args)
        else:
            node = ("var", t)
        if self.peek() == "?":
            self.next()
            item = self.next()
            node = ("listq", node, item)
        return node


def _parse_cond(text):
    try:
        return _CondParser(_tokenize(text)).parse()
    except Exception:
        return ("unknown_cond", text)


def _parse_expr(text):
    try:
        p = _CondParser(_tokenize(text))
        return p.p_expr()
    except Exception:
        return ("unknown_expr", text)


# ---------------- section program parsing ----------------

_DIVERT_RE = re.compile(
    r"^([A-Za-z_]\w*(?:\.\w+)?)\s*(?:\((.*)\))?\s*(->)?$", re.S)
_ASSIGN_RE = re.compile(r"^(?:temp\s+)?([A-Za-z_]\w*)\s*(\+=|-=|=)\s*(.+)$")
_HEADER_RE = re.compile(r"^===+\s*(\w+)\s*===+$")
_GATHER_RE = re.compile(r"^-\s*\((\w+)\)\s*$")
_CHOICE_RE = re.compile(r"^\+(?:\s*\{([^{}]*)\})?\s*(.*)$")
_SECT_RE = re.compile(r"^sect(\d+)$")


class _SectParser:
    def __init__(self, sid, raw_lines, unknown_lines):
        self.sid = sid
        self.lines = []
        for raw in raw_lines:
            text = _strip(raw).rstrip()
            if not text.strip():
                continue
            indent = len(text) - len(text.lstrip(" "))
            self.lines.append((indent, text.strip()))
        self.pos = 0
        self.unknown_lines = unknown_lines

    def cur(self):
        return self.lines[self.pos] if self.pos < len(self.lines) else None

    def parse(self):
        nodes = self.parse_nodes(stop_indent=-1)
        labels = {}
        for idx, node in enumerate(nodes):
            if node[0] == "label" and node[1] is not None \
                    and node[1] not in labels:
                labels[node[1]] = idx
        return nodes, labels

    def parse_nodes(self, stop_indent, brace_indent=None):
        nodes = []
        while True:
            item = self.cur()
            if item is None:
                break
            indent, s = item
            if brace_indent is not None and indent == brace_indent \
                    and s == "}":
                self.pos += 1
                break
            if stop_indent >= 0 and indent <= stop_indent:
                break
            if s.startswith('{"') or s.startswith("#"):
                self.pos += 1
                continue
            m = _HEADER_RE.match(s)
            if m:
                nodes.append(("label", m.group(1)))
                self.pos += 1
                continue
            m = _GATHER_RE.match(s)
            if m:
                nodes.append(("label", m.group(1)))
                self.pos += 1
                continue
            if s == "-":
                nodes.append(("label", None))
                self.pos += 1
                continue
            if s.startswith("+") and (len(s) == 1 or s[1] in " {"):
                nodes.append(self.parse_menu(indent))
                continue
            if s == "{" or (s.startswith("{") and s.endswith(":")
                             and not s.startswith('{"')):
                nodes.append(self.parse_block(indent))
                continue
            if s.startswith("->"):
                nodes.append(self.parse_divert(s))
                self.pos += 1
                continue
            if s.startswith("~"):
                nodes.append(self.parse_assign(s[1:].strip()))
                self.pos += 1
                continue
            if s.startswith(("~", "->")):
                self.unknown_lines.add(self.sid)
                self.pos += 1
                continue
            # prose line: no state effect
            self.pos += 1
        return nodes

    def parse_menu(self, menu_indent):
        choices = []
        while True:
            item = self.cur()
            if item is None:
                break
            indent, s = item
            if indent != menu_indent or not s.startswith("+"):
                break
            self.pos += 1
            m = _CHOICE_RE.match(s)
            cond_text = m.group(1) if m else None
            rest = m.group(2) if m else ""
            cond = _parse_cond(cond_text) if cond_text else None
            body = []
            dm = re.search(r"->\s*([A-Za-z_]\w*(?:\.\w+)?"
                           r"(?:\s*\((?:[^()]|\([^()]*\))*\))?)\s*(->)?\s*$",
                           rest)
            if dm:
                body.append(self._divert_node(dm.group(1), dm.group(2),
                                              bool(dm.group(2))))
            body.extend(self.parse_nodes(stop_indent=menu_indent))
            choices.append((cond, body))
        return ("choices", choices)

    def parse_block(self, opener_indent):
        opener = self.cur()[1]
        self.pos += 1
        first_cond = None
        if opener != "{":
            first_cond = opener[1:-1].strip()
        groups = []
        cond_text = first_cond
        while True:
            if cond_text is not None:
                groups.append((_parse_cond(cond_text),
                               self.parse_nodes(stop_indent=opener_indent,
                                                brace_indent=opener_indent)))
                cond_text = None
            item = self.cur()
            if item is None:
                break
            indent, s = item
            if indent == opener_indent and s == "}":
                self.pos += 1
                break
            if indent == opener_indent and s.startswith("- ") \
                    and s.rstrip().endswith(":"):
                self.pos += 1
                head = s[1:].strip()[:-1].strip()
                if head == "else":
                    groups.append((None,
                                   self.parse_nodes(
                                       stop_indent=opener_indent,
                                       brace_indent=opener_indent)))
                else:
                    cond_text = head
                    continue
                # after an else body, expect the closing brace
                item = self.cur()
                if item is not None and item[0] == opener_indent \
                        and item[1] == "}":
                    self.pos += 1
                break
            break
        return ("block", groups)

    def _divert_node(self, token, _unused, is_return):
        token = token.strip()
        m = re.match(r"^([A-Za-z_]\w*(?:\.\w+)?)\s*(?:\((.*)\))?$",
                     token, re.S)
        name, args = (m.group(1), m.group(2)) if m else (token, None)
        if is_return:
            if name == "combat":
                return ("combat", args or "")
            return ("tunnel", name, args)
        return ("divert", name, args)

    def parse_divert(self, s):
        rest = s[2:].strip()
        m = _DIVERT_RE.match(rest)
        if not m:
            self.unknown_lines.add(self.sid)
            return ("unknown_line", rest)
        name, args, ret = m.group(1), m.group(2), m.group(3)
        if ret:
            if name == "combat":
                return ("combat", args or "")
            return ("tunnel", name, args)
        return ("divert", name, args)

    def parse_assign(self, s):
        m = _ASSIGN_RE.match(s)
        if m:
            return ("assign", m.group(1), m.group(2), m.group(3).strip())
        m = re.match(r"^([A-Za-z_]\w*)\s*\((.*)\)$", s, re.S)
        if m:
            return ("funcall", m.group(1), m.group(2))
        self.unknown_lines.add(self.sid)
        return ("unknown_line", s)


# ---------------- branch state ----------------

class Branch:
    __slots__ = ("end_lo", "end_hi", "end_max", "meals", "drinks",
                 "med_lo", "med_hi", "a9_lo", "a9_hi", "a7_lo", "a7_hi",
                 "a12_lo", "a12_hi", "pack_must", "pack_may", "items_lo",
                 "items_hi", "close_mask", "missile_mask", "knife",
                 "last_lo", "last_hi", "fw_dead", "loc", "jumps")

    def __init__(self):
        self.end_lo = self.end_hi = 20
        self.end_max = 29
        self.meals = self.drinks = 0
        self.med_lo, self.med_hi = CREATION_MED
        self.a9_lo = self.a9_hi = self.a7_lo = self.a7_hi = 0
        self.a12_lo = self.a12_hi = 0
        self.pack_must = 0
        self.pack_may = _pack_all_mask()
        self.items_lo = self.items_hi = 0
        self.close_mask = self.missile_mask = 0
        self.knife = 0
        self.last_lo = self.last_hi = 0
        self.fw_dead = 0
        self.loc = {}
        self.jumps = 0

    def copy(self):
        b = Branch.__new__(Branch)
        for f in Branch.__slots__:
            if f == "loc":
                b.loc = dict(self.loc)
            else:
                setattr(b, f, getattr(self, f))
        return b

    def pack_count_interval(self):
        return (self.items_lo + self.meals, self.items_hi + self.meals)

    def close_count(self):
        return _popcount(self.close_mask)

    def missile_count(self):
        return _popcount(self.missile_mask)

    def weighted_lo(self):
        return self.a9_lo + 2 * self.a7_lo + 4 * self.a12_lo

    def weighted_hi(self):
        return self.a9_hi + 2 * self.a7_hi + 4 * self.a12_hi

    def ammo_iv(self, kind):
        return {1: (self.a9_lo, self.a9_hi), 2: (self.a9_lo, self.a9_hi),
                3: (self.a12_lo, self.a12_hi),
                4: (self.a7_lo, self.a7_hi)}[kind]

    def can_fire_iv(self, kind):
        if not (self.missile_mask & (1 << (kind - 1))):
            return (False, True)
        cost = 6 if kind == 2 else 1
        lo, hi = self.ammo_iv(kind)
        if hi < cost:
            return (False, True)
        if lo >= cost:
            return (True, False)
        return (True, True)

    def eff_stealth(self):
        lo, hi = self.loc.get("fw_stealth", (SKILL_LO, SKILL_HI))
        plo, phi = self.pack_count_interval()
        def pen(load):
            return 3 if load >= 10 else 2 if load > 6 else 1 if load > 3 else 0
        lpen_lo, lpen_hi = pen(plo), pen(phi)
        mpen = max(0, self.missile_count() - 1)
        elo, ehi = self.loc.get("fw_stealth_extra_penalty", (0, 0))
        return (lo - lpen_hi - mpen - ehi, hi - lpen_lo - mpen - elo)

    def can_fire(self, kind):
        ct, cf = self.can_fire_iv(kind)
        return ct and not cf

    def to_entry(self, sect):
        return (sect, self.end_lo, self.end_hi, self.meals, self.drinks,
                self.med_lo, self.med_hi, self.a9_lo, self.a9_hi,
                self.a7_lo, self.a7_hi, self.a12_lo, self.a12_hi,
                self.pack_must, self.pack_may, self.items_lo,
                self.items_hi, self.close_mask, self.missile_mask,
                self.knife, self.last_lo, self.last_hi, self.fw_dead)

    @staticmethod
    def from_entry(state):
        b = Branch()
        (_s, b.end_lo, b.end_hi, b.meals, b.drinks, b.med_lo, b.med_hi,
         b.a9_lo, b.a9_hi, b.a7_lo, b.a7_hi, b.a12_lo, b.a12_hi,
         b.pack_must, b.pack_may, b.items_lo, b.items_hi, b.close_mask,
         b.missile_mask, b.knife, b.last_lo, b.last_hi, b.fw_dead) = state
        b.end_max = 29
        b.loc = {v: (SKILL_LO, SKILL_HI) for v in SKILL_VARS}
        b.loc["fw_p2_rounds"] = (0, 0)
        b.loc["fw_skill_test_total"] = (0, 0)
        b.loc["fw_skill_test_pick"] = (0, 0)
        b.loc["temp_cs_mod"] = (0, 0)
        b.loc["temp_cs_mod_rounds"] = (0, 0)
        b.loc["temp_cs_mod_start_round"] = (0, 0)
        b.loc["fw_combat_ignore_rounds"] = (0, 0)
        b.loc["fw_combat_ignore_enemy_rounds"] = (0, 0)
        b.loc["fw_stealth_extra_penalty"] = (0, 0)
        b.loc["combat_round_limit"] = (0, 0)
        b.loc["combat_win_at_limit"] = (0, 0)
        b.loc["combat_ignore_first"] = (0, 0)
        b.loc["fw_combat_evasion_last_round"] = (0, 0)
        b.loc["fw_ignore_end_loss"] = (0, 0)
        b.loc["combat_rounds"] = (0, 0)
        b.loc["fw_combat_first_gloss"] = (0, 0)
        b.loc["fw_combat_first_eloss"] = (0, 0)
        b.loc["fw_rounds_total"] = (0, 0)
        b.loc["fw_weapon_delay_rounds"] = (0, 0)
        b.loc["fw_combat_ignore_if_player_outdamaged"] = (0, 0)
        b.loc["combat_result"] = ""
        return b


def _project(state, future_mask):
    return state


# ---------------- expression / condition evaluation ----------------

class Model:
    def __init__(self, book_dir, cfg):
        self.book_dir = book_dir
        self.cfg = cfg
        self.book_model = _apply_book_model(book_dir, cfg)
        self.unknown_cond = set()
        self.unknown_eff = set()
        self.unknown_target = set()
        self.unknown_lines = set()
        self.crt_fw = self._load_crt(cfg)
        self.crt_enemy = self._load_crt(cfg, "crt_enemy_loss")
        self.knots, self.order = _common.load_knots(book_dir)
        self.programs = {}
        self.labels = {}
        for sid in self.order:
            prog, labels = _SectParser(sid, self.knots[sid],
                                       self.unknown_lines).parse()
            self.programs[sid] = prog
            self.labels[sid] = labels
        self.terminals = set(cfg.get("expected_terminals") or [])
        self.future_mask = self._future_masks()

    def _load_crt(self, cfg, anchor="crt_fw_loss"):
        rel = cfg.get("crt_path", "../engine/crt.ink")
        path = (self.book_dir / rel).resolve()
        if not path.exists():
            path = (self.book_dir.parent / "engine" / "crt.ink")
        tbl = [[0] * 10 for _ in range(13)]
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            part = text.split(anchor, 1)[1].split("=== function", 1)[0]
            rnt = None
            for ln in part.splitlines():
                m = re.search(r"-\s*rnt\s*==\s*(\d+)", ln)
                if m:
                    rnt = int(m.group(1))
                    continue
                m = re.search(r"-\s*col\s*==\s*(\d+):\s*~ v = (\d+)", ln)
                if m and rnt is not None:
                    tbl[int(m.group(1))][rnt] = int(m.group(2))
        except Exception:
            pass
        return tbl

    @staticmethod
    def _ratio_col(ratio):
        bands = [(None, -11, 0), (-10, -9, 1), (-8, -7, 2), (-6, -5, 3),
                 (-4, -3, 4), (-2, -1, 5), (0, 0, 6), (1, 2, 7),
                 (3, 4, 8), (5, 6, 9), (7, 8, 10), (9, 10, 11),
                 (11, None, 12)]
        for lo, hi, col in bands:
            if (lo is None or ratio >= lo) and (hi is None or ratio <= hi):
                return col
        return 6

    def _future_masks(self):
        # Items touched per sect (identity reads/gives/takes), then the
        # reverse-graph closure of everything still touchable onward.
        touch = {}
        edges = {}
        for sid in self.order:
            text = "\n".join(_strip(l) for l in self.knots[sid])
            bits = 0
            for m in re.finditer(r"backpack_items \? (\w+)", text):
                if m.group(1) in PACK_CODE:
                    bits |= 1 << (PACK_CODE[m.group(1)] - 1)
            for code in re.findall(r"fw_(?:give|take)_pack\((\d+)\)", text):
                bits |= 1 << (int(code) - 1)
            if "fw_take_all_pack" in text:
                bits |= (1 << len(PACK_ITEMS)) - 1
            touch[sid] = bits
            edges[sid] = {int(n) for n in _common.DIVERT_RE.findall(text)}
        future = dict(touch)
        changed = True
        while changed:
            changed = False
            for sid in self.order:
                acc = future[sid]
                for tgt in edges[sid]:
                    if tgt in future:
                        acc |= future[tgt]
                if acc != future[sid]:
                    future[sid] = acc
                    changed = True
        return future

    # ----- interval atom resolution -----
    def atom_interval(self, node, b):
        kind = node[0]
        if kind == "num":
            return (node[1], node[1])
        if kind == "str":
            return ("str", node[1])
        if kind == "var":
            name = node[1]
            if name == "fw_end":
                return (b.end_lo, b.end_hi)
            if name == "fw_end_max":
                return (20, 29)
            if name == "fw_cs":
                return (CS_LO, CS_HI)
            if name == "fw_last_combat_loss":
                return (b.last_lo, b.last_hi)
            if name == "fw_dead":
                return (b.fw_dead, b.fw_dead)
            if name == "meals":
                return (b.meals, b.meals)
            if name == "water_drinks":
                return (b.drinks, b.drinks)
            if name == "medikit_units":
                return (b.med_lo, b.med_hi)
            if name == "ammo_9mm":
                return (b.a9_lo, b.a9_hi)
            if name == "ammo_762":
                return (b.a7_lo, b.a7_hi)
            if name == "ammo_12g":
                return (b.a12_lo, b.a12_hi)
            if name == "combat_result":
                return ("str", b.loc.get("combat_result", ""))
            if name in b.loc and isinstance(b.loc[name], tuple):
                return b.loc[name]
            self.unknown_cond.add("var:" + name)
            return None
        if kind == "call":
            return self._call_interval(node[1], node[2], b)
        if kind == "listq":
            return self._listq_interval(node, b)
        if kind == "neg":
            v = self.atom_interval(node[1], b)
            if v is None or v[0] == "str":
                return v
            return (-v[1], -v[0])
        if kind == "bin":
            op = node[1]
            x = self.atom_interval(node[2], b)
            y = self.atom_interval(node[3], b)
            if x is None or y is None or x[0] == "str" or y[0] == "str":
                return None
            if op == "+":
                return (x[0] + y[0], x[1] + y[1])
            if op == "-":
                return (x[0] - y[1], x[1] - y[0])
            if op == "*":
                prods = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
                return (min(prods), max(prods))
            if op == "/":
                if y[0] <= 0 <= y[1]:
                    return None
                vals = [int(p / q) for p in x for q in y if q]
                if not vals:
                    return None
                return (min(vals), max(vals))
            return None
        if kind in ("cmp", "and", "or", "not", "truthy"):
            ct, _cf = self.eval_cond_node(node, b)
            return (1, 1) if ct and not _cf else (0, 0) if _cf \
                and not ct else (0, 1)
        if kind == "unknown_cond":
            self.unknown_cond.add("condparse:" + node[1][:40])
            return None
        if kind == "unknown_expr":
            self.unknown_eff.add("exprparse:" + node[1][:40])
            return None
        return None

    def _listq_interval(self, node, b):
        # ('listq', ('var', listname), item)
        inner, item = node[1], node[2]
        if inner[0] != "var":
            self.unknown_cond.add("listq:inner")
            return None
        lname = inner[1]
        if lname == "backpack_items":
            if item in PACK_CODE:
                return (0, 0) if b.items_hi == 0 else (0, 1)
            return (0, 0)
        if lname == "close_weapons":
            if item in CLOSE_ITEMS:
                v = 1 if b.close_mask & (1 << CLOSE_ITEMS.index(item)) else 0
                return (v, v)
            return (0, 0)
        if lname == "missile_weapons":
            if item in MISSILE_ITEMS:
                v = 1 if b.missile_mask & (1 << MISSILE_ITEMS.index(item)) else 0
                return (v, v)
            return (0, 0)
        self.unknown_cond.add("listq:" + lname)
        return None

    _cur_future_mask = (1 << 10) - 1

    def _call_interval(self, name, args, b):
        def arg_int(i):
            if i >= len(args):
                return None
            v = self.atom_interval(args[i], b)
            if v is None or v[0] == "str" or v[0] != v[1]:
                return None
            return v[0]
        if name == "fw_stealth_eff":
            return b.eff_stealth()
        if name == "roll_rnt":
            return (0, 9)
        if name == "backpack_count":
            return b.pack_count_interval()
        if name == "close_weapon_count":
            return (b.close_count(), b.close_count())
        if name == "missile_weapon_count":
            return (b.missile_count(), b.missile_count())
        if name == "ammo_pouch_weighted":
            return (b.weighted_lo(), b.weighted_hi())
        if name == "can_fire":
            k = arg_int(0)
            if k is None:
                return (0, 1)
            ct, cf = b.can_fire_iv(k)
            return (1, 1) if ct and not cf else (0, 0) if cf and not ct else (0, 1)
        if name == "has_missile_weapon":
            k = arg_int(0)
            v = 1 if k is not None and b.missile_mask & (1 << (k - 1)) else 0
            return (v, v)
        if name == "LIST_COUNT":
            if args and args[0][0] == "var":
                ln = args[0][1]
                if ln == "backpack_items":
                    return (b.items_lo, b.items_hi)
                if ln == "close_weapons":
                    return (b.close_count(), b.close_count())
                if ln == "missile_weapons":
                    return (b.missile_count(), b.missile_count())
                if ln == "standard_kit":
                    return (1, 1)
            self.unknown_cond.add("call:LIST_COUNT")
            return None
        if name in ("can_add_9mm", "can_add_762", "can_add_12g"):
            n = arg_int(0)
            if n is None:
                return (0, 1)
            w = {"can_add_9mm": 1, "can_add_762": 2,
                 "can_add_12g": 4}[name]
            if b.weighted_hi() + w * n <= 40:
                return (1, 1)
            if b.weighted_lo() + w * n > 40:
                return (0, 0)
            return (0, 1)
        self.unknown_cond.add("call:" + name)
        return None

    def eval_cond_node(self, node, b):
        """Return (can_true, can_false) three-valued over intervals."""
        kind = node[0]
        if kind == "or":
            at, af = self.eval_cond_node(node[1], b)
            bt, bf = self.eval_cond_node(node[2], b)
            return (at or bt, af and bf)
        if kind == "and":
            at, af = self.eval_cond_node(node[1], b)
            bt, bf = self.eval_cond_node(node[2], b)
            return (at and bt, af or bf)
        if kind == "not":
            ct, cf = self.eval_cond_node(node[1], b)
            return (cf, ct)
        if kind == "truthy":
            v = self.atom_interval(node[1], b)
            if v is None:
                return (True, True)
            if v[0] == "str":
                return (True, True) if v[1] else (False, True)
            can_t = v[1] != 0
            can_f = v[0] <= 0 <= v[1]
            return (can_t, can_f)
        if kind == "cmp":
            op = node[1]
            x = self.atom_interval(node[2], b)
            y = self.atom_interval(node[3], b)
            if x is None or y is None:
                return (True, True)
            if x[0] == "str" or y[0] == "str":
                eq = (x == y)
                if op == "==":
                    return (eq, not eq) if not isinstance(x, tuple) \
                        or not isinstance(y, tuple) else \
                        (x[1] == y[1], x[1] != y[1])
                if op == "!=":
                    return (x[1] != y[1], x[1] == y[1])
                return (True, True)
            xl, xh, yl, yh = x[0], x[1], y[0], y[1]
            if op == "<":
                return (xl < yh, xh >= yl)
            if op == "<=":
                return (xl <= yh, xh > yl)
            if op == ">":
                return (xh > yl, xl <= yh)
            if op == ">=":
                return (xh >= yl, xl < yh)
            if op == "==":
                overlap = not (xh < yl or yh < xl)
                exact = xl == xh == yl == yh
                return (overlap, not exact)
            if op == "!=":
                exact = xl == xh == yl == yh
                overlap = not (xh < yl or yh < xl)
                return (not exact, overlap)
            return (True, True)
        if kind == "unknown_cond":
            self.unknown_cond.add("cond:" + str(node[1])[:40])
            return (True, True)
        # a bare expression node used as a condition
        v = self.atom_interval(node, b)
        if v is None:
            return (True, True)
        if v[0] == "str":
            return (True, True) if v[1] else (False, True)
        return (v[1] != 0, v[0] <= 0 <= v[1])

    def narrow(self, b, node, truth):
        """Interval-narrow simple var-vs-constant comparisons."""
        b = b.copy()
        if node[0] == "not":
            return self.narrow(b, node[1], not truth)
        if node[0] == "truthy":
            return b
        if node[0] != "cmp":
            return b
        op, x, y = node[1], node[2], node[3]
        if x[0] != "var":
            if y[0] == "var":
                flip = {"<": ">", "<=": ">=", ">": "<", ">=": "<=",
                        "==": "==", "!=": "!="}
                return self.narrow(b, ("cmp", flip[op], y, x), truth)
            return b
        name = x[1]
        # current interval of the var
        cur = None
        setter = None
        if name == "fw_end":
            cur = (b.end_lo, b.end_hi)
            setter = lambda v: setattr(b, "end_lo", v[0]) or \
                setattr(b, "end_hi", v[1])
        elif name == "fw_last_combat_loss":
            cur = (b.last_lo, b.last_hi)
            setter = lambda v: setattr(b, "last_lo", v[0]) or \
                setattr(b, "last_hi", v[1])
        elif name == "medikit_units":
            cur = (b.med_lo, b.med_hi)
            setter = lambda v: setattr(b, "med_lo", v[0]) or \
                setattr(b, "med_hi", v[1])
        elif name in b.loc and isinstance(b.loc[name], tuple):
            cur = b.loc[name]
            setter = lambda v, n=name: b.loc.__setitem__(n, v)
        elif name == "meals":
            cur = (b.meals, b.meals)
        elif name == "water_drinks":
            cur = (b.drinks, b.drinks)
        if cur is None or setter is None:
            return b
        other = self.atom_interval(y, b)
        if other is None or other[0] == "str":
            return b
        lo, hi = cur
        ol, oh = other
        neg = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!="}
        eff_op = op if truth else neg.get(op)
        if eff_op is None:
            return b
        if eff_op == "<=":
            hi = min(hi, oh)
        elif eff_op == "<":
            hi = min(hi, oh - 1)
        elif eff_op == ">=":
            lo = max(lo, ol)
        elif eff_op == ">":
            lo = max(lo, ol + 1)
        elif eff_op == "==":
            lo, hi = max(lo, ol), min(hi, oh)
        if lo > hi:
            lo, hi = cur  # inconsistent narrowing: keep (widening only)
        setter((lo, hi))
        return b

    # ----- END loss/gain helpers -----
    def _end_delta_outcomes(self, b, dlo, dhi, mode):
        """Apply END interval delta. mode 'continue': split at zero
        into two fall branches. mode 'offer': the <=0 part exits as a
        dead terminal (offer tunnels divert on fw_dead themselves)."""
        lo, hi = b.end_lo + dlo, b.end_hi + dhi
        if hi <= 0:
            b.end_lo, b.end_hi = lo, hi
            if mode == "offer":
                return [("dead", None, b)]
            return [("fall", None, b)]
        if lo <= 0:
            alive = b.copy()
            alive.end_lo, alive.end_hi = 1, hi
            b.end_lo, b.end_hi = lo, 0
            if mode == "offer":
                return [("dead", None, b), ("fall", None, alive)]
            return [("fall", None, b), ("fall", None, alive)]
        b.end_lo, b.end_hi = lo, hi
        return [("fall", None, b)]

    # ----- tunnel model -----
    def _ammo_charge_outcomes(self, b, kind, total, refusal_zero=False):
        if not (b.missile_mask & (1 << (kind - 1))):
            if refusal_zero:
                b.loc["fw_p2_rounds"] = (0, 0)
            return [("fall", None, b)]
        lo, hi = b.ammo_iv(kind)
        outs = []
        def set_iv(bb, iv):
            if kind in (1, 2):
                bb.a9_lo, bb.a9_hi = iv
            elif kind == 3:
                bb.a12_lo, bb.a12_hi = iv
            else:
                bb.a7_lo, bb.a7_hi = iv
        if hi >= total:
            bb = b.copy()
            set_iv(bb, (0, hi - total) if lo < total else (lo - total, hi - total))
            outs.append(("fall", None, bb))
        if lo < total:
            bb = b.copy()
            set_iv(bb, (lo, min(hi, total - 1)))
            if refusal_zero:
                # fw_shoot_n refusal sets fw_p2_rounds = 0 in Ink;
                # the caller's rounds-threshold branch must see 0.
                bb.loc["fw_p2_rounds"] = (0, 0)
            outs.append(("fall", None, bb))
        return outs or [('fall', None, b)]

    def _tunnel_outcomes(self, name, args_text, b):
        args = _split_args(args_text or "")
        lits = [_lit_int(a) for a in args]

        def arg_or_var(i, default=None):
            if lits[i] is not None:
                return lits[i]
            v = self.atom_interval(("var", args[i]), b) \
                if i < len(args) else None
            return v

        fall = [("fall", None, b)]
        if name == "fw_give_pack" and lits[0] is not None:
            outs = [("fall", None, b.copy())]
            if b.items_lo + b.meals < 10:
                bb = b.copy()
                top = min(b.items_hi, 9 - b.meals)
                bb.items_lo, bb.items_hi = b.items_lo + 1, top + 1
                if lits[0] in STEALTH_PACK_CODES:
                    bb.loc["fw_stealth_extra_penalty"] = (2, 2)
                outs.append(("fall", None, bb))
            return outs
        if name == "fw_give_leviathan":
            outs = [("fall", None, b.copy())]
            if b.items_lo + b.meals < 10:
                bb = b.copy()
                top = min(b.items_hi, 9 - b.meals)
                bb.items_lo, bb.items_hi = b.items_lo + 1, top + 1
                bb.loc["fw_stealth_extra_penalty"] = (2, 2)
                outs.append(("fall", None, bb))
            return outs
        if name == "fw_drop_leviathan":
            outs = [("fall", None, b.copy())]
            if b.items_hi >= 1:
                bb = b.copy()
                bb.items_lo, bb.items_hi = max(b.items_lo, 1) - 1, b.items_hi - 1
                bb.loc["fw_stealth_extra_penalty"] = (0, 0)
                outs.append(("fall", None, bb))
            return outs
        if name == "fw_take_pack" and lits[0] is not None:
            outs = [("fall", None, b.copy())]
            if b.items_hi >= 1:
                bb = b.copy()
                bb.items_lo, bb.items_hi = max(b.items_lo, 1) - 1, b.items_hi - 1
                if lits[0] in STEALTH_PACK_CODES:
                    bb.loc["fw_stealth_extra_penalty"] = (0, 0)
                outs.append(("fall", None, bb))
            return outs
        if name == "fw_give_close" and lits[0] is not None:
            bit = 1 << (lits[0] - 1)
            if not (b.close_mask & bit) and b.close_count() < 2:
                b.close_mask |= bit
                if lits[0] == 1:
                    b.knife = 1
            return fall
        if name == "fw_take_close" and lits[0] is not None:
            b.close_mask &= ~(1 << (lits[0] - 1))
            if lits[0] == 1:
                b.knife = 0
            return fall
        if name == "fw_give_missile" and lits[0] is not None:
            bit = 1 << (lits[0] - 1)
            if not (b.missile_mask & bit) and b.missile_count() < 3:
                b.missile_mask |= bit
            return fall
        if name == "fw_take_missile" and lits[0] is not None:
            b.missile_mask &= ~(1 << (lits[0] - 1))
            return fall
        if name == "fw_take_all_weapons":
            b.close_mask = b.missile_mask = 0
            b.knife = 0
            return fall
        if name == "fw_take_all_pack":
            b.items_lo = b.items_hi = 0
            b.loc["fw_stealth_extra_penalty"] = (0, 0)
            return fall
        if name == "fw_give_meals" and lits[0] is not None:
            n = lits[0]
            outs = []
            if b.items_lo + b.meals + n <= 10:
                bb = b.copy()
                bb.meals += n
                bb.items_hi = min(bb.items_hi, 10 - b.meals)
                outs.append(("fall", None, bb))
            if b.items_hi + b.meals + n > 10:
                outs.append(("fall", None, b.copy()))
            return outs or fall
        if name == "fw_take_all_meals":
            b.meals = 0
            return fall
        if name == "fw_give_medikit" and lits[0] is not None:
            n = lits[0]
            outs = []
            if b.med_lo + n <= 12:
                bb = b.copy()
                bb.med_lo = b.med_lo + n
                bb.med_hi = min(12, b.med_hi + n)
                outs.append(("fall", None, bb))
            if b.med_hi + n > 12:
                outs.append(("fall", None, b.copy()))
            return outs or fall
        if name == "fw_give_drinks" and lits[0] is not None:
            b.drinks = min(4, b.drinks + lits[0])
            return fall
        if name == "fw_empty_canteen":
            b.drinks = 0
            return fall
        if name == "fw_restore_end" and lits[0] is not None:
            if not b.fw_dead:
                b.end_lo = min(b.end_max, b.end_lo + lits[0])
                b.end_hi = min(b.end_max, b.end_hi + lits[0])
            return fall
        if name == "fw_refill_water":
            b.drinks = 4
            return fall
        if name == "fw_refill_water_cost1":
            outs = []
            if b.drinks < 4 and b.med_hi > 0:
                bb = b.copy()
                bb.med_lo = max(0, bb.med_lo - 1) if bb.med_lo > 0 else 0
                bb.med_hi = max(0, bb.med_hi - 1)
                bb.drinks = 4
                outs.append(("fall", None, bb))
            if b.drinks >= 4 or b.med_lo == 0:
                outs.append(("fall", None, b.copy()))
            return outs or fall
        if name == "fw_give_ammo" and lits[0] is not None and lits[1] is not None:
            cal, n = lits[0], lits[1]
            w = {1: 1, 2: 2, 3: 4}[cal]
            kind = {1: 1, 2: 4, 3: 3}[cal]
            lo, hi = b.ammo_iv(kind)
            wlo = b.weighted_lo()
            others_lo = wlo - w * lo
            outs = []
            if wlo + w * n <= 40:
                vmax = min(hi, (40 - others_lo) // w - n)
                bb = b.copy()
                iv = (lo + n, vmax + n)
                if kind == 1:
                    bb.a9_lo, bb.a9_hi = iv
                elif kind == 4:
                    bb.a7_lo, bb.a7_hi = iv
                else:
                    bb.a12_lo, bb.a12_hi = iv
                outs.append(("fall", None, bb))
            if b.weighted_hi() + w * n > 40:
                outs.append(("fall", None, b.copy()))
            return outs or fall
        if name == "fw_shoot":
            if lits[0] is not None:
                kinds = [lits[0]]
            else:
                # Variable kind (sect27's sergeant charge): read the
                # handler-tracked loc directly; atom_interval would
                # register a spurious unknown for this internal var.
                iv = b.loc.get("fw_last_fired_kind")
                kinds = (list(range(max(1, iv[0]), min(4, iv[1]) + 1))
                         if isinstance(iv, tuple) else [])
                if not kinds:
                    # The kind is set in an earlier section knot and
                    # entry state does not carry loc across section
                    # boundaries, so a variable-kind charge here
                    # (Book 3 sect27) widens to every kind instead of
                    # silently charging nothing (review round (k)).
                    kinds = [1, 2, 3, 4]
            outs = []
            for k in kinds:
                for _k2, _t2, bb in self._ammo_charge_outcomes(
                        b.copy(), k, 6 if k == 2 else 1):
                    bb.loc["fw_last_fired_kind"] = (k, k)
                    outs.append((_k2, _t2, bb))
            return outs or fall
        if name == "fw_shoot_n" and lits[0] is not None:
            kind = lits[0]
            n_iv = arg_or_var(1)
            outs = []
            if isinstance(n_iv, tuple):
                ns = range(n_iv[0], n_iv[1] + 1)
            elif lits[1] is not None:
                ns = [lits[1]]
            else:
                ns = [1]
            for n in ns:
                _maxn = self.cfg.get("fw_shoot_n_max") or 0
                if _maxn and n > _maxn:
                    # Ink fw_shoot_n refuses loud above its fire_weapon
                    # block bound (n > 8 Book 3, n > 6 Books 1-2):
                    # nothing charged, rounds credited 0.
                    bb = b.copy()
                    bb.loc["fw_p2_rounds"] = (0, 0)
                    outs.append(("fall", None, bb))
                    continue
                outs.extend(self._ammo_charge_outcomes(
                    b.copy(), kind, (6 if kind == 2 else 1) * n,
                    refusal_zero=True))
            return outs or fall
        if name == "fw_offer_meal":
            if b.meals > 0:
                b.meals -= 1
                return fall
            return self._end_delta_outcomes(b, -3, -3, "offer")
        if name == "fw_offer_drink":
            if b.drinks > 0:
                b.drinks -= 1
                return fall
            return self._end_delta_outcomes(b, -3, -3, "offer")
        if name == "fw_offer_medikit":
            outs = []
            can_spend_units = b.med_hi > 0
            can_full = b.end_hi >= 20
            can_hurt = b.end_lo < 29
            if can_spend_units and can_hurt:
                bb = b.copy()
                bb.med_lo = bb.med_lo - 1 if bb.med_lo > 0 else 0
                bb.med_hi = max(0, bb.med_hi - 1)
                bb.end_lo = min(bb.end_max, bb.end_lo + 3)
                bb.end_hi = min(bb.end_max, bb.end_hi + 3)
                outs.append(("fall", None, bb))
            if b.med_lo == 0 or can_full:
                outs.append(("fall", None, b))
            return outs or fall
        if name == "fw_spend_medikit":
            outs = []
            if b.med_hi > 0:
                bb = b.copy()
                bb.med_lo = bb.med_lo - 1 if bb.med_lo > 0 else 0
                bb.med_hi = max(0, bb.med_hi - 1)
                outs.append(("fall", None, bb))
            if b.med_lo == 0:
                outs.append(("fall", None, b))
            return outs or fall
        if name == "fw_skill_test" and len(args) >= 2:
            pick = self.atom_interval(("var", args[0]), b) \
                if _lit_int(args[0]) is None else \
                (_lit_int(args[0]), _lit_int(args[0]))
            if pick is None or pick[0] == "str":
                pick = (0, 9)
            kind = lits[1]
            add = self._skill_add(kind, b)
            b.loc["fw_skill_test_pick"] = pick
            b.loc["fw_skill_test_total"] = (pick[0] + add[0],
                                            pick[1] + add[1])
            return fall
        if name == "fw_victory_chart":
            return [("victory", None, b)]
        self.unknown_eff.add("tunnel:" + name)
        return fall

    def _skill_add(self, kind, b):
        # Final series review: per-book kind whitelist (cfg
        # state_bfs_skill_kinds = kinds dispatched in that
        # book's rules.ink). A wrong-book kind call is censused
        # instead of silently modelled with another book's
        # formula.
        _kinds = self.cfg.get("state_bfs_skill_kinds")
        if _kinds is not None and kind not in _kinds:
            self.unknown_eff.add("skillkind:%s" % kind)
            return (0, 0)
        def sk(v):
            return b.loc.get(v, (SKILL_LO, SKILL_HI))
        eff = b.eff_stealth()
        third = {
            1: sk("fw_shooting"), 2: sk("fw_driving"), 3: eff,
            4: sk("fw_perception"), 5: sk("fw_fieldcraft"),
        }
        if kind in third:
            return third[kind]
        combos = {
            6: (sk("fw_shooting"), eff), 7: (sk("fw_driving"), eff),
            8: (sk("fw_fieldcraft"), sk("fw_perception")),
            9: (sk("fw_driving"), sk("fw_perception")),
            10: (eff, sk("fw_perception")),
            11: (sk("fw_shooting"), sk("fw_perception")),
            12: (sk("fw_fieldcraft"), eff),
            13: ((b.end_lo, b.end_hi), eff),
            17: (sk("fw_driving"), sk("fw_shooting")),
        }
        if kind in combos:
            x, y = combos[kind]
            return (x[0] + y[0], x[1] + y[1])
        if kind == 14:
            return (b.med_lo, b.med_hi)
        if kind == 15:
            s = sk("fw_shooting")
            r = b.loc.get("fw_p2_rounds", (0, 0))
            return (s[0] + r[0], s[1] + r[1])
        if kind == 18:
            # Book 2 review sect349: Shooting + weapon-kind
            # adjustment (fw_p2_weapon_adj set by the menu leg).
            s = sk("fw_shooting")
            r = b.loc.get("fw_p2_weapon_adj", (-1, 2))
            return (s[0] + r[0], s[1] + r[1])
        if kind == 19:
            # Book 3 sect12: ENDURANCE + Driving. (Book 2 kind 17
            # is Driving+Shooting above; Book 3 does not define
            # kinds 17/18, so the fresh number cannot collide.)
            d = sk("fw_driving")
            return (b.end_lo + d[0], b.end_hi + d[1])
        if kind == 20:
            # Book 3 sect264: ENDURANCE + Stealth ignoring only
            # the Backpack-load penalty (final review): raw
            # fw_stealth minus the missile-count penalty (and
            # the extra penalty, always 0 in Book 3).
            s = sk("fw_stealth")
            _pen = max(0, bin(b.missile_mask).count("1") - 1)
            _extra = b.loc.get("fw_stealth_extra_penalty", (0, 0))
            return (b.end_lo + s[0] - _pen - _extra[1],
                    b.end_hi + s[1] - _pen - _extra[0])
        if kind == 21:
            # Book 4 sects 44/190/272: ENDURANCE + Perception.
            # (Books 1-3 define no kind 21 and never call it, so
            # this branch is unreachable there.)
            p = sk("fw_perception")
            return (b.end_lo + p[0], b.end_hi + p[1])
        if kind == 22:
            # Book 4 sects 170/175: current ENDURANCE alone.
            return (b.end_lo, b.end_hi)
        if kind == 23:
            # Book 4 sect343 (review round (j)): Field Craft +3
            # when a Flexible Saw or Bolt Cutters is held; the
            # possess state is widened to the full 0..3 bonus.
            f = sk("fw_fieldcraft")
            return (f[0], f[1] + 3)
        if kind == 16:
            if eff[1] < 4:
                return (0, 0)
            if eff[0] >= 4:
                return (1, 1)
            return (0, 1)
        self.unknown_eff.add("skillkind:%s" % kind)
        return (0, 0)

    # ----- combat -----
    def _combat_outcomes(self, args_text, b):
        args = _split_args(args_text or "")
        ecs = _lit_int(args[1]) if len(args) > 1 else None
        allow = _lit_int(args[3]) if len(args) > 3 else 0
        bonus = _lit_int(args[5]) if len(args) > 5 else -1
        # Final series review: non-literal combat args are
        # censused (strict-fail) instead of silently widened or
        # narrowed; outcomes still widen soundly below.
        if ecs is None:
            self.unknown_eff.add("combat:ecs-nonlit")
        if len(args) > 3 and _lit_int(args[3]) is None:
            self.unknown_eff.add("combat:allow-nonlit")
            allow = 1
        if len(args) > 5 and bonus is None:
            self.unknown_eff.add("combat:bonus-nonlit")
        if bonus is not None and bonus >= 0:
            bonuses = [bonus]
        else:
            base = 3 if b.close_mask & (1 << CLOSE_ITEMS.index("Machete")) \
                else (2 if b.knife else 0)
            bonus_opts = {base}
            if b.loc.get("fw_weapon_delay_rounds", (0, 0))[0] > 0:
                bonus_opts.add(0)
            bonuses = sorted(bonus_opts)
        temps = {b.loc.get("temp_cs_mod", (0, 0))[0]}
        if b.loc.get("temp_cs_mod_rounds", (0, 0))[0] > 0:
            temps.add(0)
        if ecs is None:
            cols = list(range(13))
        else:
            ratios = [cs + bn + t - ecs for cs in (CS_LO, CS_HI)
                      for bn in bonuses for t in temps]
            cols = sorted({self._ratio_col(r)
                           for r in range(min(ratios), max(ratios) + 1)})
        finite = [self.crt_fw[c][r] for c in cols for r in range(10)
                  if self.crt_fw[c][r] < 999]
        sentinel = any(self.crt_fw[c][r] >= 999 for c in cols
                       for r in range(10))
        outs = []
        maxg = max(finite) if finite else 0
        ming = min(finite) if finite else 0
        limit = b.loc.get("combat_round_limit", (0, 0))[0]
        results = []
        if sentinel or maxg >= b.end_lo:
            results.append("dead")
        if finite:
            results.append("win")
            if allow:
                results.append("evaded")
            if limit and limit > 0:
                results.append("survived")
        if not results:
            results.append("win")
        # Round-1 loss ranges over the reachable cols x RNT 0..9, as
        # deliberate widened intervals (BFS may-reach semantics):
        # finite min/max per table, with 999 included as the max when
        # that table holds a sentinel in any reachable col.
        def _loss_range(tbl):
            fin = [tbl[c][r] for c in cols for r in range(10)
                   if tbl[c][r] < 999]
            sent = any(tbl[c][r] >= 999 for c in cols for r in range(10))
            if not fin:
                return (999, 999) if sent else (0, 0)
            return (min(fin), 999 if sent else max(fin))
        gloss_rng = _loss_range(self.crt_fw)
        eloss_rng = _loss_range(self.crt_enemy)
        # Opening-round ignores (combat_ignore_first /
        # fw_combat_ignore_rounds zero the player's round-1..N
        # losses in Ink; the enemy symmetric flag zeroes enemy
        # losses): a zero-loss round is reachable, so the widened
        # ranges and the post-combat END interval keep a 0 floor.
        if (b.loc.get("combat_ignore_first", (0, 0))[0]
                or b.loc.get("fw_combat_ignore_rounds", (0, 0))[0] > 0):
            gloss_rng = (0, gloss_rng[1])
            ming = 0
        if b.loc.get("fw_combat_ignore_enemy_rounds", (0, 0))[0] > 0:
            eloss_rng = (0, eloss_rng[1])
        for res in results:
            bb = b.copy()
            if res == "dead":
                bb.end_lo = bb.end_hi = 0
                bb.fw_dead = 1
            else:
                bb.end_lo = max(1, b.end_lo - maxg)
                bb.end_hi = max(bb.end_lo, b.end_hi - ming)
                bb.end_hi = min(bb.end_hi, bb.end_max)
            bb.loc["combat_result"] = res
            bb.loc["combat_rounds"] = (1, 999)
            bb.loc["fw_combat_first_gloss"] = gloss_rng
            bb.loc["fw_combat_first_eloss"] = eloss_rng
            outs.append(("fall", None, bb))
        return outs

    # ----- assignments / funcalls -----
    def _assign_outcomes(self, var, op, rhs, b):
        fall = [("fall", None, b)]
        if var == "fw_end":
            iv = self.atom_interval(_parse_expr(rhs), b)
            if iv is None or iv[0] == "str":
                self.unknown_eff.add("assign:fw_end:" + rhs[:30])
                return fall
            old = (b.end_lo, b.end_hi)
            if op == "=":
                b.end_lo, b.end_hi = iv
            elif op == "-=":
                b.end_lo, b.end_hi = old[0] - iv[0], old[1] - iv[1]
            else:
                b.end_lo, b.end_hi = old[0] + iv[0], old[1] + iv[1]
            if b.end_lo <= 0 < b.end_hi:
                alive = b.copy()
                alive.end_lo, alive.end_hi = 1, b.end_hi
                b.end_hi = 0
                return [("fall", None, b), ("fall", None, alive)]
            return fall
        if var == "fw_last_combat_loss":
            before = b.loc.get("fw_combat_end_before", (b.end_lo, b.end_hi))
            lo = max(0, before[0] - b.end_hi)
            hi = min(29, max(0, before[1] - b.end_lo))
            b.last_lo, b.last_hi = lo, max(lo, hi)
            return fall
        if var == "fw_combat_end_before":
            b.loc[var] = (b.end_lo, b.end_hi)
            return fall
        if var == "fw_skill_test_total":
            iv = self.atom_interval(_parse_expr(rhs), b)
            b.loc[var] = iv if iv and iv[0] != "str" else (0, 0)
            return fall
        m = re.match(r"^fire_weapon\((\d+)\)$", rhs.strip())
        if m:
            kind = int(m.group(1))
            charged = 0
            if b.missile_mask & (1 << (kind - 1)):
                lo, hi = b.ammo_iv(kind)
                cost = 6 if kind == 2 else 1
                if hi >= cost:
                    charged = cost
                    iv2 = (0, hi - cost) if lo < cost else (lo - cost, hi - cost)
                    if kind in (1, 2):
                        b.a9_lo, b.a9_hi = iv2
                    elif kind == 3:
                        b.a12_lo, b.a12_hi = iv2
                    else:
                        b.a7_lo, b.a7_hi = iv2
            b.loc[var] = (charged, charged)
            return fall
        _direct = {"meals": "meals", "water_drinks": "drinks",
                   "medikit_units": "med"}
        if var in _direct:
            _cur = getattr(b, _direct[var])
            _dm = re.match(r"^%s\s*([+-])\s*(\d+)$" % var, rhs.strip())
            _lm = re.match(r"^(\d+)$", rhs.strip())
            _nv = None
            if _dm:
                _d = int(_dm.group(2)) * (1 if _dm.group(1) == "+" else -1)
                _nv = max(0, _cur + _d)
            elif op == "+=" and _lm:
                _nv = _cur + int(_lm.group(1))
            elif op == "-=" and _lm:
                _nv = max(0, _cur - int(_lm.group(1)))
            elif _lm:
                _nv = int(_lm.group(1))
            if _nv is not None:
                if _direct[var] == "med":
                    b.med_lo = b.med_hi = _nv
                else:
                    setattr(b, _direct[var], _nv)
                return fall
        iv = self.atom_interval(_parse_expr(rhs), b)
        if iv is None or iv[0] == "str":
            if var in SKILL_VARS:
                self.unknown_eff.add("skillassign:" + var)
            else:
                self.unknown_eff.add("assign:" + var)
            b.loc[var] = (-99, 99) if var not in SKILL_VARS else (0, 0)
            return fall
        if op == "+=" and isinstance(b.loc.get(var), tuple):
            cur = b.loc[var]
            b.loc[var] = (cur[0] + iv[0], cur[1] + iv[1])
        elif op == "-=" and isinstance(b.loc.get(var), tuple):
            cur = b.loc[var]
            b.loc[var] = (cur[0] - iv[1], cur[1] - iv[0])
        else:
            b.loc[var] = iv
        if var in SKILL_VARS:
            self.unknown_eff.add("skillassign:" + var)
        return fall

    def _funcall_outcomes(self, name, args_text, b):
        fall = [("fall", None, b)]
        if name == "check_death":
            if b.end_hi <= 0:
                b.fw_dead = 1
            return fall
        if name == "require_meal":
            if b.meals > 0:
                b.meals -= 1
                return fall
            outs = self._end_delta_outcomes(b, -3, -3, "continue")
            for _k, _t, bb in outs:
                if bb.end_hi <= 0:
                    bb.fw_dead = 1
            return outs
        if name == "require_drink":
            if b.drinks > 0:
                b.drinks -= 1
                return fall
            outs = self._end_delta_outcomes(b, -3, -3, "continue")
            for _k, _t, bb in outs:
                if bb.end_hi <= 0:
                    bb.fw_dead = 1
            return outs
        if name == "use_medikit":
            outs = self._tunnel_outcomes("fw_offer_medikit", "", b)
            self.unknown_eff.discard("tunnel:fw_offer_medikit")
            return outs
        if name == "restore_end":
            outs = self._tunnel_outcomes("fw_restore_end", args_text, b)
            # Only the literal-arg fw_restore_end handler is
            # modelled; a non-literal amount falls to the
            # unknown census and must stay censused (strict).
            _rargs = _split_args(args_text or "")
            if _rargs and _lit_int(_rargs[0]) is not None:
                self.unknown_eff.discard("tunnel:fw_restore_end")
            return outs
        if name == "roll_rnt":
            return fall
        self.unknown_eff.add("call:" + name)
        return fall

    # ----- execution -----
    def exec_node(self, node, b, sid):
        kind = node[0]
        if kind == "label":
            return [("fall", None, b)]
        if kind == "assign":
            return self._assign_outcomes(node[1], node[2], node[3], b)
        if kind == "funcall":
            return self._funcall_outcomes(node[1], node[2], b)
        if kind == "unknown_line":
            self.unknown_eff.add("line:sect%d" % sid)
            return [("fall", None, b)]
        if kind == "divert":
            name = node[1]
            m = _SECT_RE.match(name)
            if m:
                return [("sect", int(m.group(1)), b)]
            if name.startswith("sect"):
                m2 = re.match(r"^sect(\d+)[.]", name)
                if m2:
                    return [("sect", int(m2.group(1)), b)]
            if name == "game_over":
                return [("dead", None, b)]
            if name == "fw_victory_chart":
                return [("victory", None, b)]
            if name in self.labels[sid]:
                return [("goto", name, b)]
            self.unknown_target.add("%s->%s" % (sid, name))
            return [("unknown", name, b)]
        if kind == "tunnel":
            return self._tunnel_outcomes(node[1], node[2], b)
        if kind == "combat":
            return self._combat_outcomes(node[1], b)
        if kind == "block":
            return self._exec_block(node[1], b, sid)
        if kind == "choices":
            return self._exec_choices(node[1], b, sid)
        return [("fall", None, b)]

    def exec_seq(self, nodes, branches, sid):
        falls = list(branches)
        exits = []
        for node in nodes:
            if not falls:
                break
            new_falls = []
            for b in falls:
                for kind, target, bb in self.exec_node(node, b, sid):
                    if kind == "fall":
                        new_falls.append(bb)
                    else:
                        exits.append((kind, target, bb))
            falls = new_falls
        return exits + [("fall", None, b) for b in falls]

    def _exec_block(self, groups, b, sid):
        outs = []
        cur = [b]
        blocked = False
        for cond, body in groups:
            if blocked or not cur:
                break
            if cond is None:
                for bb in cur:
                    outs.extend(self.exec_seq(body, [bb], sid))
                blocked = True
                cur = []
                break
            true_bs, next_cur = [], []
            any_can_f = False
            all_def_true = True
            for bb in cur:
                can_t, can_f = self.eval_cond_node(cond, bb)
                if can_t:
                    true_bs.append(self.narrow(bb, cond, True))
                if can_f:
                    any_can_f = True
                    next_cur.append(self.narrow(bb, cond, False))
                else:
                    all_def_true = False
            for tb in true_bs:
                outs.extend(self.exec_seq(body, [tb], sid))
            if true_bs and not any_can_f:
                blocked = True
                cur = []
                break
            cur = next_cur
        outs.extend(("fall", None, bb) for bb in cur)
        return outs

    def _exec_choices(self, choices, b, sid):
        outs = []
        any_included = False
        for cond, body in choices:
            if cond is None:
                branches = [b]
            else:
                can_t, _cf = self.eval_cond_node(cond, b)
                if not can_t:
                    continue
                branches = [self.narrow(b, cond, True)]
            any_included = True
            for tb in branches:
                outs.extend(self.exec_seq(body, [tb], sid))
        if not any_included:
            return [("deadend", None, b)]
        return outs

    def run_sect(self, sid, entry):
        self._cur_future_mask = self.future_mask.get(sid, _pack_all_mask())
        prog = self.programs[sid]
        labels = self.labels[sid]
        init = Branch.from_entry(entry)
        work = [(0, init)]
        results = []
        steps = 0
        while work:
            idx, b = work.pop()
            steps += 1
            if steps > 20000:
                results.append(("unknown", "goto_loop", b))
                continue
            outs = self.exec_seq(prog[idx:], [b], sid)
            for kind, target, bb in outs:
                if kind == "goto":
                    if target in labels and bb.jumps < 500:
                        bb.jumps += 1
                        work.append((labels[target], bb))
                    else:
                        results.append(("unknown", "goto:" + str(target), bb))
                else:
                    results.append((kind, target, bb))
        return results


# ---------------- static checks ----------------

def _static_checks(book_dir, knots, order):
    fails = []
    temp_leak = []
    for sid in order:
        assigns = []
        for raw in knots[sid]:
            line = _strip(raw)
            for var in ("temp_cs_mod", "temp_cs_mod_rounds"):
                m = re.search(r"~\s*%s\s*=\s*(-?\d+)" % var, line)
                if m:
                    assigns.append((var, int(m.group(1))))
        for var in ("temp_cs_mod", "temp_cs_mod_rounds"):
            seq = [v for name, v in assigns if name == var]
            if seq and seq[-1] != 0:
                temp_leak.append(sid)
                break
    if temp_leak:
        fails.append("temp_mod_leak_static")
    sect_all = chr(10).join(_strip(x) for sid in order for x in knots[sid])
    if re.search(r"~\s*(?:temp\s+)?fw_end_max\s*=", sect_all):
        fails.append("endmax_writes_in_sects")
    rules_path = book_dir / "rules.ink"
    rules = rules_path.read_text(encoding="utf-8", errors="replace") \
        if rules_path.exists() else ""
    if re.search(r"~\s*temp_cs_mod\w*\s*=", rules):
        fails.append("temp_mod_in_rules")
    # skill writes: sections + rules tunnels (creation knot exempt)
    skill_sites = 0
    sect_text = "\n".join(_strip(l) for sid in order for l in knots[sid])
    for var in SKILL_VARS:
        skill_sites += len(re.findall(
            r"~\s*(?:temp\s+)?%s\s*(\+=|-=|=)" % var, sect_text))
    # split rules.ink by knot headers; check every knot except the
    # creation knots new_character / fw_allocate_skills for skill
    # assignments
    parts = re.split(r"(?m)^===+\s*(?:function\s+)?(\w+)\s*(?:\([^)]*\))?"
                     r"\s*===+\s*$", rules)
    for i in range(1, len(parts), 2):
        kname, body = parts[i], parts[i + 1] if i + 1 < len(parts) else ""
        if kname in {"new_character", "new_character_new",
                       "veteran_character", "fw_allocate_skills"}:
            continue
        for var in SKILL_VARS:
            skill_sites += len(re.findall(
                r"~\s*(?:temp\s+)?%s\s*(\+=|-=|=)" % var, body))
    if skill_sites:
        fails.append("skill_writes:%d" % skill_sites)
    # knife/machete mirror static pairing per rules knot
    mirror_bad = 0
    for i in range(1, len(parts), 2):
        body = parts[i + 1] if i + 1 < len(parts) else ""
        if "close_weapons += HuntingKnife" in body \
                and "fw_has_knife = 1" not in body:
            mirror_bad += 1
        if "close_weapons -= HuntingKnife" in body \
                and "fw_has_knife = 0" not in body:
            mirror_bad += 1
        if "close_weapons += Machete" in body \
                and "fw_has_machete = 1" not in body:
            mirror_bad += 1
        if "close_weapons -= Machete" in body \
                and "fw_has_machete = 0" not in body:
            mirror_bad += 1
    if mirror_bad:
        fails.append("knife_mirror_static:%d" % mirror_bad)
    info = {"temp_leak_sects": sorted(set(temp_leak)),
            "skill_write_sites": skill_sites,
            "knife_mirror_sites": mirror_bad}
    return fails, info


def _invariant_violations(state, future_mask):
    (sect, end_lo, end_hi, meals, drinks, med_lo, med_hi, a9_lo, a9_hi,
     a7_lo, a7_hi, a12_lo, a12_hi, pack_must, pack_may, items_lo,
     items_hi, close_mask, missile_mask, knife, last_lo, last_hi,
     fw_dead) = state
    out = []
    if a9_hi > 40 or a7_hi > 20 or a12_hi > 10:
        out.append("pouch_over_cap")
    if items_hi + meals > 10:
        out.append("pack_over_cap")
    if drinks > 4:
        out.append("drinks_over_cap")
    if min(meals, drinks, med_lo, a9_lo, a7_lo, a12_lo, items_lo) < 0:
        out.append("counter_negative")
    if _popcount(pack_must) > items_lo or items_hi > _popcount(pack_may):
        out.append("pack_count_inconsistent")
    if _popcount(close_mask) > 2:
        out.append("close_weapons_over")
    if _popcount(missile_mask) > 3:
        out.append("missile_weapons_over")
    if knife != (1 if close_mask & 1 else 0):
        out.append("knife_mirror_mismatch")
    if fw_dead:
        out.append("dead_at_entry")
    else:
        if end_lo < 1:
            out.append("end_below_1_alive")
        if end_hi > 29:
            out.append("end_over_max")
    return out


def _initial_states(cfg=None):
    cfg = cfg or {}
    if cfg.get("state_bfs_veteran_initial"):
        # Veteran-aware sect-1 entry presets (Book 2 wizard): the
        # entry-state key carries meals, drinks, close mask,
        # missile mask, knife mirror and fw_dead exactly (the
        # numeric intervals are saturated on enqueue), so enumerate
        # every wizard-reachable exact combination: meals 0..10,
        # drinks 0..4, any close subset (<= 2 by construction) and
        # any missile subset of size <= 3 (zero allowed). This is
        # a widening of the new-hero presets (a new hero is the
        # meals 0/3, drinks 4, close-knife, one-missile case), so
        # sect-entry reachability stays a sound over-approximation
        # for both wizard paths. Skill and Medi-kit entry values
        # ride the per-book intervals (CREATION_MED global; skills
        # are Branch loc intervals from SKILL_LO/HI).
        states = []
        for meals in range(0, 11):
            for drinks in range(0, 5):
                for close_mask in range(0, 4):
                    knife = 1 if close_mask & 1 else 0
                    for mmask in range(0, 16):
                        if _popcount(mmask) > 3:
                            continue
                        states.append(
                            (1, 20, 29, meals, drinks, CREATION_MED[0],
                             CREATION_MED[1], 0, 0, 0, 0, 0, 0, 0,
                             _pack_all_mask(), 0, 10 - meals,
                             close_mask, mmask, knife, 0, 0, 0))
        return states
    states = []
    missile_opts = [(1, 8, 0, 0), (2, 30, 0, 0), (4, 0, 0, 4), (8, 0, 4, 0)]
    for mmask, a9, a7, a12 in missile_opts:
        for ilo, ihi, meals in ((0, 4, 0), (0, 3, 3)):
            states.append((1, 20, 29, meals, 4, CREATION_MED[0],
                           CREATION_MED[1], a9, a9, a7, a7, a12, a12, 0,
                           0xFF, ilo, ihi, 1, mmask, 1, 0, 0, 0))
    return states


def _sect_path(state, parent):
    path = []
    cur = state
    seen = set()
    while cur is not None and cur not in seen:
        seen.add(cur)
        path.append(cur[0])
        cur = parent.get(cur)
    path.reverse()
    dedup = []
    for s in path:
        if not dedup or dedup[-1] != s:
            dedup.append(s)
    return dedup


def main():
    ap = argparse.ArgumentParser(
        description="stateful may-reach BFS (strict via qa_config)")
    _common.add_book_args(ap)
    ap.add_argument("--strict", action="store_true",
                    help="exit 1 on violations/capped/graph-only/dead-ends")
    ap.add_argument("--max-expansions", type=int, default=None)
    args = ap.parse_args()
    book_dir = _common.resolve_book_dir(args, __file__)
    cfg = _common.load_qa_config(book_dir)
    book = cfg.get("book", "?")
    print("BOOK %s dir=%s" % (book, book_dir.name))

    model = Model(book_dir, cfg)
    static_fails, static_info = _static_checks(book_dir, model.knots,
                                               model.order)
    print("INFO STATIC temp_leak_sects=%s skill_write_sites=%d "
          "knife_mirror_sites=%d fails=%s"
          % (static_info["temp_leak_sects"],
             static_info["skill_write_sites"],
             static_info["knife_mirror_sites"],
             static_fails if static_fails else 0))

    # stateless graph reachability (qa_full-style)
    graph_seen = set()
    stack = [1]
    while stack:
        cur = stack.pop()
        if cur in graph_seen or cur not in model.knots:
            continue
        graph_seen.add(cur)
        text = "\n".join(_strip(l) for l in model.knots[cur])
        for m in _common.DIVERT_RE.finditer(text):
            stack.append(int(m.group(1)))

    max_exp = args.max_expansions
    if max_exp is None:
        max_exp = int(cfg.get("state_bfs_max_expansions", DEFAULT_CAP))

    from collections import deque
    queue = deque()
    merged = {}
    violated_keys = set()
    visited = set()
    parent = {}
    violations = collections.Counter()
    first_violation = None
    dead_end_sects = set()
    deadend_sects = set()
    unknown_sects = set()
    terminal_sects_seen = set()
    dead_terminals = 0
    victory_terminals = 0

    def _mkey(state):
        return (state[0], state[3], state[4], state[17], state[18],
                state[19], state[22])

    def _mfull(key, iv):
        return (key[0], iv[0], iv[1], key[1], key[2], iv[2], iv[3],
                iv[4], iv[5], iv[6], iv[7], iv[8], iv[9], 0,
                _pack_all_mask(), iv[10], iv[11], key[3], key[4], key[5],
                iv[12], iv[13], key[6])

    _end_grid = (1, 2, 3, 4, 6, 9, 13, 18, 19, 20, 24, 29)

    def _saturate(iv, state):
        # Entry-interval saturation (see decisions.log (v)): merged
        # intervals are widened to their full entry ranges so the
        # fixpoint stabilises immediately; END keeps a coarse grid.
        if state[22]:
            iv[0], iv[1] = -99, 0
        else:
            lo = max([g for g in _end_grid if g <= iv[0]] or [1])
            hi = min([g for g in _end_grid if g >= iv[1]] or [29])
            iv[0], iv[1] = lo, hi
        iv[2], iv[3] = 0, MED_SAT
        iv[4:10] = [0, 40, 0, 20, 0, 10]
        iv[10], iv[11] = 0, 10 - state[3]
        iv[12], iv[13] = 0, 29
        return iv

    def _record(full, key, prev):
        nonlocal first_violation
        bad = _invariant_violations(full, 0)
        for kind in bad:
            vk = (key, kind)
            if vk not in violated_keys:
                violated_keys.add(vk)
                violations[kind] += 1
        if bad and first_violation is None:
            first_violation = (sorted(bad), _sect_path(full, parent))

    def enqueue(state, prev):
        state = _project(state, model.future_mask.get(state[0], _pack_all_mask()))
        k = _mkey(state)
        iv = _saturate([state[1], state[2], state[5], state[6], state[7],
                        state[8], state[9], state[10], state[11],
                        state[12], state[15], state[16], state[20],
                        state[21]], state)
        cur = merged.get(k)
        if cur is None:
            merged[k] = iv
            full = _mfull(k, iv)
            parent[full] = prev
            visited.add(full)
            queue.append(full)
            _record(full, k, prev)
            return
        changed = False
        for i in range(0, 14, 2):
            if iv[i] < cur[i]:
                cur[i] = iv[i]
                changed = True
            if iv[i + 1] > cur[i + 1]:
                cur[i + 1] = iv[i + 1]
                changed = True
        if changed:
            full = _mfull(k, cur)
            parent[full] = prev
            visited.add(full)
            queue.append(full)
            _record(full, k, prev)

    for st in _initial_states(cfg):
        enqueue(st, None)

    expansions = 0
    capped = False
    visited_sects = set()
    while queue:
        if expansions >= max_exp:
            capped = True
            break
        state = queue.popleft()
        expansions += 1
        sid = state[0]
        visited_sects.add(sid)
        for kind, target, bb in model.run_sect(sid, state):
            if kind == "sect":
                enqueue(bb.to_entry(target), state)
            elif kind == "dead":
                dead_terminals += 1
            elif kind == "victory":
                victory_terminals += 1
                terminal_sects_seen.add(sid)
            elif kind == "fall":
                if sid in model.terminals:
                    terminal_sects_seen.add(sid)
                else:
                    dead_end_sects.add(sid)
            elif kind == "deadend":
                deadend_sects.add(sid)
            elif kind == "unknown":
                unknown_sects.add(sid)

    orphan_allow = set(cfg.get("orphan_allow") or [])
    allowed = set(cfg.get("state_bfs_allow") or [])
    all_sects = set(model.order)
    unreachable = sorted(all_sects - visited_sects - orphan_allow)
    graph_only = sorted((graph_seen - visited_sects) - orphan_allow)
    unallowed_graph = [s for s in graph_only if s not in allowed]
    unallowed_unreach = [s for s in unreachable if s not in allowed]
    stale = sorted(allowed - set(graph_only) - set(unreachable))

    print("INFO visited=%d expansions=%d capped=%d sects_seen=%d "
          "graph_only=%d unreachable=%d dead_ends=%s deadend_menu=%s "
          "unknown_target_sects=%s dead_terminals=%d victory_terminals=%d "
          "terminals_seen=%d"
          % (len(visited), expansions, 1 if capped else 0,
             len(visited_sects), len(graph_only), len(unreachable),
             sorted(dead_end_sects), sorted(deadend_sects),
             sorted(unknown_sects), dead_terminals, victory_terminals,
             len(terminal_sects_seen)))
    _preds = {}
    for _sid in model.order:
        _txt = chr(10).join(_strip(_l) for _l in model.knots[_sid])
        for _m in _common.DIVERT_RE.finditer(_txt):
            _preds.setdefault(int(_m.group(1)), []).append(_sid)
    for _s in unreachable:
        _ps = _preds.get(_s, [])
        print("INFO UNREACHABLE_PRED sect=%d preds=%s seen=%s"
              % (_s, _ps, [1 if _x in visited_sects else 0 for _x in _ps]))
    print("INFO GRAPH_ONLY list=%s" % graph_only[:60])
    print("INFO UNREACHABLE list=%s" % unreachable[:60])
    print("INFO STATE_BFS_ALLOW stale=[%s]" % ", ".join(str(s) for s in stale))
    print("INFO UNKNOWN_COND count=%d list=%s"
          % (len(model.unknown_cond), sorted(model.unknown_cond)[:20]))
    print("INFO UNKNOWN_EFF count=%d list=%s"
          % (len(model.unknown_eff), sorted(model.unknown_eff)[:20]))
    print("INFO UNKNOWN_TARGET count=%d list=%s"
          % (len(model.unknown_target),
             sorted(model.unknown_target)[:20]))
    print("INFO UNKNOWN_LINE sects=%s" % sorted(model.unknown_lines)[:20])
    if first_violation:
        print("INFO INVARIANT_VIOLATIONS count=%d by_kind=%s "
              "first_kinds=%s first_path=%s"
              % (sum(violations.values()), dict(sorted(violations.items())),
                 first_violation[0], first_violation[1]))
    else:
        print("INFO INVARIANT_VIOLATIONS count=0")

    strict_fail = bool(static_fails or violations or capped
                       or unallowed_graph or unallowed_unreach
                       or stale
                       or dead_end_sects or deadend_sects
                       or model.unknown_lines or model.unknown_target)
    if cfg.get("state_bfs_strict_unknowns"):
        strict_fail = strict_fail or bool(model.unknown_cond
                                          or model.unknown_eff)
    strict = args.strict or cfg.get("state_bfs_strict")
    status = "FAIL" if (strict and strict_fail) else "PASS"
    print("QA_STATE_BFS book=%s %s visited=%d expansions=%d capped=%d "
          "graph_only=%d unreachable=%d violations=%d dead_terminals=%d "
          "victory_terminals=%d strict=%d"
          % (book, status, len(visited), expansions, 1 if capped else 0,
             len(graph_only), len(unreachable),
             sum(violations.values()), dead_terminals, victory_terminals,
             1 if strict else 0))
    if strict and strict_fail:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
