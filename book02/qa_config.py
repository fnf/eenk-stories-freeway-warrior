# QA config for Freeway Warrior Book 2 (data only).
# Phase 4: every pin below is measured from this book's generated
# chunks/rules (decisions.log (g)); changing any count, list or
# token requires a deliberate pin update with a decisions entry.
# Absent pins are INFO-only in the gates, never silently assumed.
QA = {
    "book": "02",
    "label_digit_re": r"(?i)\bsection\s+\d+\b|\bsect\.?\s*\d+\b|\b(?:turn|go|move|proceed|head)\s+to\s+\d+\b",
    "combat_call_re": r"->\s*combat\(",
    # No capped-combat variant in this series; the pattern is kept so
    # qa_full's evade-max gate runs (it can only match a variant call
    # that does not exist here).
    "capped_re": r'combat_capped\(\s*"[^"]*"\s*,\s*\d+\s*,\s*\d+\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)',
    "mech_kw_re": r"endurance|combat skill|random number|driving|shooting|field craft|stealth|perception|meals?|water|drink|medi-kit|ammunition|rounds?\b",
    # Series tunnel tokens plus this book's Phase 3/4 tunnels
    # (Leviathan give/drop, ignore-rounds flags, delayed temp-mod
    # start, canteen-emptying and END-restore tunnels): a sect
    # carrying one is mechanic-coded by construction.
    "mech_code_re": r"fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(|fw_last_combat_loss|fw_combat_end_before|fw_give_pack\(|fw_take_pack\(|fw_give_close\(|fw_take_close\(|fw_give_missile\(|fw_take_missile\(|fw_take_all_weapons|fw_take_all_pack|fw_give_meals\(|fw_take_all_meals|fw_give_medikit\(|fw_give_drinks\(|fw_refill_water|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\(|fw_offer_meal|fw_offer_drink|fw_offer_medikit|fw_skill_test\(|fw_p2_rounds|fw_spend_medikit|fw_weapon_delay_rounds|fw_rounds_total|fw_combat_first_gloss|fw_combat_first_eloss|fw_combat_ignore_if_player_outdamaged|fw_give_leviathan|fw_drop_leviathan|fw_combat_ignore_rounds|fw_combat_ignore_enemy_rounds|temp_cs_mod_start_round|fw_stealth_extra_penalty|fw_empty_canteen|fw_restore_end",
    # Combat model gates (qa_montecarlo / qa_fuzz use the Freeway
    # ratio model; there is no legacy branch any more).
    "fw_combat_model": True,
    "montecarlo_enabled": True,
    "exploit_cycles_strict": True,
    "crt_path": "../engine/crt.ink",
    # Measured Phase 4 pins (decisions.log (g)).
    "expected_combat_knots": 20,
    "expected_combat_blocks": 20,
    "expected_rnt_knots": 56,
    "expected_combat_list": [21, 119, 136, 140, 157, 158, 163, 166, 186, 212, 240, 242, 255, 256, 264, 286, 302, 335, 337, 339],
    "expected_rnt_list": [2, 6, 7, 13, 20, 24, 37, 40, 43, 55, 65, 70, 72, 77, 79, 84, 86, 93, 95, 113, 116, 118, 131, 154, 159, 164, 165, 180, 181, 202, 209, 214, 217, 219, 224, 228, 229, 236, 246, 254, 272, 276, 289, 290, 299, 306, 307, 310, 311, 316, 317, 323, 326, 340, 347, 349],
    "expected_image_markers": 50,
    "expected_image_files": 31,  # unique referenced files (qa_full census)
    "expected_terminals": [14, 31, 39, 74, 117, 127, 151, 170, 174, 182, 192, 198, 203, 235, 247, 262, 263, 273, 278, 297, 298, 322, 350],
    "expected_combat_params": {"21": [[18, 26, 0, 0, -1]], "119": [[16, 25, 0, 0, -1]], "136": [[15, 24, 0, 0, -1]], "140": [[7, 19, 0, 0, -1]], "157": [[15, 25, 0, 0, -1]], "158": [[11, 16, 0, 0, -1]], "163": [[18, 27, 0, 0, -1]], "166": [[16, 27, 0, 0, -1]], "186": [[15, 24, 0, 0, -1]], "212": [[16, 25, 0, 0, -1]], "240": [[15, 23, 0, 0, -1]], "242": [[18, 27, 0, 0, -1]], "255": [[11, 16, 0, 0, -1]], "256": [[16, 24, 0, 0, -1]], "264": [[16, 25, 0, 0, -1]], "286": [[11, 23, 0, 0, -1]], "302": [[12, 25, 1, 0, -1]], "335": [[19, 26, 0, 0, -1]], "337": [[15, 24, 0, 0, -1]], "339": [[15, 26, 0, 0, -1]]},
    "expected_crt_sha256": "c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e",
    "expected_gated_count": 26,  # review round: +349 weapon menu, +139 erase-one menu, +267/+150 item gates
    # Round-2 raw-choice gate (qa_full CHOICE_RAW): sect139's
    # erase-one menu is the one pinned >8 raw '+' knot (17 legs
    # at round-1 codes 1-16 + take-nothing; 18 with code 17).
    "raw_choice_many_max": 8,
    "raw_choice_many_allow": [139],
    # Graph-orphan cluster measured in the draft graph: sect52 is
    # the sect129 puzzle-answer confirmation sect (entered in
    # print by answer number, no incoming divert) and sect300 is
    # reachable only through sect52.
    "orphan_allow": [52, 300],
    # Measured uncovered signal sects under the qa_gaps/qa_signals
    # CODE_REs; exact-match stale-allow is enforced by both gates.
    # Reason groups (decisions.log (g)):
    # ammo: missile gates already coded (8, 148, 177, 200, 268,
    #   282) and coded sufficiency gates (225, 301); combat-generic
    #   mentions with coded ignore-rounds sub-mechanics (157, 158,
    #   255, 286) or temp-mod (21); Kate-kept or enemy ammunition
    #   (36, 71, 194, 235, 244, 272); ammunition-chest scenery
    #   (198, 219); verdict-deferred deductions (78/144 give-to-Kate
    #   amounts, 328 unspecified firing kind; review round
    #   coded the predecessor-charged deductions at 18/19/176/
    #   197/292/318 and the give-all deduction at 229).
    # meal: enemy/shared-meal mentions only (12, 58, 111, 216, 296).
    # water: river/watercourse scenery (25, 42, 154, 194, 205,
    #   211, 252, 290, 312, 317); Kate-kept canteen mentions
    #   (18, 36, 71); enemy canteen mention (175); few-drops
    #   mention with no Drink erase (44); empty-canteen loot, zero
    #   drinks (204); food-and-water END restores coded as restores
    #   with no drink gained or spent (260, 321).
    # medikit: gates already coded (83, 333), medikit-count skill
    #   total coded in the tunnel (202), plain mentions (155, 270),
    #   verdict-deferred erase fallbacks (207, 227).
    "signal_nocode_allow": {
        "ammo": [8, 18, 21, 36, 71, 78, 144, 148, 157, 158, 177, 194, 198, 200, 219, 225, 235, 244, 255, 268, 272, 282, 286, 301, 328],
        "meal": [12, 58, 111, 216, 296],
        "water": [18, 25, 36, 42, 44, 71, 154, 175, 194, 204, 205, 211, 252, 260, 290, 312, 317, 321],
        "medikit": [83, 155, 202, 207, 227, 270, 333],
    },
    # RNT sects whose printed condition is on a pick+skill /
    # pick+rounds / pick+medikit-count total, or a pick-vs-skill
    # compare (verdicts_p2 skill_rnt rows, the sect65 rounds loop,
    # and the P1 hand sects): the static 0-9 enumeration in
    # qa_fuzz/qa_full cannot model those totals, so they are
    # manually verified against the printed ranges and skipped
    # by design. The remaining RNT sects are pure picks.
    "rnt_mix_skip": [2, 7, 13, 20, 40, 43, 55, 65, 70, 72, 77, 79, 84, 86, 93, 95, 116, 118, 131, 154, 159, 164, 165, 181, 202, 209, 214, 217, 219, 224, 228, 246, 254, 272, 276, 289, 299, 306, 307, 310, 316, 323, 326, 347, 349],
    # Digit+keyword prose hits with no chart instruction (no TODO,
    # no mech-code after the Phase 4 token updates), grouped in
    # decisions.log (g): false-positive co-occurrences (1, 16, 66,
    # 90, 99, 167, 199, 291, 309), the puzzle-answer orphan sect
    # (52), enemy-weapon terminal prose (235, 263), and the
    # sect318 relevant-rounds deduction (charged at sect307;
    # the prose co-occurrence remains in the knot).
    "mech_untodoed_allow": [1, 16, 52, 66, 90, 99, 167, 199, 235, 263, 291, 309, 318],
    # Readability hard rule armed: the draft paginates
    # >40-wrapped knots with // P1: stitches; any future remainder
    # must be allow-listed here with a decisions entry.
    "readability_fail": True,
    "readability_split_marker": "// P1: split long",
    "readability_allow": [],
    # Directed pins for the paged creation picker, the veteran
    # wizard, the victory chart and this book's tunnels:
    # substring presence in rules.ink / in the named knots.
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
        # Veteran wizard asserts: entry chooser, both character
        # tunnels, and stepper/toggle maxima guards.
        "[New hero.]",
        "[Veteran hero.]",
        "=== veteran_character ===",
        "=== new_character_new ===",
        "=== new_character ===",
        "ammo_pouch_weighted() < 40",
        "backpack_count() < 10",
        "missile_weapon_count() < 3",
        "close_weapon_count() < 2",
        # Book 2 item tunnels (LIST codes 11-14) and Phase 4
        # tunnels / skill kind 17.
        "WeldingTorch",
        "LeviathanMissile",
        "=== fw_give_leviathan ===",
        "=== fw_drop_leviathan ===",
        "=== fw_empty_canteen ===",
        "=== fw_restore_end(n) ===",
        "p2_add = fw_driving + fw_shooting",
        # Review round: veteran stepper numbers, Book-2 tunnel
        # bodies, LIST codes 15/16 enumeration.
        "~ fw_skill_points_left = 4",
        "fw_cs > 19",
        "fw_end_max > 29",
        "medikit_units > 12",
        "water_drinks > 4",
        "ammo_762 + vet_add > 20",
        "ammo_12g + vet_add > 10",
        "fw_stealth_extra_penalty = 2",
        "fw_stealth_extra_penalty = 0",
        "p2_add = fw_end + fw_stealth_eff()",
        "p2_add = fw_shooting + fw_p2_weapon_adj",
        "backpack_items ? WeldingTorch",
        "backpack_items ? BoltCutters",
        "backpack_items ? FireExtinguisher",
        # Round 2: code 17 Box of Matches (LIST binding code<->name,
        # give/take/take-all enumeration), loud take guards,
        # restore actual-delta line, medikit spent branch, veteran
        # Water/Medi-kit only-X-fit lines, creation combat-flag reset.
        "backpack_items ? BoxOfMatches",
        "LIST BackpackItems = SolarTorch, HEGrenade, Binoculars, Compass, CBRadio, SignalFlare, FlexibleSaw, GeigerCounter, Rope, Telescope, WeldingTorch, Oxyacetylene, Siren, LeviathanMissile, BoltCutters, FireExtinguisher, BoxOfMatches",
        "code == 17:",
        "Box of Matches taken. Backpack:",
        "Box of Matches not carried: nothing removed.",
        "Hunting Knife not carried: nothing removed.",
        "Pistol not carried: nothing removed.",
        "ENDURANCE restored by {fw_end - p2_before}",
        "p2_spent == 1",
        "Only {water_drinks - fw_vet_before} more Water drinks fit",
        "Only {medikit_units - fw_vet_before} more Medi-kit units fit",
        "~ clear_combat_flags()",
    ],
    "knot_asserts": [
        [350, "fw_victory_chart"],
        # P1 entry losses (before the roll or the combat).
        [55, "~ fw_end = fw_end - 6"],
        [86, "~ fw_end = fw_end - 3"],
        [209, "~ fw_end = fw_end - 2"],
        [119, "~ fw_end = fw_end - 1"],
        [186, "~ fw_end = fw_end - 3"],
        [256, "~ fw_end = fw_end - 2"],
        # P1 round-count win gates.
        [140, "combat_rounds <= 4"],
        [158, "combat_rounds <= 4"],
        [255, "combat_rounds <= 4"],
        [240, "combat_rounds <= 3"],
        [335, "combat_rounds <= 7"],
        # Temp/weapon-delay and ignore-first modifiers.
        [21, "temp_cs_mod_rounds = 2"],
        [166, "temp_cs_mod_start_round = 3"],
        [302, "combat_ignore_first = 1"],
        [119, "fw_weapon_delay_rounds = 2"],
        # P2 ignore-rounds windows (player sects 158/255/286,
        # enemy side sect157).
        [157, "fw_combat_ignore_enemy_rounds = 2"],
        [158, "fw_combat_ignore_rounds = 2"],
        [255, "fw_combat_ignore_rounds = 2"],
        [286, "fw_combat_ignore_rounds = 2"],
        # Coded nav/sufficiency gates.
        [83, "medikit_units >= 1"],
        [225, "ammo_9mm >= 12"],
        [301, "ammo_12g >= 1"],
        # P1 silent hand-RNT sects (negative pins below).
        [20, "fw_skill_test(roll, 9)"],
        [43, "fw_skill_test(roll, 6)"],
        [95, "fw_skill_test(roll, 13)"],
        [306, "fw_skill_test(roll, 9)"],
        [310, "fw_skill_test(roll, 2)"],
        # P1 loud hand-RNT loss sects (pick prints, 0 counts as 10).
        [246, "You pick {roll}"],
        [246, "p1_loss = p1_loss + 1"],
        [272, "You pick {roll}"],
        # Skill-test totals incl. Phase 4 sects (217 kind 13,
        # 307 kind 17, 202 medikit-count kind 14, 65 rounds kind 15).
        [217, "fw_skill_test(roll, 13)"],
        [307, "fw_skill_test(roll, 17)"],
        [202, "fw_skill_test(roll, 14)"],
        [65, "fw_skill_test(roll, 15)"],
        # Phase 4 bursts menu, canteen-emptying and restores.
        [279, "fw_shoot_n(2, fw_p2_rounds)"],
        [313, "fw_empty_canteen"],
        [150, "fw_restore_end(3)"],
        [260, "fw_restore_end(3)"],
        [321, "fw_restore_end(2)"],
        # Phase 4 threshold diverts (representative pins).
        [45, "fw_end + fw_stealth_eff() <= 14"],
        [259, "fw_fieldcraft + fw_perception <= 7"],
        [332, "fw_end + fw_shooting <= 22"],
        [105, "fw_end + fw_perception <= 24"],
        # Phase 4 loot Meal/Drink gains (representative pins).
        [18, "fw_give_meals(1)"],
        [23, "fw_give_meals(5)"],
        [23, "fw_give_drinks(3)"],
        [239, "fw_give_meals(8)"],
        # Phase 4 pick-one offer menus.
        [80, "Take 9 rounds of 9mm ammunition."],
        [308, "Take the Machine Pistol."],
        # Leviathan pickups (sect120 drops it and re-clears).
        [157, "fw_give_leviathan"],
        [328, "fw_give_leviathan"],
        [120, "fw_drop_leviathan"],
        # Review round pins: entry-loss amounts.
        [55, "fw_end = fw_end - 6"],
        [86, "fw_end = fw_end - 3"],
        [209, "fw_end = fw_end - 2"],
        [119, "fw_end = fw_end - 1"],
        [186, "fw_end = fw_end - 3"],
        [256, "fw_end = fw_end - 2"],
        # Review round: skill-test kind + first threshold
        # for every remaining skill_rnt sect (P1 hand incl.).
        [2, "fw_skill_test(roll, 10)"],
        [2, "{fw_skill_test_total <= 10:"],
        [7, "fw_skill_test(roll, 4)"],
        [7, "{fw_skill_test_total <= 11:"],
        [13, "fw_skill_test(roll, 10)"],
        [13, "{fw_skill_test_total <= 12:"],
        [20, "fw_skill_test(roll, 9)"],
        [20, "- fw_skill_test_total <= 10:"],
        [40, "fw_skill_test(roll, 13)"],
        [40, "{fw_skill_test_total <= 18:"],
        [43, "fw_skill_test(roll, 6)"],
        [43, "- fw_skill_test_total <= 8:"],
        [55, "fw_skill_test(roll, 4)"],
        [55, "{fw_skill_test_total <= 11:"],
        [70, "fw_skill_test(roll, 2)"],
        [70, "- fw_skill_test_total <= 4:"],
        [72, "fw_skill_test(roll, 2)"],
        [72, "{fw_skill_test_total <= 4:"],
        [77, "fw_skill_test(roll, 1)"],
        [77, "{fw_skill_test_total <= 6:"],
        [79, "fw_skill_test(roll, 3)"],
        [79, "{fw_skill_test_total <= 7:"],
        [84, "fw_skill_test(roll, 1)"],
        [84, "{fw_skill_test_total <= 7:"],
        [86, "fw_skill_test(roll, 10)"],
        [86, "{fw_skill_test_total <= 13:"],
        [93, "fw_skill_test(roll, 3)"],
        [93, "{fw_skill_test_total <= 8:"],
        [95, "fw_skill_test(roll, 13)"],
        [95, "{fw_skill_test_total <= 19:"],
        [116, "fw_skill_test(roll, 1)"],
        [116, "{fw_skill_test_total <= 3:"],
        [118, "fw_skill_test(roll, 9)"],
        [118, "{fw_skill_test_total <= 13:"],
        [131, "fw_skill_test(roll, 4)"],
        [131, "{fw_skill_test_total <= 8:"],
        [154, "fw_skill_test(roll, 13)"],
        [154, "{fw_skill_test_total <= 28:"],
        [159, "fw_skill_test(roll, 3)"],
        [159, "{fw_skill_test_total <= 7:"],
        [164, "fw_skill_test(roll, 3)"],
        [164, "{fw_skill_test_total <= 6:"],
        [165, "fw_skill_test(roll, 2)"],
        [165, "{fw_skill_test_total <= 8:"],
        [181, "fw_skill_test(roll, 13)"],
        [181, "{fw_skill_test_total <= 15:"],
        [209, "fw_skill_test(roll, 9)"],
        [209, "{fw_skill_test_total <= 13:"],
        [214, "fw_skill_test(roll, 1)"],
        [214, "{fw_skill_test_total <= 4:"],
        [219, "fw_skill_test(roll, 3)"],
        [219, "- fw_skill_test_total <= 5:"],
        [224, "fw_skill_test(roll, 9)"],
        [224, "{fw_skill_test_total <= 13:"],
        [228, "fw_skill_test(roll, 3)"],
        [228, "{fw_skill_test_total <= 5:"],
        [254, "fw_skill_test(roll, 2)"],
        [254, "{fw_skill_test_total <= 8:"],
        [276, "fw_skill_test(roll, 4)"],
        [276, "{fw_skill_test_total <= 4:"],
        [289, "fw_skill_test(roll, 4)"],
        [289, "{fw_skill_test_total <= 11:"],
        [299, "fw_skill_test(roll, 3)"],
        [299, "{fw_skill_test_total <= 6:"],
        [306, "fw_skill_test(roll, 9)"],
        [306, "{fw_skill_test_total <= 9:"],
        [310, "fw_skill_test(roll, 2)"],
        [310, "- fw_skill_test_total <= 8:"],
        [316, "fw_skill_test(roll, 3)"],
        [316, "{fw_skill_test_total <= 7:"],
        [323, "fw_skill_test(roll, 1)"],
        [323, "{fw_skill_test_total <= 6:"],
        [326, "fw_skill_test(roll, 2)"],
        [326, "{fw_skill_test_total <= 7:"],
        [347, "fw_skill_test(roll, 10)"],
        [347, "{fw_skill_test_total <= 10:"],
        # Review round: remaining threshold diverts.
        [64, "- fw_end + fw_stealth_eff() <= 10:"],
        [64, "- fw_end + fw_stealth_eff() <= 16:"],
        [128, "{fw_fieldcraft + fw_perception <= 8:"],
        [206, "- fw_perception + fw_stealth_eff() <= 5:"],
        [206, "- fw_perception + fw_stealth_eff() <= 8:"],
        [218, "{fw_end + fw_perception <= 22:"],
        [253, "- fw_end + fw_stealth_eff() <= 10:"],
        [253, "- fw_end + fw_stealth_eff() <= 16:"],
        [265, "- fw_perception + fw_stealth_eff() <= 5:"],
        [265, "- fw_perception + fw_stealth_eff() <= 8:"],
        [287, "- fw_end + fw_stealth_eff() <= 12:"],
        [287, "- fw_end + fw_stealth_eff() <= 18:"],
        [292, "{fw_end + fw_stealth_eff() <= 17:"],
        # Review round: remaining loot Meal/Drink gains.
        [36, "fw_give_meals(1)"],
        [71, "fw_give_meals(1)"],
        [101, "fw_give_meals(1)"],
        [101, "fw_give_drinks(2)"],
        [123, "fw_give_drinks(3)"],
        [126, "fw_give_meals(5)"],
        [126, "fw_give_drinks(3)"],
        [138, "fw_give_drinks(3)"],
        [237, "fw_give_drinks(3)"],
        [239, "fw_give_drinks(3)"],
        [248, "fw_give_meals(5)"],
        [248, "fw_give_drinks(3)"],
        [253, "fw_give_drinks(2)"],
        [266, "fw_give_drinks(3)"],
        [331, "fw_give_drinks(3)"],
        [348, "fw_give_meals(5)"],
        [348, "fw_give_drinks(3)"],
        # Review round: pick-one legs, rounds menus, sect320.
        [80, "fw_give_ammo(2, 5)"],
        [80, "fw_give_ammo(3, 4)"],
        [308, "fw_give_missile(1)"],
        [308, "fw_give_ammo(1, 12)"],
        [308, "fw_give_ammo(2, 2)"],
        [308, "fw_give_ammo(3, 5)"],
        [38, "fw_shoot_n(3, fw_p2_rounds)"],
        [38, "fw_driving + fw_shooting + fw_p2_rounds <= 5"],
        [179, "fw_shoot_n(1, fw_p2_rounds)"],
        [179, "fw_driving + fw_shooting + fw_p2_rounds <= 8"],
        [279, "fw_driving + fw_shooting + fw_p2_rounds <= 6"],
        [320, "fw_offer_medikit"],
        [320, "restore_end(1)"],
        [279, "~ fw_p2_rounds = 1"],
        [279, "~ fw_p2_rounds = 2"],
        [279, "~ fw_p2_rounds = 3"],
        [279, "~ fw_p2_rounds = 4"],
        # Review round: predecessor-charged firings and
        # the sect349/139/229 coded mechanics.
        [61, "fw_shoot(1)"],
        [61, "fw_shoot(2)"],
        [61, "fw_shoot(3)"],
        [61, "fw_shoot(4)"],
        [307, "fw_shoot(4)"],
        [349, "fw_p2_weapon_adj = -1"],
        [349, "fw_p2_weapon_adj = 2"],
        [349, "fw_skill_test(roll, 18)"],
        [349, "fw_skill_test_total <= 6"],
        # Round 2: adjustment zeroed at the menu head and set
        # only under can_fire (no free bonus on a refused shot).
        [349, "fw_p2_weapon_adj = 0"],
        [349, "can_fire(1)"],
        [349, "can_fire(2)"],
        [349, "can_fire(3)"],
        [349, "can_fire(4)"],
        # Round 2: sect183 Box of Matches loot, sect201
        # possess-either light-source divert.
        [183, "fw_give_pack(17)"],
        [201, "(backpack_items ? SolarTorch) or (backpack_items ? BoxOfMatches)"],
        [201, "-> sect109"],
        [201, "-> sect238"],
        # Round 2: remaining skill-test thresholds (second
        # thresholds and the previously unpinned singles).
        [65, "fw_skill_test_total <= 9"],
        [202, "fw_skill_test_total <= 10"],
        [217, "fw_skill_test_total <= 32"],
        [307, "fw_skill_test_total <= 12"],
        [20, "fw_skill_test_total <= 15"],
        [43, "fw_skill_test_total <= 12"],
        [70, "fw_skill_test_total <= 7"],
        [219, "fw_skill_test_total <= 7"],
        [310, "fw_skill_test_total <= 12"],
        [139, "fw_take_pack(1)"],
        [139, "fw_take_pack(2)"],
        [139, "fw_take_pack(3)"],
        [139, "fw_take_pack(4)"],
        [139, "fw_take_pack(5)"],
        [139, "fw_take_pack(6)"],
        [139, "fw_take_pack(7)"],
        [139, "fw_take_pack(8)"],
        [139, "fw_take_pack(9)"],
        [139, "fw_take_pack(10)"],
        [139, "fw_take_pack(11)"],
        [139, "fw_take_pack(12)"],
        [139, "fw_take_pack(13)"],
        [139, "fw_take_pack(14)"],
        [139, "fw_take_pack(15)"],
        [139, "fw_take_pack(16)"],
        [139, "fw_take_pack(17)"],
        [139, "backpack_count() - meals == 0"],
        [229, "ammo_9mm = 0"],
        [229, "p2_given_9mm"],
        [48, "fw_give_pack(15)"],
        [237, "fw_give_pack(15)"],
        [232, "fw_give_pack(16)"],
        [65, "Rounds wished: {fw_p2_rounds}"],
    ],
    "knot_asserts_ordered": [
        [55, "~ fw_end = fw_end - 6", "fw_skill_test(roll, 4)"],
        [86, "~ fw_end = fw_end - 3", "fw_skill_test(roll, 10)"],
        [209, "~ fw_end = fw_end - 2", "fw_skill_test(roll, 9)"],
        [119, "~ fw_end = fw_end - 1", "-> combat("],
        [186, "~ fw_end = fw_end - 3", "-> combat("],
        [256, "~ fw_end = fw_end - 2", "-> combat("],
        [119, "fw_weapon_delay_rounds = 2", "-> combat("],
        [166, "temp_cs_mod_start_round = 3", "-> combat("],
        # Review round: ignore-rounds set before combat, delayed
        # temp value, fire-again/snap-shot second charges (the
        # second fw_shoot occurrence follows the gate/roll).
        [157, "fw_combat_ignore_enemy_rounds = 2", "-> combat("],
        [158, "fw_combat_ignore_rounds = 2", "-> combat("],
        [255, "fw_combat_ignore_rounds = 2", "-> combat("],
        [286, "fw_combat_ignore_rounds = 2", "-> combat("],
        [166, "temp_cs_mod = 2", "temp_cs_mod_start_round = 3"],
        [10, "can_fire(4)", "sect10 ammo choice0"],
        [27, "can_fire(1)", "sect27 ammo choice0"],
        [142, "can_fire(2)", "sect142 ammo choice0"],
        [319, "can_fire(3)", "sect319 ammo choice0"],
        [40, "fw_skill_test(roll, 13)", "fw_shoot(1) -> // P2: sect40 ammo\n    -> sect197"],
        [95, "fw_skill_test(roll, 13)", "fw_shoot(4) -> // P2: sect95 ammo\n    -> sect197"],
        [181, "fw_skill_test(roll, 13)", "fw_shoot(3) -> // P2: sect181 ammo\n    -> sect197"],
        # Round 2: sect349 adjustment reset before the roll and
        # set under can_fire; sect201 condition before its divert.
        [349, "fw_p2_weapon_adj = 0", "fw_skill_test(roll, 18)"],
        [349, "can_fire(2)", "fw_p2_weapon_adj = 2"],
        [201, "BoxOfMatches):", "-> sect109"],
    ],
    # Quiet hand-RNT negative pins: in the silent hand sects
    # neither the loud pick line nor any bold branch label may
    # print (the silent marker is pinned in knot_asserts above).
    "knot_asserts_absent": [
        [20, "**You pick"], [20, "**If"],
        [43, "**You pick"], [43, "**If"],
        [95, "**You pick"], [95, "**If"],
        [306, "**You pick"], [306, "**If"],
        [310, "**You pick"], [310, "**If"],
        # Review round: sect154 prompt sentence stripped by the
        # draft silent pattern; sect349 pure pick replaced.
        [154, "Now add the combined figure"],
        [349, "{roll <= 6:"],
        # Round 2: sect52 printed section reference stripped
        # by the draft prose strip (qa_full prose gate is the
        # book-wide pin; this is the sect-level negative cell).
        [52, "Section 129"],
    ],
    "choice_asserts": [
        # P1 calibre-fire gates (fire-again choices).
        [10, 176, "can_fire(4)"],
        [27, 176, "can_fire(1)"],
        [142, 176, "can_fire(2)"],
        [319, 176, "can_fire(3)"],
        # Missile-possession and close-weapon gates.
        [8, 61, "missile_weapon_count() > 0"],
        [175, 65, "missile_weapon_count() > 0"],
        [343, 223, "missile_weapon_count() > 0"],
        [343, 158, "close_weapon_count() > 0"],
        # Item and resource gates.
        [94, 221, "backpack_items ? FlexibleSaw"],
        [94, 236, "backpack_items ? HEGrenade"],
        [144, 78, "ammo_9mm >= 6"],
        [144, 229, "ammo_9mm >= 1 and ammo_9mm < 6"],
        [221, 236, "backpack_items ? HEGrenade"],
        [252, 30, "backpack_items ? CBRadio"],
        [333, 231, "medikit_units >= 1"],
        [338, 314, "backpack_items ? HEGrenade"],
        # P2 LIST-item gates (codes 11-14).
        [234, 90, "WeldingTorch and backpack_items ? Oxyacetylene"],
        [345, 120, "backpack_items ? LeviathanMissile"],
        [346, 9, "backpack_items ? HEGrenade"],
        [346, 89, "backpack_items ? SignalFlare"],
        [346, 163, "(backpack_items ? Siren)"],
        # Review round: remaining missile gates + new item gates.
        [148, 245, "missile_weapon_count() > 0"],
        [162, 328, "missile_weapon_count() > 0"],
        [177, 349, "missile_weapon_count() > 0"],
        [200, 112, "missile_weapon_count() > 0"],
        [268, 222, "missile_weapon_count() > 0"],
        [282, 348, "missile_weapon_count() > 0"],
        [267, 123, "backpack_items ? BoltCutters"],
        [150, 47, "backpack_items ? FireExtinguisher"],
    ],
    "danger_choices": {},  # measured (Danger!) census is 0; any future tag must pin here
    # --- qa_state_bfs / qa_ink_harness ---
    # BFS strict: fails on invariant violations, capped searches,
    # unallowed graph-only/unreachable sects, definite dead-ends
    # and static-check failures. Expansion cap pin: 2000000, above
    # the measured 1296459 expansions on this build (uncapped
    # diagnostic run; visited equals expansions) with headroom for
    # deliberate model changes.
    "state_bfs_strict": True,
    # Round 2: strict BFS also fails on unknown conditions/effects
    # (baseline UNKNOWN_* = 0; Book 1 config leaves this off).
    "state_bfs_strict_unknowns": True,
    "state_bfs_max_expansions": 2000000,
    # Per-book BFS creation model: Book 2 veteran entry can hold
    # any entered skill 0..12, then +4 allocated, so the skill
    # interval covers 0..16; veteran Medi-kit entry is 0..12.
    # Item LISTs are derived from rules.ink by the BFS.
    "state_bfs_skill_lo": 0,
    "state_bfs_skill_hi": 16,
    "state_bfs_creation_med": [0, 12],
    # Wide veteran-aware sect-1 entry presets (meals/drinks exact
    # keys enumerated; see qa_state_bfs.py soundness notes).
    "state_bfs_veteran_initial": True,
    # No graph-only sects measured on this build (uncapped BFS:
    # graph_only=0 with every concrete-play sect state-reached);
    # the only state-unreachable sects are the orphan cluster
    # 52/300, covered by orphan_allow above.
    "state_bfs_allow": [],
    # Harness wired defaults: advance policy, constant RNT
    # digit 5 variant, 300 prompted steps (unchanged: the harness
    # passes within the Book 1 step budget on this build).
    "harness_steps": 300,
    "harness_rnt": 5,
    "harness_seed": 1,
}
