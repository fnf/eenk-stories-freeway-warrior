# QA config for Freeway Warrior Book 1 (data only).
# Phase 1 scaffold: keys tools/qa/qa_full.py indexes directly (cfg[...])
# are present, plus "book". Expected-count pins are measured from the
# Phase 1 draft output and filled in as they are verified (see
# decisions.log (g)); absent pins are INFO-only in the gates, never
# silently assumed. json path default (book01_full.json) is used.
QA = {
    "book": "01",
    "label_digit_re": r"(?i)\bsection\s+\d+\b|\bsect\.?\s*\d+\b|\b(?:turn|go|move|proceed|head)\s+to\s+\d+\b",
    "combat_call_re": r"->\s*combat\(",
    # No capped-combat variant in this series; the pattern is kept so
    # qa_full's evade-max gate runs (it can only match a variant call
    # that does not exist here).
    "capped_re": r'combat_capped\(\s*"[^"]*"\s*,\s*\d+\s*,\s*\d+\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)',
    "mech_kw_re": r"endurance|combat skill|random number|driving|shooting|field craft|stealth|perception|meals?|water|drink|medi-kit|ammunition|rounds?\b",
    "mech_code_re": r"fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(|fw_last_combat_loss|fw_combat_end_before|fw_give_pack\(|fw_take_pack\(|fw_give_close\(|fw_take_close\(|fw_give_missile\(|fw_take_missile\(|fw_take_all_weapons|fw_take_all_pack|fw_give_meals\(|fw_take_all_meals|fw_give_medikit\(|fw_give_drinks\(|fw_refill_water|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\(|fw_offer_meal|fw_offer_drink|fw_offer_medikit|fw_skill_test\(|fw_p2_rounds|fw_spend_medikit|fw_weapon_delay_rounds|fw_rounds_total|fw_combat_first_gloss|fw_combat_first_eloss|fw_combat_ignore_if_player_outdamaged",
    # Combat model gates (qa_montecarlo / qa_fuzz use the Freeway
    # ratio model; there is no legacy branch any more).
    "fw_combat_model": True,
    "montecarlo_enabled": True,
    "exploit_cycles_strict": True,
    "crt_path": "../engine/crt.ink",
    # Measured Phase 1 draft pins (2026-12-14, decisions.log (g)):
    # changing any of these counts/params requires a deliberate pin
    # update with a decisions.log entry. All are FAIL pins.
    "expected_combat_knots": 32,
    "expected_combat_blocks": 33,
    "expected_rnt_knots": 69,
    "expected_combat_list": [16, 25, 30, 32, 56, 64, 81, 83, 84, 109, 115, 122, 129, 130, 141, 142, 183, 206, 212, 250, 256, 259, 272, 273, 275, 286, 291, 299, 306, 313, 316, 341],
    "expected_rnt_list": [2, 10, 13, 26, 34, 40, 41, 42, 43, 55, 60, 63, 72, 87, 88, 89, 92, 93, 97, 101, 102, 108, 117, 118, 124, 126, 131, 137, 145, 150, 155, 157, 159, 161, 165, 166, 172, 173, 177, 178, 207, 210, 211, 214, 227, 230, 233, 238, 242, 252, 254, 261, 263, 268, 274, 284, 287, 298, 308, 319, 329, 333, 335, 336, 337, 338, 340, 343, 349],
    "expected_image_markers": 71,  # +4 Story-So-Far figures in main file (decisions (ag))
    "expected_image_files": 32,  # unique referenced files (qa_full census; +small5 via TSSF, decisions (ag))
    "expected_terminals": [17, 19, 35, 47, 52, 80, 106, 121, 148, 151, 236, 241, 258, 282, 283, 301, 323, 324, 326, 330, 345, 350],
    "expected_combat_params": {"16": [[12, 32, 0, 0, -1]], "25": [[18, 11, 0, 0, -1]], "30": [[17, 28, 0, 0, -1]], "32": [[15, 26, 0, 0, -1]], "56": [[14, 28, 0, 0, -1]], "64": [[12, 32, 0, 0, -1]], "81": [[14, 24, 0, 0, -1]], "83": [[16, 25, 0, 0, -1]], "84": [[10, 21, 0, 0, -1]], "109": [[14, 24, 0, 0, -1]], "115": [[15, 26, 0, 0, -1]], "122": [[17, 25, 0, 0, -1]], "129": [[16, 25, 0, 0, -1]], "130": [[14, 26, 0, 0, -1]], "141": [[15, 25, 0, 0, -1]], "142": [[14, 24, 0, 0, -1]], "183": [[17, 27, 0, 0, -1]], "206": [[16, 27, 0, 0, -1]], "212": [[14, 26, 0, 0, -1]], "250": [[17, 26, 0, 0, -1]], "256": [[17, 28, 0, 0, -1]], "259": [[15, 26, 0, 0, -1]], "272": [[17, 25, 0, 0, -1]], "273": [[14, 28, 0, 0, -1]], "275": [[14, 24, 0, 0, -1]], "286": [[12, 18, 0, 0, -1], [11, 20, 0, 0, -1]], "291": [[14, 28, 0, 0, -1]], "299": [[13, 25, 0, 0, -1]], "306": [[14, 26, 0, 0, -1]], "313": [[17, 25, 0, 0, -1]], "316": [[10, 21, 0, 0, -1]], "341": [[15, 27, 0, 0, -1]]},
    "expected_crt_sha256": "c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e",
    "expected_gated_count": 16,  # +1 final review (ah): sect232 meals>=3 gate
    "orphan_allow": [20, 98],
    # Measured uncovered signal sects under the qa_gaps/qa_signals
    # CODE_REs (Book-1 tunnel tokens); exact-match stale-allow is
    # enforced by both gates. Sects 28/320 keep their can_fire(
    # token and need no entry.
    "signal_nocode_allow": {
        "ammo": [1, 15, 62, 77, 112, 153, 175, 211, 275, 318, 341, 344],
        "meal": [305],
        "water": [1, 48, 50, 52, 94, 127, 139, 144, 149, 181, 185, 207, 246, 258, 280, 283, 284, 294, 297, 319, 335],
        "medikit": [27, 48, 106, 157, 207, 220, 234, 274, 283, 328, 330],
    },
    # Skill-sum / skill-compare RNT sects (decisions.log (m)/(q)):
    # the static 0-9 enumeration in qa_fuzz/qa_full cannot model
    # thresholds on RNT+skill totals, so these are manually
    # verified against the printed ranges and skipped by design.
    "rnt_mix_skip": [2, 26, 34, 40, 41, 42, 43, 55, 60, 63, 72, 87, 88, 89, 93, 101, 102, 108, 118, 124, 126, 131, 145, 150, 155, 157, 159, 161, 166, 172, 177, 178, 207, 211, 214, 227, 230, 233, 242, 252, 254, 261, 263, 268, 274, 284, 298, 308, 319, 333, 335, 336, 337, 338, 343, 349],  # Phase 1 sects plus Phase 2 skill-test tunnel sects
    # (decisions.log (t)): totals are RNT+skill / rounds / medikit
    # counts, not modelled by the static 0-9 pick enumeration.
    "mech_untodoed_allow": [1, 9, 22, 54, 62, 77, 111, 153, 174, 180, 205, 209, 342, 344],  # 342 false-positive + Phase 2 inert/deferred digit-keyword sects (t); 209 footnote digit+keyword hit; sect90 covered by fw_spend_medikit mech-code token; +final review (ah) predecessor-menu branches 9/54/62/77/111/153/180/344 (deduct-reminder prose, charged at menus 193/237)
    # Readability hard rule armed (decisions.log (i)): the draft
    # paginates >40-wrapped knots with // P1: stitches; any future
    # remainder must be allow-listed here with a decisions entry.
    "readability_fail": True,
    "readability_split_marker": "// P1: split long",
    "readability_allow": [],
    # Directed pins for the paged creation picker and the victory
    # chart (decisions.log (i)): substring presence in rules.ink /
    # in the victory-terminal knots.
    "rules_asserts": [
        "- (pack_page2)",
        "[Next page.]",
        "[Previous page.]",
        "=== fw_chart_items ===",
        "**Missile weapon: Pistol. 9mm ammunition:",
        "**Effective Stealth:",
        "VAR fw_last_combat_loss = 0",
        "Telescope",
        "=== fw_give_pack(code) ===",
        "=== fw_give_ammo(cal, n) ===",
        "=== fw_offer_drink ===",
        "=== fw_skill_test(pick, kind) ===",
        "VAR fw_p2_rounds = 0",
        "=== fw_allocate_skills ===",
        "=== fw_spend_medikit ===",
        "VAR fw_rounds_total",
        "fw_has_machete = 1",
        "medikit_units + n <= 12",
    ],
    "knot_asserts": [
        [17, "fw_victory_chart"],
        [350, "fw_victory_chart"],
        [117, "p2_loss = 10"],
        [72, "fw_skill_test(roll, 15)"],
        [45, "fw_spend_medikit"],
        [28, "fw_shoot(4)"],
        [216, "fw_give_pack(10)"],
        [44, "fw_spend_medikit"],
        [90, "fw_spend_medikit"],
        [133, "fw_spend_medikit"],
        [10, "roll + fw_end"],
        [10, "~ fw_end = fw_end - 3"],
        [118, "~ fw_end = fw_end - 3"],
        [263, "~ fw_end = fw_end - 4"],
        [25, "fw_combat_ignore_if_player_outdamaged"],
        [25, "combat_round_limit = 1"],
        [25, "fw_combat_first_eloss > fw_combat_first_gloss"],
        [97, "medikit_units < 1"],
        [16, "combat_rounds <= 3"],
        [32, "combat_rounds <= 4"],
        [64, "combat_rounds <= 3"],
        [81, "combat_rounds <= 3"],
        [259, "combat_rounds <= 4"],
        [286, "fw_rounds_total <= 7"],
        [275, "temp_cs_mod = -2"],
        [275, "fw_weapon_delay_rounds = 2"],
        [109, "fw_weapon_delay_rounds = 1"],
        [341, "fw_weapon_delay_rounds = 2"],
        [31, "backpack_items ? FlexibleSaw"],
        # Quiet hand-RNT (decisions.log (z)): silent markers are
        # pinned as an exact set (silent_rnt_marker_sects, final
        # review), and knot_asserts_absent below forbids the loud
        # pick line and the bold branch labels in the same knots.
        # Skill-test tunnel sect (decisions.log (aa)): silent-boring
        # like the hand sects above; prompt sentence must not print.
    ],
    "knot_asserts_ordered": [
        [10, "~ fw_end = fw_end - 3", "roll + fw_end"],
        [118, "~ fw_end = fw_end - 3", "fw_skill_test(roll, 16)"],
        [263, "~ fw_end = fw_end - 4", "fw_skill_test(roll, 2)"],
        [97, "medikit_units < 1", "~ temp roll = roll_rnt()"],
        [45, "fw_spend_medikit", "fw_end = fw_end - 1"],
        [275, "fw_weapon_delay_rounds = 2", "-> combat("],
    ],
    # Quiet hand-RNT negative pins (decisions.log (z)): in the
    # classified silent-boring hand sects neither the loud pick
    # nor any bold branch label may print. Sect89 pins ((aa))
    # likewise forbid the pick reports and the residual
    # add-your-total prompt sentence in that silent skill-test.
    "knot_asserts_absent": [
        [34, "**You pick"], [34, "**If"],
        [108, "**You pick"], [108, "**If"],
        [145, "**You pick"], [145, "**If"],
        [155, "**You pick"], [155, "**If"],
        [166, "**You pick"], [166, "**If"],
        [173, "**You pick"], [173, "**If"],
        [177, "**You pick"], [177, "**If"],
        [178, "**You pick"], [178, "**If"],
        [211, "**You pick"], [211, "**If"],
        [227, "**You pick"], [227, "**If"],
        [230, "**You pick"], [230, "**If"],
        [268, "**You pick"], [268, "**If"],
        [284, "**You pick"], [284, "**If"],
        [298, "**You pick"], [298, "**If"],
        [329, "**You pick"], [329, "**If"],
        [89, "**You pick"], [89, "**RNT pick"],
        [89, "make a note of the total"],
        [89, "Add your current ENDURANCE"],
    ],
    "choice_asserts": [
        [28, 190, "can_fire(4)"],
        [46, 339, "backpack_items ? Binoculars"],
        [53, 112, "missile_weapon_count() > 0"],
        [53, 25, "close_weapon_count() > 0"],
        [57, 193, "missile_weapon_count() > 0"],
        [67, 341, "fw_perception <= 4"],
        [114, 193, "missile_weapon_count() > 0"],
        [125, 341, "fw_perception <= 3"],
        [128, 107, "missile_weapon_count() > 0"],
        [239, 186, "backpack_items ? FlexibleSaw"],
        [239, 13, "backpack_items ? SignalFlare"],
        [281, 14, "missile_weapon_count() > 0"],
        [290, 132, "can_fire(1)"],
        [307, 237, "missile_weapon_count() > 0"],
        [309, 107, "missile_weapon_count() > 0"],
        [320, 190, "can_fire(3)"],
        [322, 107, "missile_weapon_count() > 0"],
    ],
    "danger_choices": {},  # measured (Danger!) census is 0 by deferred ruling (w); any future tag must pin here
    # --- qa_state_bfs / qa_ink_harness (Phase 3, decisions.log (v)) ---
    # BFS strict: fails on invariant violations, capped searches,
    # unallowed graph-only/unreachable sects, definite dead-ends and
    # static-check failures.  Expansion cap pin: 400000, well above
    # measured usage on the current build (see BFS INFO line), for
    # deliberate model changes, still far below the old default.
    "state_bfs_strict": True,
    "state_bfs_max_expansions": 400000,
    # Ruled graph-only sects (decisions.log (v)): the missile-free
    # else-branches of the missile_weapon_count() > 0 gates at sects
    # 51, 68, 70, 116, 203 (targets 212, 288, 238, 183, 71) plus sects
    # reachable only through sect71 (282, 306).  A sect x has-missile
    # product BFS ignoring every other condition cannot deliver a
    # missile-free state to those gates, so they are state-unreachable
    # in concrete play, not a model gap.
    "state_bfs_allow": [],  # final review (ah): ANY_FIRE gates make all 7 former allow sects state-reachable
    # Harness wired defaults (decisions.log (v)): advance policy,
    # constant RNT digit 5 variant, 300 prompted steps.
    "harness_steps": 300,
    "harness_rnt": 5,
    "harness_seed": 1,
    # Review round (decisions book03 (j) pattern): executed
    # probe families for tunnels this book carries.
    "harness_probe_extras": ["spend_medikit", "give_medikit", "refill_water", "shoot_n_kinds", "shoot_n_rounds", "skill_kinds", "take_pack", "shoot_n_max6", "combat_flags"],
    # Final review (ah): executed probes for the skill kinds this
    # book's chunks use (7/8/12/13/15 were unprobed), the combat-
    # flag ledger fields, strict BFS unknowns, and the sibling
    # sub-gates Books 2-4 already arm (nodigit/raw-choice/
    # presentation audits; measured clean on this book).
    "harness_skill_probe_kinds": [7, 8, 12, 13, 15],
    "harness_ledger_extra_fields": [["PR", "fw_p2_rounds", "p2_rounds"], ["CIF", "combat_ignore_first", "combat_ignore_first"], ["CIR", "fw_combat_ignore_rounds", "combat_ignore_rounds"], ["ELR", "fw_combat_evasion_last_round", "evasion_last"], ["WDL", "fw_weapon_delay_rounds", "weapon_delay"], ["CRL", "combat_round_limit", "round_limit"], ["CWL", "combat_win_at_limit", "win_at_limit"]],
    "state_bfs_strict_unknowns": True,
    "nodigit_scan": True,
    "mech_nodigit_allow": [],
    "raw_choice_many_max": 8,
    "raw_choice_many_allow": [],
    "presentation_audit_extra": True,
}

# Review round (book03 (k) shared QA hardening): fw_shoot_n
# charges through at most six fire_weapon blocks in this book.
QA['fw_shoot_n_max'] = 6
QA.setdefault('rules_asserts', []).append('n <= 6 and can_fire(kind) and p2_have >= p2_cost')

QA['harness_min_obs'] = 49
# Final review (ah): pin the executed probe-tag census (was
# count-free in Books 1-3; Book 4 already pins).
QA['harness_expected_tags'] = 63

# Final review (ah): exact-call knot pins backported to
# sibling scale (every distinct fw_* tunnel/function call
# instance per knot), coded entry-loss pins + counts
# (replacing the comment-marker pins), kind-formula
# pins, and **You pick absent pins for every silent-
# marker sect (marker set itself pinned below).
QA['knot_asserts'] += [[2, 'fw_skill_test(roll, 1)'], [5, 'fw_shoot(2)'], [13, 'fw_take_pack(6)'], [20, 'fw_give_pack(8)'], [23, 'fw_stealth_eff()'], [26, 'fw_skill_test(roll, 1)'], [29, 'fw_give_pack(11)'], [31, 'fw_take_all_weapons'], [40, 'fw_skill_test(roll, 1)'], [41, 'fw_skill_test(roll, 1)'], [42, 'fw_skill_test(roll, 10)'], [43, 'fw_skill_test(roll, 4)'], [45, 'fw_offer_drink'], [48, 'fw_take_all_pack'], [48, 'fw_take_all_weapons'], [50, 'fw_take_all_meals'], [55, 'fw_skill_test(roll, 12)'], [60, 'fw_skill_test(roll, 10)'], [63, 'fw_skill_test(roll, 3)'], [66, 'fw_give_medikit(2)'], [71, 'fw_stealth_eff()'], [72, 'fw_shoot_n(3, fw_p2_rounds)'], [73, 'fw_give_pack(5)'], [75, 'fw_offer_drink'], [86, 'fw_offer_drink'], [87, 'fw_skill_test(roll, 1)'], [88, 'fw_skill_test(roll, 1)'], [89, 'fw_skill_test(roll, 13)'], [93, 'fw_skill_test(roll, 3)'], [96, 'fw_stealth_eff()'], [98, 'fw_give_pack(8)'], [101, 'fw_shoot_n(1, fw_p2_rounds)'], [101, 'fw_skill_test(roll, 15)'], [102, 'fw_skill_test(roll, 1)'], [112, 'fw_offer_drink'], [118, 'fw_skill_test(roll, 16)'], [119, 'fw_give_ammo(1, 4)'], [119, 'fw_give_ammo(2, 4)'], [119, 'fw_give_drinks(3)'], [119, 'fw_give_medikit(3)'], [119, 'fw_give_missile(1)'], [119, 'fw_give_missile(4)'], [119, 'fw_give_pack(3)'], [119, 'fw_give_pack(9)'], [124, 'fw_skill_test(roll, 1)'], [126, 'fw_skill_test(roll, 3)'], [131, 'fw_shoot_n(2, fw_p2_rounds)'], [131, 'fw_skill_test(roll, 15)'], [136, 'fw_give_ammo(1, 3)'], [136, 'fw_give_missile(1)'], [138, 'fw_stealth_eff()'], [143, 'fw_give_ammo(1, 2)'], [143, 'fw_give_ammo(2, 2)'], [143, 'fw_give_drinks(3)'], [143, 'fw_give_medikit(3)'], [143, 'fw_give_missile(1)'], [143, 'fw_give_missile(4)'], [143, 'fw_give_pack(3)'], [143, 'fw_give_pack(9)'], [150, 'fw_offer_drink'], [150, 'fw_skill_test(roll, 7)'], [156, 'fw_offer_drink'], [157, 'fw_skill_test(roll, 14)'], [158, 'fw_give_pack(5)'], [159, 'fw_skill_test(roll, 1)'], [161, 'fw_skill_test(roll, 8)'], [162, 'fw_give_ammo(1, 12)'], [162, 'fw_give_missile(1)'], [163, 'fw_give_ammo(1, 20)'], [163, 'fw_give_ammo(1, 6)'], [163, 'fw_give_ammo(2, 6)'], [163, 'fw_give_close(1)'], [163, 'fw_give_drinks(2)'], [163, 'fw_give_meals(1)'], [163, 'fw_give_missile(1)'], [163, 'fw_give_missile(2)'], [163, 'fw_give_missile(4)'], [163, 'fw_give_pack(3)'], [163, 'fw_give_pack(4)'], [163, 'fw_give_pack(6)'], [163, 'fw_give_pack(8)'], [163, 'fw_offer_drink'], [166, 'fw_stealth_eff()'], [167, 'fw_stealth_eff()'], [172, 'fw_skill_test(roll, 3)'], [175, 'fw_give_drinks(3)'], [175, 'fw_give_meals(2)'], [175, 'fw_give_medikit(5)'], [175, 'fw_give_missile(1)'], [175, 'fw_give_missile(2)'], [175, 'fw_give_pack(2)'], [175, 'fw_give_pack(4)'], [177, 'fw_stealth_eff()'], [178, 'fw_stealth_eff()'], [179, 'fw_offer_drink'], [188, 'fw_stealth_eff()'], [193, 'fw_shoot(1)'], [193, 'fw_shoot(2)'], [193, 'fw_shoot(3)'], [193, 'fw_shoot(4)'], [195, 'fw_stealth_eff()'], [198, 'fw_offer_drink'], [202, 'fw_offer_drink'], [207, 'fw_skill_test(roll, 14)'], [208, 'fw_give_missile(3)'], [214, 'fw_skill_test(roll, 1)'], [216, 'fw_give_ammo(1, 12)'], [216, 'fw_give_ammo(3, 3)'], [216, 'fw_give_drinks(2)'], [216, 'fw_give_meals(3)'], [216, 'fw_give_medikit(2)'], [216, 'fw_offer_drink'], [222, 'fw_offer_drink'], [222, 'fw_offer_meal'], [226, 'fw_offer_drink'], [228, 'fw_give_close(2)'], [229, 'fw_stealth_eff()'], [231, 'fw_offer_drink'], [233, 'fw_shoot_n(4, fw_p2_rounds)'], [233, 'fw_skill_test(roll, 15)'], [234, 'fw_offer_drink'], [237, 'fw_shoot(1)'], [237, 'fw_shoot(2)'], [237, 'fw_shoot(3)'], [237, 'fw_shoot(4)'], [242, 'fw_skill_test(roll, 12)'], [242, 'fw_take_pack(5)'], [243, 'fw_shoot(1)'], [243, 'fw_shoot(2)'], [243, 'fw_shoot(3)'], [243, 'fw_shoot(4)'], [252, 'fw_skill_test(roll, 4)'], [254, 'fw_skill_test(roll, 1)'], [259, 'fw_take_missile(1)'], [260, 'fw_stealth_eff()'], [261, 'fw_shoot(1)'], [261, 'fw_shoot_n(1, fw_p2_rounds)'], [261, 'fw_skill_test(roll, 15)'], [263, 'fw_skill_test(roll, 2)'], [266, 'fw_offer_drink'], [269, 'fw_give_ammo(2, 3)'], [270, 'fw_offer_drink'], [274, 'fw_skill_test(roll, 14)'], [276, 'fw_take_pack(2)'], [279, 'fw_give_missile(3)'], [280, 'fw_take_all_meals'], [284, 'fw_stealth_eff()'], [288, 'fw_give_ammo(2, 3)'], [288, 'fw_give_missile(4)'], [292, 'fw_shoot(1)'], [292, 'fw_shoot(2)'], [292, 'fw_shoot(3)'], [292, 'fw_shoot(4)'], [295, 'fw_offer_meal'], [300, 'fw_take_all_weapons'], [303, 'fw_give_ammo(1, 3)'], [303, 'fw_give_ammo(1, 5)'], [303, 'fw_give_ammo(3, 2)'], [303, 'fw_give_drinks(1)'], [303, 'fw_give_meals(2)'], [303, 'fw_give_medikit(1)'], [303, 'fw_give_missile(1)'], [303, 'fw_give_pack(10)'], [308, 'fw_skill_test(roll, 1)'], [314, 'fw_offer_drink'], [319, 'fw_skill_test(roll, 8)'], [320, 'fw_shoot(3)'], [321, 'fw_give_ammo(2, 6)'], [321, 'fw_give_meals(2)'], [321, 'fw_give_medikit(3)'], [321, 'fw_give_missile(4)'], [321, 'fw_give_pack(1)'], [321, 'fw_give_pack(9)'], [321, 'fw_offer_drink'], [329, 'fw_stealth_eff()'], [332, 'fw_shoot(1)'], [332, 'fw_shoot(2)'], [332, 'fw_shoot(3)'], [332, 'fw_shoot(4)'], [333, 'fw_skill_test(roll, 1)'], [334, 'fw_give_missile(3)'], [335, 'fw_skill_test(roll, 3)'], [336, 'fw_skill_test(roll, 4)'], [337, 'fw_skill_test(roll, 3)'], [338, 'fw_skill_test(roll, 2)'], [343, 'fw_skill_test(roll, 10)'], [346, 'fw_offer_drink'], [348, 'fw_shoot(3)'], [349, 'fw_skill_test(roll, 3)'], [6, '~ fw_end = fw_end - 2'], [10, '~ fw_end = fw_end - 3'], [18, '~ fw_end = fw_end - 4'], [30, '~ fw_end = fw_end - 2'], [45, '~ fw_end = fw_end - 1'], [49, '~ fw_end = fw_end - 6'], [65, '~ fw_end = fw_end - 3'], [78, '~ fw_end = fw_end - 3'], [79, '~ fw_end = fw_end - 6'], [91, '~ fw_end = fw_end - 1'], [92, '~ fw_end = fw_end - 2'], [92, '~ fw_end = fw_end - 3'], [92, '~ fw_end = fw_end - 4'], [104, '~ fw_end = fw_end - 3'], [114, '~ fw_end = fw_end - 2'], [118, '~ fw_end = fw_end - 3'], [122, '~ fw_end = fw_end - 2'], [156, '~ fw_end = fw_end - 4'], [191, '~ fw_end = fw_end - 8'], [197, '~ fw_end = fw_end - 2'], [217, '~ fw_end = fw_end - 2'], [218, '~ fw_end = fw_end - 2'], [221, '~ fw_end = fw_end - 7'], [234, '~ fw_end = fw_end - 1'], [263, '~ fw_end = fw_end - 4'], [265, '~ fw_end = fw_end - 4'], [270, '~ fw_end = fw_end - 4'], [293, '~ fw_end = fw_end - 3'], [316, '~ fw_end = fw_end - 2'], [331, '~ fw_end = fw_end - 6'], [334, '~ fw_end = fw_end - 3']]
QA.setdefault('knot_asserts_counts', []).extend([[6, '~ fw_end = fw_end - 2', 1], [10, '~ fw_end = fw_end - 3', 1], [18, '~ fw_end = fw_end - 4', 1], [30, '~ fw_end = fw_end - 2', 1], [45, '~ fw_end = fw_end - 1', 1], [49, '~ fw_end = fw_end - 6', 1], [65, '~ fw_end = fw_end - 3', 1], [78, '~ fw_end = fw_end - 3', 1], [79, '~ fw_end = fw_end - 6', 1], [91, '~ fw_end = fw_end - 1', 1], [92, '~ fw_end = fw_end - 2', 1], [92, '~ fw_end = fw_end - 3', 1], [92, '~ fw_end = fw_end - 4', 1], [104, '~ fw_end = fw_end - 3', 1], [114, '~ fw_end = fw_end - 2', 1], [118, '~ fw_end = fw_end - 3', 1], [122, '~ fw_end = fw_end - 2', 1], [156, '~ fw_end = fw_end - 4', 1], [191, '~ fw_end = fw_end - 8', 1], [197, '~ fw_end = fw_end - 2', 1], [217, '~ fw_end = fw_end - 2', 1], [218, '~ fw_end = fw_end - 2', 1], [221, '~ fw_end = fw_end - 7', 1], [234, '~ fw_end = fw_end - 1', 1], [263, '~ fw_end = fw_end - 4', 1], [265, '~ fw_end = fw_end - 4', 1], [270, '~ fw_end = fw_end - 4', 1], [293, '~ fw_end = fw_end - 3', 1], [316, '~ fw_end = fw_end - 2', 1], [331, '~ fw_end = fw_end - 6', 1], [334, '~ fw_end = fw_end - 3', 1]])
QA['rules_asserts'] += ['{ kind == 1:\n    ~ p2_add = fw_shooting', '{ kind == 1:\n    {', '{ kind == 2:\n    {', '{ kind == 2:\n    ~ p2_add = fw_driving', '{ kind == 3:\n    {', '{ kind == 3:\n        {" "}**Fired {n} times: {p2_cost} rounds of 12-gauge ammunition used. 12-gauge ammunition: {ammo_12g}.**', '{ kind == 3:\n    ~ p2_add = fw_stealth_eff()', '{ kind == 3:\n    ~ p2_have = ammo_12g', '{ kind == 3:\n        {" "}**Fired: {p2_charged} rounds of 12-gauge ammunition used. 12-gauge ammunition: {ammo_12g}.**', '{ kind == 4:\n    ~ p2_have = ammo_762', '{ kind == 4:\n        {" "}**Fired {n} times: {p2_cost} rounds of 7.62mm ammunition used. 7.62mm ammunition: {ammo_762}.**', '{ kind == 4:\n    ~ p2_add = fw_perception', '{ kind == 4:\n    {', '{ kind == 4:\n        {" "}**Fired: {p2_charged} rounds of 7.62mm ammunition used. 7.62mm ammunition: {ammo_762}.**', '{ kind == 5:\n    ~ p2_add = fw_fieldcraft', '{ kind == 6:\n    ~ p2_add = fw_shooting + fw_stealth_eff()', '{ kind == 7:\n    ~ p2_add = fw_driving + fw_stealth_eff()', '{ kind == 8:\n    ~ p2_add = fw_fieldcraft + fw_perception', '{ kind == 9:\n    ~ p2_add = fw_driving + fw_perception', '{ kind == 10:\n    ~ p2_add = fw_stealth_eff() + fw_perception', '{ kind == 11:\n    ~ p2_add = fw_shooting + fw_perception', '{ kind == 12:\n    ~ p2_add = fw_fieldcraft + fw_stealth_eff()', '{ kind == 13:\n    ~ p2_add = fw_end + fw_stealth_eff()', '{ kind == 14:\n    ~ p2_add = medikit_units', '{ kind == 15:\n    ~ p2_add = fw_shooting + fw_p2_rounds', '{ kind == 16:\n    { fw_stealth_eff() >= 4:']
QA['knot_asserts_absent'] += [[2, '**You pick'], [10, '**You pick'], [13, '**You pick'], [26, '**You pick'], [40, '**You pick'], [41, '**You pick'], [42, '**You pick'], [43, '**You pick'], [55, '**You pick'], [60, '**You pick'], [63, '**You pick'], [72, '**You pick'], [87, '**You pick'], [88, '**You pick'], [93, '**You pick'], [97, '**You pick'], [101, '**You pick'], [102, '**You pick'], [118, '**You pick'], [124, '**You pick'], [126, '**You pick'], [131, '**You pick'], [137, '**You pick'], [150, '**You pick'], [157, '**You pick'], [159, '**You pick'], [161, '**You pick'], [165, '**You pick'], [172, '**You pick'], [207, '**You pick'], [210, '**You pick'], [214, '**You pick'], [233, '**You pick'], [238, '**You pick'], [242, '**You pick'], [252, '**You pick'], [254, '**You pick'], [261, '**You pick'], [263, '**You pick'], [274, '**You pick'], [287, '**You pick'], [308, '**You pick'], [319, '**You pick'], [333, '**You pick'], [335, '**You pick'], [336, '**You pick'], [337, '**You pick'], [338, '**You pick'], [340, '**You pick'], [343, '**You pick'], [349, '**You pick']]
QA['silent_rnt_marker_sects'] = [2, 10, 13, 26, 34, 40, 41, 42, 43, 55, 60, 63, 72, 87, 88, 89, 93, 97, 101, 102, 108, 118, 124, 126, 131, 137, 145, 150, 155, 157, 159, 161, 165, 166, 172, 173, 177, 178, 207, 210, 211, 214, 227, 230, 233, 238, 242, 252, 254, 261, 263, 268, 274, 284, 287, 298, 308, 319, 329, 333, 335, 336, 337, 338, 340, 343, 349]
# Final review: exact-match pin for fuzz softlock sects
# (measured empty across all presets; any future all-gated
# dead end in the stateful walk fails loud).
QA['fuzz_softlock_allow'] = []
# Final review: BFS skill-kind whitelist (kinds dispatched
# in this book's rules.ink).
QA['state_bfs_skill_kinds'] = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]
# Final review: exact multiplicity counts for tunnel-call
# knot pins (Book 4 shape; duplication must fail loud).
QA.setdefault('knot_asserts_counts', []).extend([[72, 'fw_skill_test(roll, 15)', 1], [45, 'fw_spend_medikit', 1], [28, 'fw_shoot(4)', 1], [216, 'fw_give_pack(10)', 1], [44, 'fw_spend_medikit', 1], [90, 'fw_spend_medikit', 1], [133, 'fw_spend_medikit', 1], [2, 'fw_skill_test(roll, 1)', 1], [5, 'fw_shoot(2)', 1], [13, 'fw_take_pack(6)', 1], [20, 'fw_give_pack(8)', 1], [26, 'fw_skill_test(roll, 1)', 1], [29, 'fw_give_pack(11)', 1], [31, 'fw_take_all_weapons', 1], [40, 'fw_skill_test(roll, 1)', 1], [41, 'fw_skill_test(roll, 1)', 1], [42, 'fw_skill_test(roll, 10)', 1], [43, 'fw_skill_test(roll, 4)', 1], [45, 'fw_offer_drink', 2], [48, 'fw_take_all_pack', 1], [48, 'fw_take_all_weapons', 1], [50, 'fw_take_all_meals', 1], [55, 'fw_skill_test(roll, 12)', 1], [60, 'fw_skill_test(roll, 10)', 1], [63, 'fw_skill_test(roll, 3)', 1], [66, 'fw_give_medikit(2)', 1], [72, 'fw_shoot_n(3, fw_p2_rounds)', 1], [73, 'fw_give_pack(5)', 1], [75, 'fw_offer_drink', 1], [86, 'fw_offer_drink', 1], [87, 'fw_skill_test(roll, 1)', 1], [88, 'fw_skill_test(roll, 1)', 1], [89, 'fw_skill_test(roll, 13)', 1], [93, 'fw_skill_test(roll, 3)', 1], [98, 'fw_give_pack(8)', 1], [101, 'fw_shoot_n(1, fw_p2_rounds)', 1], [101, 'fw_skill_test(roll, 15)', 1], [102, 'fw_skill_test(roll, 1)', 1], [112, 'fw_offer_drink', 1], [118, 'fw_skill_test(roll, 16)', 1], [119, 'fw_give_ammo(1, 4)', 1], [119, 'fw_give_ammo(2, 4)', 1], [119, 'fw_give_drinks(3)', 1], [119, 'fw_give_medikit(3)', 1], [119, 'fw_give_missile(1)', 1], [119, 'fw_give_missile(4)', 1], [119, 'fw_give_pack(3)', 1], [119, 'fw_give_pack(9)', 1], [124, 'fw_skill_test(roll, 1)', 1], [126, 'fw_skill_test(roll, 3)', 1], [131, 'fw_shoot_n(2, fw_p2_rounds)', 1], [131, 'fw_skill_test(roll, 15)', 1], [136, 'fw_give_ammo(1, 3)', 1], [136, 'fw_give_missile(1)', 1], [143, 'fw_give_ammo(1, 2)', 1], [143, 'fw_give_ammo(2, 2)', 1], [143, 'fw_give_drinks(3)', 1], [143, 'fw_give_medikit(3)', 1], [143, 'fw_give_missile(1)', 1], [143, 'fw_give_missile(4)', 1], [143, 'fw_give_pack(3)', 1], [143, 'fw_give_pack(9)', 1], [150, 'fw_offer_drink', 1], [150, 'fw_skill_test(roll, 7)', 1], [156, 'fw_offer_drink', 1], [157, 'fw_skill_test(roll, 14)', 1], [158, 'fw_give_pack(5)', 1], [159, 'fw_skill_test(roll, 1)', 1], [161, 'fw_skill_test(roll, 8)', 1], [162, 'fw_give_ammo(1, 12)', 1], [162, 'fw_give_missile(1)', 1], [163, 'fw_give_ammo(1, 20)', 1], [163, 'fw_give_ammo(1, 6)', 1], [163, 'fw_give_ammo(2, 6)', 1], [163, 'fw_give_close(1)', 1], [163, 'fw_give_drinks(2)', 1], [163, 'fw_give_meals(1)', 1], [163, 'fw_give_missile(1)', 1], [163, 'fw_give_missile(2)', 1], [163, 'fw_give_missile(4)', 1], [163, 'fw_give_pack(3)', 1], [163, 'fw_give_pack(4)', 1], [163, 'fw_give_pack(6)', 1], [163, 'fw_give_pack(8)', 1], [163, 'fw_offer_drink', 1], [172, 'fw_skill_test(roll, 3)', 1], [175, 'fw_give_drinks(3)', 1], [175, 'fw_give_meals(2)', 1], [175, 'fw_give_medikit(5)', 1], [175, 'fw_give_missile(1)', 1], [175, 'fw_give_missile(2)', 1], [175, 'fw_give_pack(2)', 1], [175, 'fw_give_pack(4)', 1], [179, 'fw_offer_drink', 1], [193, 'fw_shoot(1)', 1], [193, 'fw_shoot(2)', 1], [193, 'fw_shoot(3)', 1], [193, 'fw_shoot(4)', 1], [198, 'fw_offer_drink', 1], [202, 'fw_offer_drink', 1], [207, 'fw_skill_test(roll, 14)', 1], [208, 'fw_give_missile(3)', 1], [214, 'fw_skill_test(roll, 1)', 1], [216, 'fw_give_ammo(1, 12)', 1], [216, 'fw_give_ammo(3, 3)', 1], [216, 'fw_give_drinks(2)', 1], [216, 'fw_give_meals(3)', 1], [216, 'fw_give_medikit(2)', 1], [216, 'fw_offer_drink', 1], [222, 'fw_offer_drink', 2], [222, 'fw_offer_meal', 1], [226, 'fw_offer_drink', 1], [228, 'fw_give_close(2)', 1], [231, 'fw_offer_drink', 1], [233, 'fw_shoot_n(4, fw_p2_rounds)', 1], [233, 'fw_skill_test(roll, 15)', 1], [234, 'fw_offer_drink', 2], [237, 'fw_shoot(1)', 1], [237, 'fw_shoot(2)', 1], [237, 'fw_shoot(3)', 1], [237, 'fw_shoot(4)', 1], [242, 'fw_skill_test(roll, 12)', 1], [242, 'fw_take_pack(5)', 1], [243, 'fw_shoot(1)', 1], [243, 'fw_shoot(2)', 1], [243, 'fw_shoot(3)', 1], [243, 'fw_shoot(4)', 1], [252, 'fw_skill_test(roll, 4)', 1], [254, 'fw_skill_test(roll, 1)', 1], [259, 'fw_take_missile(1)', 1], [261, 'fw_shoot(1)', 1], [261, 'fw_shoot_n(1, fw_p2_rounds)', 1], [261, 'fw_skill_test(roll, 15)', 1], [263, 'fw_skill_test(roll, 2)', 1], [266, 'fw_offer_drink', 1], [269, 'fw_give_ammo(2, 3)', 1], [270, 'fw_offer_drink', 1], [274, 'fw_skill_test(roll, 14)', 1], [276, 'fw_take_pack(2)', 1], [279, 'fw_give_missile(3)', 1], [280, 'fw_take_all_meals', 1], [288, 'fw_give_ammo(2, 3)', 1], [288, 'fw_give_missile(4)', 1], [292, 'fw_shoot(1)', 1], [292, 'fw_shoot(2)', 1], [292, 'fw_shoot(3)', 1], [292, 'fw_shoot(4)', 1], [295, 'fw_offer_meal', 1], [300, 'fw_take_all_weapons', 1], [303, 'fw_give_ammo(1, 3)', 1], [303, 'fw_give_ammo(1, 5)', 1], [303, 'fw_give_ammo(3, 2)', 1], [303, 'fw_give_drinks(1)', 1], [303, 'fw_give_meals(2)', 1], [303, 'fw_give_medikit(1)', 1], [303, 'fw_give_missile(1)', 1], [303, 'fw_give_pack(10)', 1], [308, 'fw_skill_test(roll, 1)', 1], [314, 'fw_offer_drink', 1], [319, 'fw_skill_test(roll, 8)', 1], [320, 'fw_shoot(3)', 2], [321, 'fw_give_ammo(2, 6)', 1], [321, 'fw_give_meals(2)', 1], [321, 'fw_give_medikit(3)', 1], [321, 'fw_give_missile(4)', 1], [321, 'fw_give_pack(1)', 1], [321, 'fw_give_pack(9)', 1], [321, 'fw_offer_drink', 1], [332, 'fw_shoot(1)', 1], [332, 'fw_shoot(2)', 1], [332, 'fw_shoot(3)', 1], [332, 'fw_shoot(4)', 1], [333, 'fw_skill_test(roll, 1)', 1], [334, 'fw_give_missile(3)', 1], [335, 'fw_skill_test(roll, 3)', 1], [336, 'fw_skill_test(roll, 4)', 1], [337, 'fw_skill_test(roll, 3)', 1], [338, 'fw_skill_test(roll, 2)', 1], [343, 'fw_skill_test(roll, 10)', 1], [346, 'fw_offer_drink', 1], [348, 'fw_shoot(3)', 1], [349, 'fw_skill_test(roll, 3)', 1]])
