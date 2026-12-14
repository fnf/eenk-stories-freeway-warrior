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
    "mech_code_re": r"fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(|fw_last_combat_loss|fw_combat_end_before|fw_give_pack\(|fw_take_pack\(|fw_give_close\(|fw_take_close\(|fw_give_missile\(|fw_take_missile\(|fw_take_all_weapons|fw_take_all_pack|fw_give_meals\(|fw_take_all_meals|fw_give_medikit\(|fw_give_drinks\(|fw_refill_water|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\(|fw_offer_meal|fw_offer_drink|fw_offer_medikit|fw_skill_test\(|fw_p2_rounds",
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
    "expected_image_markers": 67,
    "expected_image_files": 31,  # unique referenced files (qa_full census)
    "expected_terminals": [17, 19, 35, 47, 52, 80, 106, 121, 148, 151, 236, 241, 258, 282, 283, 301, 323, 324, 326, 330, 345, 350],
    "expected_combat_params": {"16": [[12, 32, 0, 0, -1]], "25": [[18, 11, 0, 0, -1]], "30": [[17, 28, 0, 0, -1]], "32": [[15, 26, 0, 0, -1]], "56": [[14, 28, 0, 0, -1]], "64": [[12, 32, 0, 0, -1]], "81": [[14, 24, 0, 0, -1]], "83": [[16, 25, 0, 0, -1]], "84": [[10, 21, 0, 0, -1]], "109": [[14, 24, 0, 0, -1]], "115": [[15, 26, 0, 0, -1]], "122": [[17, 25, 0, 0, -1]], "129": [[16, 25, 0, 0, -1]], "130": [[14, 26, 0, 0, -1]], "141": [[15, 25, 0, 0, -1]], "142": [[14, 24, 0, 0, -1]], "183": [[17, 27, 0, 0, -1]], "206": [[16, 27, 0, 0, -1]], "212": [[14, 26, 0, 0, -1]], "250": [[17, 26, 0, 0, -1]], "256": [[17, 28, 0, 0, -1]], "259": [[15, 26, 0, 0, -1]], "272": [[17, 25, 0, 0, -1]], "273": [[14, 28, 0, 0, -1]], "275": [[14, 24, 0, 0, -1]], "286": [[12, 18, 0, 0, -1], [11, 20, 0, 0, -1]], "291": [[14, 28, 0, 0, -1]], "299": [[13, 25, 0, 0, -1]], "306": [[14, 26, 0, 0, -1]], "313": [[17, 25, 0, 0, -1]], "316": [[10, 21, 0, 0, -1]], "341": [[15, 27, 0, 0, -1]]},
    "expected_crt_sha256": "c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e",
    "expected_gated_count": 15,
    "orphan_allow": [20, 98],
    # Phase 2 signal verdicts (decisions.log (t)): every uncovered
    # signal sect below is coded via a Phase 2 tunnel (its regex
    # token lives in rules.ink, not the sect knot), inert, or
    # deferred per book01/tools/verdicts_p2.json. Sects 28/320 keep
    # their can_fire( token and need no entry.
    "signal_nocode_allow": {
        "ammo": [1, 5, 15, 51, 62, 68, 70, 77, 112, 116, 119, 136, 143, 153, 162, 163, 175, 203, 211, 216, 261, 262, 269, 275, 290, 303, 318, 321, 341, 344, 348],
        "meal": [163, 175, 216, 222, 232, 295, 303, 305, 321],
        "water": [1, 45, 48, 50, 52, 75, 86, 94, 112, 119, 127, 139, 143, 144, 149, 150, 156, 163, 175, 179, 181, 185, 198, 202, 207, 216, 222, 226, 231, 234, 246, 258, 266, 270, 280, 283, 284, 294, 297, 303, 314, 319, 321, 335, 346],
        "medikit": [27, 44, 45, 48, 66, 90, 97, 106, 119, 133, 143, 157, 175, 207, 216, 220, 234, 270, 274, 283, 303, 321, 328, 330],
    },
    # Skill-sum / skill-compare RNT sects (decisions.log (m)/(q)):
    # the static 0-9 enumeration in qa_fuzz/qa_full cannot model
    # thresholds on RNT+skill totals, so these are manually
    # verified against the printed ranges and skipped by design.
    "rnt_mix_skip": [2, 26, 34, 40, 41, 42, 43, 55, 60, 63, 72, 87, 88, 89, 93, 101, 102, 108, 118, 124, 126, 131, 145, 150, 155, 157, 159, 161, 166, 172, 177, 178, 207, 211, 214, 227, 233, 242, 252, 254, 261, 263, 268, 274, 284, 298, 308, 319, 333, 335, 336, 337, 338, 343, 349],  # Phase 1 sects plus Phase 2 skill-test tunnel sects
    # (decisions.log (t)): totals are RNT+skill / rounds / medikit
    # counts, not modelled by the static 0-9 pick enumeration.
    "mech_untodoed_allow": [342, 1, 22, 174, 205],  # +sect1 inert-verdict digit-keyword hit  # 342 false-positive + Phase 2 inert/deferred digit-keyword sects, decisions.log (t)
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
    ],
    "knot_asserts": [
        [17, "fw_victory_chart"],
        [350, "fw_victory_chart"],
        [117, "p2_loss = 10"],
        [72, "fw_skill_test(roll, 15)"],
        [45, "fw_offer_medikit"],
        [28, "fw_shoot(4)"],
        [216, "fw_give_pack(10)"],
    ],
    # --- qa_state_bfs / qa_ink_harness (Phase 3, decisions.log (v)) ---
    # BFS strict: fails on invariant violations, capped searches,
    # unallowed graph-only/unreachable sects, definite dead-ends and
    # static-check failures.  Expansion cap pin: measured 38110
    # expansions in ~1s (2026-12-14); 400000 is ~10x headroom for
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
    "state_bfs_allow": [71, 183, 212, 238, 282, 288, 306],
    # Harness wired defaults (decisions.log (v)): advance policy,
    # constant RNT digit 5 variant, 300 prompted steps.
    "harness_steps": 300,
    "harness_rnt": 5,
    "harness_seed": 1,
}
