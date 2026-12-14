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
    "mech_code_re": r"fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(",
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
    "expected_rnt_knots": 54,
    "expected_combat_list": [16, 25, 30, 32, 56, 64, 81, 83, 84, 109, 115, 122, 129, 130, 141, 142, 183, 206, 212, 250, 256, 259, 272, 273, 275, 286, 291, 299, 306, 313, 316, 341],
    "expected_rnt_list": [2, 10, 13, 26, 40, 41, 42, 43, 55, 60, 63, 72, 87, 88, 89, 92, 93, 97, 101, 102, 117, 118, 124, 126, 131, 137, 150, 157, 159, 161, 165, 172, 207, 210, 214, 233, 238, 242, 252, 254, 261, 263, 274, 287, 308, 319, 333, 335, 336, 337, 338, 340, 343, 349],
    "expected_image_markers": 67,
    "expected_image_files": 31,  # unique referenced files (qa_full census)
    "expected_terminals": [17, 19, 35, 47, 52, 80, 106, 121, 148, 151, 236, 241, 258, 282, 283, 301, 323, 324, 326, 330, 345, 350],
    "expected_combat_params": {"16": [[12, 32, 0, 0, -1]], "25": [[18, 11, 0, 0, -1]], "30": [[17, 28, 0, 0, -1]], "32": [[15, 26, 0, 0, -1]], "56": [[14, 28, 0, 0, -1]], "64": [[12, 32, 0, 0, -1]], "81": [[14, 24, 0, 0, -1]], "83": [[16, 25, 0, 0, -1]], "84": [[10, 21, 0, 0, -1]], "109": [[14, 24, 0, 0, -1]], "115": [[15, 26, 0, 0, -1]], "122": [[17, 25, 0, 0, -1]], "129": [[16, 25, 0, 0, -1]], "130": [[14, 26, 0, 0, -1]], "141": [[15, 25, 0, 0, -1]], "142": [[14, 24, 0, 0, -1]], "183": [[17, 27, 0, 0, -1]], "206": [[16, 27, 0, 0, -1]], "212": [[14, 26, 0, 0, -1]], "250": [[17, 26, 0, 0, -1]], "256": [[17, 28, 0, 0, -1]], "259": [[15, 26, 0, 0, -1]], "272": [[17, 25, 0, 0, -1]], "273": [[14, 28, 0, 0, -1]], "275": [[14, 24, 0, 0, -1]], "286": [[12, 18, 0, 0, -1], [11, 20, 0, 0, -1]], "291": [[14, 28, 0, 0, -1]], "299": [[13, 25, 0, 0, -1]], "306": [[14, 26, 0, 0, -1]], "313": [[17, 25, 0, 0, -1]], "316": [[10, 21, 0, 0, -1]], "341": [[15, 27, 0, 0, -1]]},
    "expected_crt_sha256": "c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e",
    "expected_gated_count": 2,
    "orphan_allow": [20, 98],
    "signal_nocode_allow": {},
    "mech_untodoed_allow": [342],  # Phase 1 draft gap, decisions.log (g)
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
    ],
    "knot_asserts": [
        [17, "fw_victory_chart"],
        [350, "fw_victory_chart"],
    ],
}
