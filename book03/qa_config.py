# QA config for Freeway Warrior Book 3 (data only).
# Phase 4 (decisions.log (g)): every pin below is a
# value measured from this book's generated chunks/rules
# (full-build gate output cross-checked against draft chunks and
# print), mirroring the Book 2 Phase 4 pin families: combat/RNT
# counts+lists+params, image census, terminals, gated count,
# (review rounds (i)/(j) append pin families at end of file),
# orphan/signal/mech_untodoed exact-match allows, rnt_mix_skip
# partition derivation, readability armed (split-long pages;
# sects 1/345 pass on page size), danger census (measured 0),
# raw-choice census, directed knot/choice/rules asserts, BFS
# cap+allow+strict-unknowns, harness pins and ledger extras.

QA = {
    'book': '03',
    "label_digit_re": r'(?i)\bsection\s+\d+\b|\bsect\.?\s*\d+\b|\b(?:turn|go|move|proceed|head)\s+to\s+\d+\b',
    "combat_call_re": r'->\s*combat\(',
    "capped_re": r'combat_capped\(\s*"[^"]*"\s*,\s*\d+\s*,\s*\d+\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)',
    "mech_kw_re": r'endurance|combat skill|random number|driving|shooting|field craft|stealth|perception|meals?|water|drink|medi-kit|ammunition|rounds?\b',
    "mech_code_re": r'fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(|fw_last_combat_loss|fw_combat_end_before|fw_give_pack\(|fw_take_pack\(|fw_give_close\(|fw_take_close\(|fw_give_missile\(|fw_take_missile\(|fw_take_all_weapons|fw_take_all_pack|fw_give_meals\(|fw_take_all_meals|fw_give_medikit\(|fw_give_drinks\(|fw_refill_water|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\(|fw_offer_meal|fw_offer_drink|fw_offer_medikit|fw_skill_test\(|fw_p2_rounds|fw_spend_medikit|fw_weapon_delay_rounds|fw_rounds_total|fw_combat_first_gloss|fw_combat_first_eloss|fw_combat_ignore_if_player_outdamaged|fw_combat_ignore_rounds|fw_combat_ignore_enemy_rounds|temp_cs_mod_start_round|fw_stealth_extra_penalty|fw_restore_end',
    'fw_combat_model': True,
    'montecarlo_enabled': True,
    'exploit_cycles_strict': True,
    'crt_path': '../engine/crt.ink',
    'expected_crt_sha256': 'c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e',
    # Measured Phase 4 pins (decisions.log (g)): changing any of
    # these counts/params requires a deliberate pin update with
    # a decisions.log entry. All are FAIL pins when present.
    'expected_combat_knots': 15,
    'expected_combat_blocks': 15,
    'expected_rnt_knots': 58,
    'expected_combat_list': [
        7, 13, 15, 88, 120, 122, 162, 176, 204, 251, 253, 267,
        312, 315, 348,
    ],
    'expected_rnt_list': [
        9, 12, 23, 26, 30, 32, 39, 48, 58, 61, 65, 78,
        84, 98, 109, 128, 132, 136, 142, 147, 153, 166, 167, 169,
        172, 182, 189, 191, 196, 197, 202, 211, 212, 219, 235, 239,
        240, 241, 242, 246, 252, 257, 264, 268, 273, 275, 287, 290,
        299, 301, 303, 305, 309, 319, 337, 338, 342, 349,
    ],
    'expected_image_markers': 44,
    'expected_image_files': 33,
    'expected_terminals': [
        18, 20, 41, 45, 52, 57, 73, 113, 115, 141, 144, 146,
        184, 187, 193, 194, 205, 215, 220, 249, 255, 270, 271, 279,
        281, 308, 328, 331, 347, 350,
    ],
    'expected_combat_params': {'7': [[16, 25, 0, 0, -1]],
     '13': [[15, 24, 0, 0, -1]],
     '15': [[14, 18, 0, 0, -1]],
     '88': [[16, 25, 0, 0, -1]],
     '120': [[12, 20, 1, 0, -1]],
     '122': [[14, 23, 0, 0, -1]],
     '162': [[15, 24, 0, 0, -1]],
     '176': [[14, 23, 0, 0, -1]],
     '204': [[14, 19, 0, 0, -1]],
     '251': [[16, 24, 0, 0, -1]],
     '253': [[15, 25, 0, 0, -1]],
     '267': [[15, 26, 0, 0, -1]],
     '312': [[16, 24, 0, 0, -1]],
     '315': [[12, 18, 0, 0, -1]],
     '348': [[14, 24, 0, 0, -1]]},
    'expected_gated_count': 18,  # +4 knots final review: able-fire gates 46/188/222/266 (74 already counted via its Perception gate)
    'orphan_allow': [],
    # Signal pins (exact-match measured uncovered sets; reason
    # groups: ammo - 30 scenery ammunition box, 35 false substring
    # in grounds-of prose, 107 deferred any-calibre erase,
    # 315 combat-rounds prose, 341/345 deferred fire-kind
    # unspecified; meal - 190 already-coded meals gate, 214
    # unspecified take-some amount, 234 enemy-mention; water -
    # 8/103/283 stream mentions beside coded meal offers, 23
    # coded pick-vs-medikit compare, 79 its predecessor outcome,
    # 109 companion canteen splash (no player drink), 202/252/
    # 294 scenery river water, 302 history mention, 311 spring
    # mention beside the coded FieldCraft gate; medikit - 23
    # coded count compare, 79 predecessor outcome, 180 coded
    # optional-refill menu spending one unit, 223/282 deferred
    # fallback erasures).
    'signal_nocode_allow': {'ammo': [30, 35, 107, 315, 341, 345],
     'meal': [214, 234],
     'water': [8, 23, 79, 103, 109, 202, 252, 283, 294, 302, 311],
     'medikit': [79, 223, 282]},
    # Measured digit+keyword prose with no chart instruction:
    # 44 Highway 54 + around, 75 Highway 80 + around, 116
    # driving mirror + Highway 80, 324 time 0225 + around
    # (decisions.log (f)); exact-match, stale = FAIL.
    'mech_untodoed_allow': [
        44, 75, 116, 324,
    ],
    'rules_asserts': ['- (pack_page2)',
     '[Next page.]',
     '[Previous page.]',
     '=== fw_chart_items ===',
     '**Missile weapon: Pistol. 9mm ammunition:',
     '**Effective Stealth:',
     'VAR fw_last_combat_loss = 0',
     'Telescope',
     '=== fw_give_pack(code) ===',
     '=== fw_give_ammo(cal, n) ===',
     '=== fw_offer_drink ===',
     '=== fw_skill_test(pick, kind) ===',
     'VAR fw_p2_rounds = 0',
     '=== fw_allocate_skills ===',
     '=== fw_spend_medikit ===',
     'VAR fw_rounds_total',
     'fw_has_machete = 1',
     'medikit_units + n <= 12',
     '[New hero.]',
     '[Veteran hero.]',
     '=== veteran_character ===',
     '=== new_character_new ===',
     '=== new_character ===',
     'ammo_pouch_weighted() < 40',
     'backpack_count() < 10',
     'missile_weapon_count() < 3',
     'close_weapon_count() < 2',
     'WeldingTorch',
     'LeviathanMissile',
     '~ fw_skill_points_left = 4',
     'fw_cs > 19',
     'fw_end_max > 29',
     'medikit_units > 12',
     'water_drinks > 4',
     'ammo_762 + vet_add > 20',
     'ammo_12g + vet_add > 10',
     'fw_stealth_extra_penalty = 0',
     'p2_add = fw_end + fw_stealth_eff()',
     'backpack_items ? WeldingTorch',
     'backpack_items ? BoltCutters',
     'backpack_items ? FireExtinguisher',
     'backpack_items ? BoxOfMatches',
     'LIST BackpackItems = SolarTorch, HEGrenade, Binoculars, Compass, CBRadio, SignalFlare, FlexibleSaw, '
     'GeigerCounter, Rope, Telescope, WeldingTorch, Oxyacetylene, Siren, LeviathanMissile, BoltCutters, '
     'FireExtinguisher, BoxOfMatches',
     'code == 17:',
     'Box of Matches taken. Backpack:',
     'Box of Matches not carried: nothing removed.',
     'Hunting Knife not carried: nothing removed.',
     'Pistol not carried: nothing removed.',
     'p2_spent == 1',
     'Only {water_drinks - fw_vet_before} more Water drinks fit',
     'Only {medikit_units - fw_vet_before} more Medi-kit units fit',
     '~ clear_combat_flags()',
     '{ kind == 1:\n    ~ p2_add = fw_shooting',
     '{ kind == 2:\n    ~ p2_add = fw_driving',
     '{ kind == 3:\n    ~ p2_add = fw_stealth_eff()',
     '{ kind == 4:\n    ~ p2_add = fw_perception',
     '{ kind == 5:\n    ~ p2_add = fw_fieldcraft',
     '{ kind == 6:\n    ~ p2_add = fw_shooting + fw_stealth_eff()',
     '{ kind == 7:\n    ~ p2_add = fw_driving + fw_stealth_eff()',
     '{ kind == 8:\n    ~ p2_add = fw_fieldcraft + fw_perception',
     '{ kind == 9:\n    ~ p2_add = fw_driving + fw_perception',
     '{ kind == 10:\n    ~ p2_add = fw_stealth_eff() + fw_perception',
     '{ kind == 11:\n    ~ p2_add = fw_shooting + fw_perception',
     '{ kind == 12:\n    ~ p2_add = fw_fieldcraft + fw_stealth_eff()',
     '{ kind == 14:\n    ~ p2_add = medikit_units',
     '{ kind == 15:\n    ~ p2_add = fw_shooting + fw_p2_rounds',
     '{ kind == 16:\n    { fw_stealth_eff() >= 4:\n        ~ p2_add = 1',
     '{ kind == 19:\n    ~ p2_add = fw_end + fw_driving',
     '{ kind == 20:\n    ~ p2_add = fw_end + fw_stealth - stealth_penalty_missiles() - fw_stealth_extra_penalty\n',
     '=== fw_give_meals(n) ===',
     '=== fw_give_drinks(n) ===',
     '=== fw_restore_end(n) ===',
     '=== fw_shoot(kind) ===',
     '=== fw_shoot_n(kind, n) ==='],
    'rules_asserts_counts': {'~ clear_combat_flags()': 2, 'fw_stealth_extra_penalty = 0': 3, '~ fw_p2_weapon_adj = 0': 2},
    'state_bfs_strict': True,
    'state_bfs_skill_lo': 0,
    'state_bfs_skill_hi': 16,
    'state_bfs_creation_med': [
        0, 12,
    ],
    'state_bfs_veteran_initial': True,
    'state_bfs_stealth_pack_codes': [],
    # RNT partition derivation (decisions.log (g)): the 19 Phase 2
    # hand skill-total sects, the 4 Phase 2 hand compare/parity/
    # loss sects (9/23/235/319), and the 23 Phase 3 skill_rnt
    # verdict rows = 46 mixed sects static 0-9 enumeration cannot
    # judge (directed kind/threshold asserts cover them). The
    # remaining 12 RNT sects are pure picks [32,128,147,169,196,
    # 202,240,241,275,287,342,349]. Sect319 pins expect the
    # PRINTED destinations 84 (<= pick) / 297 (>) - the source
    # hrefs are swapped against print (decisions.log (e)).
    'rnt_mix_skip': [
        9, 12, 23, 26, 30, 39, 48, 58, 61, 65, 78, 84,
        98, 109, 132, 136, 142, 153, 166, 167, 172, 182, 189, 191,
        197, 211, 212, 219, 235, 239, 242, 246, 252, 257, 264, 268,
        273, 290, 299, 301, 303, 305, 309, 319, 337, 338,
    ],
    # Readability armed (Book 2 (g) pattern): sects 1/345 are
    # draft split-long paginated (<=1600 chars/page), so the
    # per-page wrapped count passes with an empty allow; the
    # whole-knot totals (55.0/43.3) are pre-split INFO only.
    'readability_fail': True,
    'readability_split_marker': '// P1: split long',
    'readability_allow': [],
    'danger_choices': {},
    # Raw '+' census (Book 2 review pattern): sect54 carries
    # 21 raw choices (17-leg erase-one menu + printed choices,
    # a one-shot non-looping possession-gated gather, <=10
    # visible by the Backpack cap) - the only knot over 8.
    'raw_choice_many_max': 8,
    'raw_choice_many_allow': [
        54,
    ],
    # Directed pins (decisions.log (g)): victory, entry losses
    # (ordered before combat/roll), round gates, combat
    # sub-mechanic flags, every fw_skill_test kind + first
    # threshold (silent hand sects and skill_rnt rows), every
    # thresh expr + first threshold, rounds_thresh charges,
    # Phase 4 loot Meal/Drink gains, predecessor fw_shoot
    # charges at sects 69/86, Phase 2 nav gates, coded meal
    # offers, sect181 destinations and the sect319 printed
    # 84/297 destinations. Absent pins pin the silent-RNT
    # invariant (no pick/branch labels in silent knots).
    'knot_asserts': [[350, 'fw_victory_chart'],
     [13, '~ fw_end = fw_end - 2'],
     [122, '~ fw_end = fw_end - 2'],
     [162, '~ fw_end = fw_end - 2'],
     [348, '~ fw_end = fw_end - 2'],
     [349, '~ fw_end = fw_end - 1'],
     [13, 'combat_rounds <= 4'],
     [162, 'combat_rounds <= 4'],
     [315, 'combat_rounds <= 4'],
     [7, 'fw_weapon_delay_rounds = 1'],
     [13, 'fw_weapon_delay_rounds = 1'],
     [162, 'fw_weapon_delay_rounds = 1'],
     [267, 'fw_weapon_delay_rounds = 1'],
     [312, 'fw_weapon_delay_rounds = 1'],
     [122, 'fw_weapon_delay_rounds = 2'],
     [348, 'fw_weapon_delay_rounds = 2'],
     [120, 'fw_combat_evasion_last_round = 1'],
     [15, 'combat_ignore_first = 1'],
     [176, 'combat_ignore_first = 1'],
     [204, 'combat_ignore_first = 1'],
     [315, 'fw_combat_ignore_rounds = 2'],
     [12, 'fw_skill_test(roll, 19)'],
     [26, 'fw_skill_test(roll, 5)'],
     [39, 'fw_skill_test(roll, 10)'],
     [48, 'fw_skill_test(roll, 6)'],
     [65, 'fw_skill_test(roll, 3)'],
     [197, 'fw_skill_test(roll, 3)'],
     [257, 'fw_skill_test(roll, 3)'],
     [305, 'fw_skill_test(roll, 3)'],
     [109, 'fw_skill_test(roll, 5)'],
     [166, 'fw_skill_test(roll, 3)'],
     [167, 'fw_skill_test(roll, 2)'],
     [172, 'fw_skill_test(roll, 1)'],
     [211, 'fw_skill_test(roll, 10)'],
     [239, 'fw_skill_test(roll, 10)'],
     [252, 'fw_skill_test(roll, 2)'],
     [264, 'fw_skill_test(roll, 20)'],
     [290, 'fw_skill_test(roll, 10)'],
     [299, 'fw_skill_test(roll, 1)'],
     [338, 'fw_skill_test(roll, 10)'],
     [23, 'roll <= medikit_units'],
     [319, '(fw_stealth_eff() + fw_fieldcraft) <= p1_pick'],
     [319, '-> sect84'],
     [319, '-> sect297'],
     [9, 'roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8'],
     [235, '~ p1_loss = p1_loss + 1'],
     [109, 'fw_p2_rounds < meals - 1'],
     [30, 'fw_skill_test(roll, 1)'],
     [30, 'fw_skill_test_total <= 4'],
     [58, 'fw_skill_test(roll, 3)'],
     [58, 'fw_skill_test_total <= 7'],
     [61, 'fw_skill_test(roll, 1)'],
     [61, 'fw_skill_test_total <= 10'],
     [78, 'fw_skill_test(roll, 1)'],
     [78, 'fw_skill_test_total <= 6'],
     [84, 'fw_skill_test(roll, 1)'],
     [84, 'fw_skill_test_total <= 8'],
     [98, 'fw_skill_test(roll, 1)'],
     [98, 'fw_skill_test_total <= 10'],
     [132, 'fw_skill_test(roll, 1)'],
     [132, 'fw_skill_test_total <= 10'],
     [136, 'fw_skill_test(roll, 2)'],
     [136, 'fw_skill_test_total <= 8'],
     [142, 'fw_skill_test(roll, 2)'],
     [142, 'fw_skill_test_total <= 3'],
     [153, 'fw_skill_test(roll, 3)'],
     [153, 'fw_skill_test_total <= 4'],
     [182, 'fw_skill_test(roll, 3)'],
     [182, 'fw_skill_test_total <= 6'],
     [189, 'fw_skill_test(roll, 5)'],
     [189, 'fw_skill_test_total <= 7'],
     [191, 'fw_skill_test(roll, 10)'],
     [191, 'fw_skill_test_total <= 7'],
     [212, 'fw_skill_test(roll, 1)'],
     [212, 'fw_skill_test_total <= 10'],
     [219, 'fw_skill_test(roll, 1)'],
     [219, 'fw_skill_test_total <= 7'],
     [242, 'fw_skill_test(roll, 3)'],
     [242, 'fw_skill_test_total <= 8'],
     [246, 'fw_skill_test(roll, 1)'],
     [246, 'fw_skill_test_total <= 11'],
     [268, 'fw_skill_test(roll, 3)'],
     [268, 'fw_skill_test_total <= 4'],
     [273, 'fw_skill_test(roll, 2)'],
     [273, 'fw_skill_test_total <= 3'],
     [301, 'fw_skill_test(roll, 4)'],
     [301, 'fw_skill_test_total <= 5'],
     [303, 'fw_skill_test(roll, 3)'],
     [303, 'fw_skill_test_total <= 7'],
     [309, 'fw_skill_test(roll, 9)'],
     [309, 'fw_skill_test_total <= 10'],
     [337, 'fw_skill_test(roll, 1)'],
     [337, 'fw_skill_test_total <= 7'],
     [2, 'fw_end + fw_stealth_eff() <= 21'],
     [3, 'fw_end + fw_stealth_eff() <= 14'],
     [10, 'fw_end + fw_stealth_eff() <= 15'],
     [16, 'fw_end + fw_driving <= 13'],
     [56, 'fw_end + fw_stealth_eff() <= 18'],
     [91, 'fw_end + fw_driving <= 20'],
     [121, 'fw_end + fw_perception <= 15'],
     [133, 'fw_end + fw_shooting <= 8'],
     [134, 'fw_end + fw_stealth_eff() <= 15'],
     [181, 'fw_end + fw_shooting + fw_stealth_eff() <= 20'],
     [207, 'fw_end + fw_fieldcraft + fw_stealth_eff() <= 19'],
     [248, 'fw_end + fw_shooting <= 6'],
     [278, 'fw_end + fw_shooting <= 7'],
     [291, 'fw_end + fw_stealth_eff() <= 15'],
     [316, 'fw_end + fw_stealth_eff() <= 12'],
     [339, 'fw_end + fw_shooting <= 7'],
     [340, 'fw_end + fw_stealth_eff() <= 15'],
     [36, 'fw_shoot_n(3, fw_p2_rounds)'],
     [36, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 11'],
     [125, 'fw_shoot_n(4, fw_p2_rounds)'],
     [125, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 13'],
     [148, 'fw_shoot_n(1, fw_p2_rounds)'],
     [148, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 13'],
     [323, 'fw_shoot_n(2, fw_p2_rounds)'],
     [323, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 12'],
     [11, 'fw_give_meals(3)'],
     [43, 'fw_give_meals(12)'],
     [63, 'fw_give_meals(1)'],
     [150, 'fw_give_meals(3)'],
     [174, 'fw_give_meals(5)'],
     [192, 'fw_give_meals(3)'],
     [310, 'fw_give_meals(2)'],
     [11, 'fw_give_drinks(4)'],
     [174, 'fw_give_drinks(3)'],
     [192, 'fw_give_drinks(4)'],
     [310, 'fw_give_drinks(3)'],
     [69, 'fw_shoot(1)'],
     [69, 'fw_shoot(2)'],
     [69, 'fw_shoot(3)'],
     [69, 'fw_shoot(4)'],
     [86, 'fw_shoot(1)'],
     [86, 'fw_shoot(2)'],
     [86, 'fw_shoot(3)'],
     [86, 'fw_shoot(4)'],
     [4, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [31, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [85, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [173, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [327, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [346, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],
     [80, 'backpack_items ? Binoculars'],
     [289, 'backpack_items ? Binoculars'],
     [332, 'backpack_items ? Binoculars'],
     [286, 'backpack_items ? CBRadio'],
     [261, 'backpack_items ? HEGrenade'],
     [8, 'fw_offer_meal'],
     [103, 'fw_offer_meal'],
     [135, 'fw_offer_meal'],
     [175, 'fw_offer_meal'],
     [209, 'fw_offer_meal'],
     [250, 'fw_offer_meal'],
     [283, 'fw_offer_meal'],
     [181, '-> sect141'],
     [181, '-> sect150']],
    'knot_asserts_ordered': [[13, '~ fw_end = fw_end - 2', '-> combat('],
     [122, '~ fw_end = fw_end - 2', '-> combat('],
     [162, '~ fw_end = fw_end - 2', '-> combat('],
     [348, '~ fw_end = fw_end - 2', '-> combat('],
     [349, '~ fw_end = fw_end - 1', '~ temp roll = roll_rnt()'],
     [319, '(fw_stealth_eff() + fw_fieldcraft) <= p1_pick', '-> sect84'],
     [109, '~ fw_skill_test_total = fw_skill_test_total + fw_p2_rounds * 3', '{fw_skill_test_total <= 9:'],
     [181, 'fw_end + fw_shooting + fw_stealth_eff() <= 20', '-> sect141']],
    'knot_asserts_absent': [[9, '**You pick'],
     [9, '**If'],
     [12, '**You pick'],
     [12, '**If'],
     [23, '**You pick'],
     [23, '**If'],
     [26, '**You pick'],
     [26, '**If'],
     [30, '**You pick'],
     [30, '**If'],
     [39, '**You pick'],
     [39, '**If'],
     [48, '**You pick'],
     [48, '**If'],
     [58, '**You pick'],
     [58, '**If'],
     [61, '**You pick'],
     [61, '**If'],
     [65, '**You pick'],
     [65, '**If'],
     [78, '**You pick'],
     [78, '**If'],
     [84, '**You pick'],
     [84, '**If'],
     [98, '**You pick'],
     [98, '**If'],
     [109, '**You pick'],
     [109, '**If'],
     [132, '**You pick'],
     [132, '**If'],
     [136, '**You pick'],
     [136, '**If'],
     [142, '**You pick'],
     [142, '**If'],
     [153, '**You pick'],
     [153, '**If'],
     [166, '**You pick'],
     [166, '**If'],
     [167, '**You pick'],
     [167, '**If'],
     [172, '**You pick'],
     [172, '**If'],
     [182, '**You pick'],
     [182, '**If'],
     [189, '**You pick'],
     [189, '**If'],
     [191, '**You pick'],
     [191, '**If'],
     [197, '**You pick'],
     [197, '**If'],
     [211, '**You pick'],
     [211, '**If'],
     [212, '**You pick'],
     [212, '**If'],
     [219, '**You pick'],
     [219, '**If'],
     [239, '**You pick'],
     [239, '**If'],
     [242, '**You pick'],
     [242, '**If'],
     [246, '**You pick'],
     [246, '**If'],
     [252, '**You pick'],
     [252, '**If'],
     [257, '**You pick'],
     [257, '**If'],
     [264, '**You pick'],
     [264, '**If'],
     [268, '**You pick'],
     [268, '**If'],
     [273, '**You pick'],
     [273, '**If'],
     [290, '**You pick'],
     [290, '**If'],
     [299, '**You pick'],
     [299, '**If'],
     [301, '**You pick'],
     [301, '**If'],
     [303, '**You pick'],
     [303, '**If'],
     [305, '**You pick'],
     [305, '**If'],
     [309, '**You pick'],
     [309, '**If'],
     [319, '**You pick'],
     [319, '**If'],
     [337, '**You pick'],
     [337, '**If'],
     [338, '**You pick'],
     [338, '**If']],
    'choice_asserts': [[86, 172, 'fw_shoot(1)'],
     [86, 337, 'fw_shoot(2)'],
     [86, 246, 'fw_shoot(4)'],
     [86, 219, 'fw_shoot(3)'],
     [69, 133, 'fw_shoot(1)'],
     [69, 248, 'fw_shoot(2)'],
     [69, 278, 'fw_shoot(4)'],
     [69, 339, 'fw_shoot(3)'],
     [54, 114, 'backpack_items ? HEGrenade'],
     [55, 69, 'missile_weapon_count() > 0'],
     [117, 69, 'missile_weapon_count() > 0'],
     [345, 69, 'missile_weapon_count() > 0'],
     [71, 111, 'can_fire(1)'],
     [95, 22, 'can_fire(1)'],
     [130, 53, 'can_fire(1)'],
     [171, 163, 'can_fire(1)'],
     [322, 22, 'can_fire(1)'],
     [190, 109, 'meals >= 1'],
     [74, 268, 'fw_perception >= 6'],
     [233, 139, 'fw_perception <= 4'],
     [233, 77, 'fw_perception >= 5'],
     [311, 238, 'fw_fieldcraft >= 4']],
    # BFS pins (decisions.log (g)): diagnostic uncapped run
    # measured visited=expansions=1342342 with UNKNOWN_* all 0,
    # graph_only/unreachable 0; cap 2000000 (Book 2 value)
    # keeps headroom. state_bfs_allow [] is exact (stale FAIL).
    # Ledger extras: fw_p2_rounds only - the Book 2 stealth-
    # penalty/Leviathan fields do not apply here (penalty leg
    # removed per decisions.log (e); fw_p2_weapon_adj unused).
    'state_bfs_max_expansions': 2000000,
    'state_bfs_allow': [],
    'state_bfs_strict_unknowns': True,
    'harness_steps': 300,
    'harness_rnt': 5,
    'harness_seed': 1,
    'nodigit_scan': True,
    'mech_nodigit_allow': [],
    'presentation_audit_extra': True,
    'harness_ledger_extra_fields': [['PR', 'fw_p2_rounds', 'p2_rounds'], ['LK', 'fw_last_fired_kind', 'last_kind'], ['CIF', 'combat_ignore_first', 'combat_ignore_first'], ['CIR', 'fw_combat_ignore_rounds', 'combat_ignore_rounds'], ['ELR', 'fw_combat_evasion_last_round', 'evasion_last'], ['WDL', 'fw_weapon_delay_rounds', 'weapon_delay'], ['CRL', 'combat_round_limit', 'round_limit'], ['CWL', 'combat_win_at_limit', 'win_at_limit']],
    'harness_skill_probe_kinds': [19, 20],
}
# --- Review round (decisions.log (i)): pin families backported
# from the Book 2 review rounds (R1-R8): exact-arg loot/charge
# calls, skill-verdict thresholds bound to targets, END-loss
# lines, combat sub-mechanics, can_fire combined conditions.
# Generated from this book's chunks/rules; deduped vs pins above.
QA['knot_asserts'] += [[11, 'fw_give_pack(3)'],[11, 'fw_give_pack(4)'],[11, 'fw_give_pack(6)'],[11, 'fw_give_missile(1)'],[11, 'fw_give_missile(3)'],[11, 'fw_give_ammo(1, 4)'],[11, 'fw_give_ammo(3, 2)'],[11, 'fw_give_ammo(3, 3)'],[11, 'fw_give_ammo(1, 18)'],[11, 'fw_give_medikit(4)'],[54, 'fw_take_pack(1)'],[54, 'fw_take_pack(2)'],[54, 'fw_take_pack(3)'],[54, 'fw_take_pack(4)'],[54, 'fw_take_pack(5)'],[54, 'fw_take_pack(6)'],[54, 'fw_take_pack(7)'],[54, 'fw_take_pack(8)'],[54, 'fw_take_pack(9)'],[54, 'fw_take_pack(10)'],[54, 'fw_take_pack(11)'],[54, 'fw_take_pack(12)'],[54, 'fw_take_pack(13)'],[54, 'fw_take_pack(14)'],[54, 'fw_take_pack(15)'],[54, 'fw_take_pack(16)'],[54, 'fw_take_pack(17)'],[55, 'fw_give_ammo(1, 10)'],[55, 'fw_give_missile(1)'],[63, 'fw_give_ammo(1, 3)'],[63, 'fw_give_missile(1)'],[82, 'fw_give_ammo(2, 6)'],[82, 'fw_give_pack(2)'],[110, 'fw_restore_end(4)'],[114, 'fw_take_pack(2)'],[117, 'fw_give_ammo(1, 8)'],[117, 'fw_give_missile(1)'],[137, 'fw_give_medikit(2)'],[150, 'fw_give_ammo(2, 22)'],[150, 'fw_give_ammo(1, 10)'],[150, 'fw_give_ammo(2, 20)'],[150, 'fw_give_ammo(1, 15)'],[150, 'fw_give_medikit(8)'],[150, 'fw_give_missile(4)'],[150, 'fw_give_missile(1)'],[150, 'fw_give_pack(2)'],[150, 'fw_give_pack(5)'],[150, 'fw_give_pack(4)'],[150, 'fw_give_drinks(3)'],[152, 'fw_give_ammo(2, 6)'],[152, 'fw_give_ammo(3, 12)'],[152, 'fw_give_missile(4)'],[152, 'fw_give_missile(3)'],[152, 'fw_give_close(1)'],[152, 'fw_give_pack(1)'],[152, 'fw_give_pack(9)'],[165, 'fw_give_pack(1)'],[174, 'fw_give_medikit(2)'],[174, 'fw_give_pack(1)'],[174, 'fw_give_pack(9)'],[191, 'fw_take_pack(2)'],[192, 'fw_give_ammo(1, 4)'],[192, 'fw_give_ammo(3, 2)'],[192, 'fw_give_ammo(3, 3)'],[192, 'fw_give_ammo(1, 18)'],[192, 'fw_give_medikit(4)'],[192, 'fw_give_missile(1)'],[192, 'fw_give_missile(3)'],[192, 'fw_give_pack(3)'],[192, 'fw_give_pack(4)'],[192, 'fw_give_pack(6)'],[229, 'fw_give_pack(5)'],[238, 'fw_restore_end(4)'],[243, 'fw_give_pack(1)'],[247, 'fw_give_pack(16)'],[256, 'fw_restore_end(4)'],[272, 'fw_give_medikit(1)'],[310, 'fw_give_ammo(1, 18)'],[310, 'fw_give_ammo(1, 7)'],[310, 'fw_give_missile(2)'],[310, 'fw_give_missile(1)'],[310, 'fw_give_close(1)'],[310, 'fw_give_pack(4)'],[310, 'fw_give_pack(7)'],[310, 'fw_give_pack(6)'],[320, 'fw_give_pack(2)'],[320, 'fw_give_ammo(2, 6)'],[338, 'fw_take_pack(6)'],[33, 'fw_offer_drink'],[49, 'fw_offer_drink'],[150, 'fw_offer_drink'],[154, 'fw_offer_drink'],[156, 'fw_offer_drink'],[227, 'fw_offer_drink'],[286, 'fw_offer_drink'],[313, 'fw_offer_drink'],[8, '~ fw_end = fw_end - 2'],[10, '~ fw_end = fw_end - 2'],[10, '~ fw_end = fw_end - 1'],[25, '~ fw_end = fw_end - 1'],[27, '~ fw_end = fw_end - 3'],[31, '~ fw_end = fw_end - 3'],[54, '~ fw_end = fw_end - 1'],[68, '~ fw_end = fw_end - 3'],[72, '~ fw_end = fw_end - 4'],[76, '~ fw_end = fw_end - 2'],[83, '~ fw_end = fw_end - 3'],[87, '~ fw_end = fw_end - 4'],[94, '~ fw_end = fw_end - 2'],[95, '~ fw_end = fw_end - 1'],[97, '~ fw_end = fw_end - 3'],[103, '~ fw_end = fw_end - 3'],[103, '~ fw_end = fw_end - 2'],[105, '~ fw_end = fw_end - 6'],[107, '~ fw_end = fw_end - 2'],[123, '~ fw_end = fw_end - 6'],[127, '~ fw_end = fw_end - 1'],[134, '~ fw_end = fw_end - 1'],[143, '~ fw_end = fw_end - 1'],[161, '~ fw_end = fw_end - 4'],[168, '~ fw_end = fw_end - 4'],[179, '~ fw_end = fw_end - 1'],[186, '~ fw_end = fw_end - 1'],[208, '~ fw_end = fw_end - 2'],[221, '~ fw_end = fw_end - 1'],[223, '~ fw_end = fw_end - 2'],[235, '~ fw_end = fw_end - p1_loss'],[259, '~ fw_end = fw_end - 2'],[266, '~ fw_end = fw_end - 4'],[285, '~ fw_end = fw_end - 3'],[291, '~ fw_end = fw_end - 1'],[327, '~ fw_end = fw_end - 3'],[329, '~ fw_end = fw_end - 3'],[340, '~ fw_end = fw_end - 1'],[343, '~ fw_end = fw_end - 1'],[346, '~ fw_end = fw_end - 3'],[12, 'fw_skill_test_total <= 21'],[12, 'fw_skill_test_total <= 28'],[26, 'fw_skill_test_total <= 9'],[39, 'fw_skill_test_total <= 12'],[39, 'fw_skill_test_total <= 16'],[48, 'fw_skill_test_total <= 8'],[48, 'fw_skill_test_total <= 12'],[65, 'fw_skill_test_total <= 9'],[109, 'fw_skill_test_total <= 9'],[142, 'fw_skill_test_total <= 7'],[153, 'fw_skill_test_total <= 8'],[166, 'fw_skill_test_total <= 4'],[166, 'fw_skill_test_total <= 9'],[167, 'fw_skill_test_total <= 9'],[172, 'fw_skill_test_total <= 9'],[197, 'fw_skill_test_total <= 9'],[211, 'fw_skill_test_total <= 9'],[239, 'fw_skill_test_total <= 8'],[239, 'fw_skill_test_total <= 13'],[252, 'fw_skill_test_total <= 6'],[252, 'fw_skill_test_total <= 10'],[257, 'fw_skill_test_total <= 9'],[264, 'fw_skill_test_total <= 18'],[264, 'fw_skill_test_total <= 22'],[273, 'fw_skill_test_total <= 7'],[290, 'fw_skill_test_total <= 8'],[290, 'fw_skill_test_total <= 13'],[299, 'fw_skill_test_total <= 9'],[305, 'fw_skill_test_total <= 9'],[338, 'fw_skill_test_total <= 9'],[253, 'temp_cs_mod = -2'],[253, 'temp_cs_mod = 0'],[36, '~ fw_p2_rounds = 0'],[125, '~ fw_p2_rounds = 0'],[148, '~ fw_p2_rounds = 0'],[323, '~ fw_p2_rounds = 0'],[71, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],[95, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],[130, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],[171, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],[322, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)']]
QA['knot_asserts_ordered'] += [[12, 'fw_skill_test_total <= 21', '-> sect220'],[12, 'fw_skill_test_total <= 28', '-> sect105'],[26, 'fw_skill_test_total <= 9', '-> sect123'],[30, 'fw_skill_test_total <= 4', '-> sect143'],[39, 'fw_skill_test_total <= 12', '-> sect347'],[39, 'fw_skill_test_total <= 16', '-> sect10'],[48, 'fw_skill_test_total <= 8', '-> sect279'],[48, 'fw_skill_test_total <= 12', '-> sect97'],[58, 'fw_skill_test_total <= 7', '-> sect315'],[61, 'fw_skill_test_total <= 10', '-> sect346'],[65, 'fw_skill_test_total <= 9', '-> sect107'],[78, 'fw_skill_test_total <= 6', '-> sect20'],[84, 'fw_skill_test_total <= 8', '-> sect194'],[98, 'fw_skill_test_total <= 10', '-> sect346'],[109, 'fw_skill_test_total <= 9', '-> sect265'],[132, 'fw_skill_test_total <= 10', '-> sect346'],[136, 'fw_skill_test_total <= 8', '-> sect235'],[142, 'fw_skill_test_total <= 3', '-> sect205'],[142, 'fw_skill_test_total <= 7', '-> sect25'],[153, 'fw_skill_test_total <= 4', '-> sect271'],[153, 'fw_skill_test_total <= 8', '-> sect72'],[166, 'fw_skill_test_total <= 4', '-> sect144'],[166, 'fw_skill_test_total <= 9', '-> sect51'],[167, 'fw_skill_test_total <= 9', '-> sect281'],[172, 'fw_skill_test_total <= 9', '-> sect27'],[182, 'fw_skill_test_total <= 6', '-> sect308'],[189, 'fw_skill_test_total <= 7', '-> sect94'],[191, 'fw_skill_test_total <= 7', '-> sect249'],[197, 'fw_skill_test_total <= 9', '-> sect107'],[211, 'fw_skill_test_total <= 9', '-> sect115'],[212, 'fw_skill_test_total <= 10', '-> sect346'],[219, 'fw_skill_test_total <= 7', '-> sect27'],[239, 'fw_skill_test_total <= 8', '-> sect122'],[239, 'fw_skill_test_total <= 13', '-> sect204'],[242, 'fw_skill_test_total <= 8', '-> sect13'],[246, 'fw_skill_test_total <= 11', '-> sect27'],[252, 'fw_skill_test_total <= 6', '-> sect41'],[252, 'fw_skill_test_total <= 10', '-> sect161'],[257, 'fw_skill_test_total <= 9', '-> sect107'],[264, 'fw_skill_test_total <= 18', '-> sect45'],[264, 'fw_skill_test_total <= 22', '-> sect349'],[268, 'fw_skill_test_total <= 4', '-> sect308'],[273, 'fw_skill_test_total <= 3', '-> sect331'],[273, 'fw_skill_test_total <= 7', '-> sect168'],[290, 'fw_skill_test_total <= 8', '-> sect348'],[290, 'fw_skill_test_total <= 13', '-> sect15'],[299, 'fw_skill_test_total <= 9', '-> sect328'],[301, 'fw_skill_test_total <= 5', '-> sect146'],[303, 'fw_skill_test_total <= 7', '-> sect162'],[305, 'fw_skill_test_total <= 9', '-> sect107'],[309, 'fw_skill_test_total <= 10', '-> sect285'],[337, 'fw_skill_test_total <= 7', '-> sect27'],[338, 'fw_skill_test_total <= 9', '-> sect249'],[253, 'temp_cs_mod = -2', '-> combat('],[36, '~ fw_p2_rounds = 0', 'fw_shoot_n('],[125, '~ fw_p2_rounds = 0', 'fw_shoot_n('],[148, '~ fw_p2_rounds = 0', 'fw_shoot_n('],[323, '~ fw_p2_rounds = 0', 'fw_shoot_n('],[103, '~ fw_end = fw_end - 3', '~ fw_end = fw_end - 2']]
QA['knot_asserts_absent'] += [[110, ' restore_end('], [238, ' restore_end('], [256, ' restore_end(']]
QA['rules_asserts'] += ['{ kind == 13:'+chr(10)+'    ~ p2_add = fw_end + fw_stealth_eff()', 'vet_pack3', 'vet_pack4', 'page 3 of 4', 'page 4 of 4']
QA['rules_asserts_counts'].update({'~ backpack_items += BoxOfMatches': 3, '~ backpack_items += SignalFlare': 2, 'fw_stealth_extra_penalty = 2': 0})

# --- Review round (decisions.log (j)): sect27 second firing
# charge, post-combat flag clears, hand-threshold targets for
# every fw_end-based tier, silent pure-pick absent pins, skill
# clamp counts, harness probe extras + veteran playthrough.
# Generated from this book's chunks/rules; deduped vs pins above.
QA['knot_asserts'] += [[27, 'fw_shoot(fw_last_fired_kind)'],[27, 'fw_spend_medikit'],[107, 'fw_spend_medikit'],[180, 'fw_refill_water_cost1'],[238, 'fw_refill_water ->'],[109, '~ meals = meals - 1'],[7, 'fw_weapon_delay_rounds = 0'],[13, 'fw_weapon_delay_rounds = 0'],[122, 'fw_weapon_delay_rounds = 0'],[162, 'fw_weapon_delay_rounds = 0'],[267, 'fw_weapon_delay_rounds = 0'],[312, 'fw_weapon_delay_rounds = 0'],[348, 'fw_weapon_delay_rounds = 0'],[15, 'combat_ignore_first = 0'],[176, 'combat_ignore_first = 0'],[204, 'combat_ignore_first = 0'],[120, 'fw_combat_evasion_last_round = 0'],[315, 'fw_combat_ignore_rounds = 0']]
QA['knot_asserts_ordered'] += [[2, 'fw_end + fw_stealth_eff() <= 21', '-> sect176'],[3, 'fw_end + fw_stealth_eff() <= 14', '-> sect223'],[10, 'fw_end + fw_stealth_eff() <= 15', '-> sect57'],[10, 'fw_end + fw_stealth_eff() <= 19', '-> sect83'],[16, 'fw_end + fw_driving <= 13', '-> sect184'],[16, 'fw_end + fw_driving <= 18', '-> sect258'],[36, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 11', '-> sect249'],[56, 'fw_end + fw_stealth_eff() <= 18', '-> sect249'],[91, 'fw_end + fw_driving <= 20', '-> sect52'],[121, 'fw_end + fw_perception <= 15', '-> sect193'],[121, 'fw_end + fw_perception <= 20', '-> sect87'],[125, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 13', '-> sect249'],[133, 'fw_end + fw_shooting <= 8', '-> sect99'],[134, 'fw_end + fw_stealth_eff() <= 15', '-> sect57'],[134, 'fw_end + fw_stealth_eff() <= 19', '-> sect83'],[148, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 13', '-> sect249'],[207, 'fw_end + fw_fieldcraft + fw_stealth_eff() <= 19', '-> sect73'],[248, 'fw_end + fw_shooting <= 6', '-> sect99'],[278, 'fw_end + fw_shooting <= 7', '-> sect99'],[291, 'fw_end + fw_stealth_eff() <= 15', '-> sect57'],[291, 'fw_end + fw_stealth_eff() <= 19', '-> sect83'],[316, 'fw_end + fw_stealth_eff() <= 12', '-> sect113'],[316, 'fw_end + fw_stealth_eff() <= 19', '-> sect266'],[323, 'fw_end + fw_stealth_eff() + fw_p2_rounds <= 12', '-> sect249'],[339, 'fw_end + fw_shooting <= 7', '-> sect99'],[340, 'fw_end + fw_stealth_eff() <= 15', '-> sect57'],[340, 'fw_end + fw_stealth_eff() <= 19', '-> sect83']]
QA['knot_asserts_absent'] += [[32, '**You pick'],[32, '**If'],[128, '**You pick'],[128, '**If'],[147, '**You pick'],[147, '**If'],[169, '**You pick'],[169, '**If'],[196, '**You pick'],[196, '**If'],[202, '**You pick'],[202, '**If'],[240, '**You pick'],[240, '**If'],[241, '**You pick'],[241, '**If'],[275, '**You pick'],[275, '**If'],[287, '**You pick'],[287, '**If'],[342, '**You pick'],[342, '**If'],[349, '**You pick'],[349, '**If']]
QA['rules_asserts'] += ['VAR fw_last_fired_kind = 0', '~ fw_last_fired_kind = kind']
QA['rules_asserts_counts'].update({'fw_driving > 12': 4, 'fw_driving < 0': 4, 'fw_shooting > 12': 4, 'fw_shooting < 0': 4, 'fw_fieldcraft > 12': 4, 'fw_fieldcraft < 0': 4, 'fw_stealth > 12': 4, 'fw_stealth < 0': 4, 'fw_perception > 12': 4, 'fw_perception < 0': 4, '~ fw_last_fired_kind = 0': 2})
QA['harness_probe_extras'] = ['restore_end', 'spend_medikit', 'take_pack', 'give_medikit', 'refill_water', 'shoot_n_kinds', 'shoot_n_rounds', 'skill_kinds', 'last_fired_kind', 'shoot_n_max', 'combat_flags']
QA['harness_veteran_play'] = True

# --- Review round (decisions.log (k)): sect88/176 immediate
# round-limit legs (superseding the (e) post-combat reading),
# print-order fixes at sects 8/27/107, sect54 item<->code pairing
# needles, the remaining list-query cond pins, the fw_shoot_n
# charging guard, and harness probe/ledger extensions.
QA['knot_asserts'] += [[88, 'combat_round_limit = 5'],[88, 'combat_win_at_limit = 1'],[88, 'combat_round_limit = 0'],[176, 'combat_round_limit = 4'],[176, 'combat_win_at_limit = 1'],[176, 'combat_round_limit = 0'],[80, 'backpack_items ? Telescope'],[289, 'backpack_items ? Telescope'],[332, 'backpack_items ? Telescope'],[261, 'backpack_items ? SignalFlare'],[26, 'backpack_items ? Rope'],[54, '+ {backpack_items ? SolarTorch} [Erase the Solar Torch.] **Erase the Solar Torch.**<br>\n    -> fw_take_pack(1) -> // P2: sect54 item'], [54, '+ {backpack_items ? HEGrenade} [Erase the HE Grenade.] **Erase the HE Grenade.**<br>\n    -> fw_take_pack(2) -> // P2: sect54 item'], [54, '+ {backpack_items ? Binoculars} [Erase the Binoculars.] **Erase the Binoculars.**<br>\n    -> fw_take_pack(3) -> // P2: sect54 item'], [54, '+ {backpack_items ? Compass} [Erase the Compass.] **Erase the Compass.**<br>\n    -> fw_take_pack(4) -> // P2: sect54 item'], [54, '+ {backpack_items ? CBRadio} [Erase the CB Radio.] **Erase the CB Radio.**<br>\n    -> fw_take_pack(5) -> // P2: sect54 item'], [54, '+ {backpack_items ? SignalFlare} [Erase the Signal Flare.] **Erase the Signal Flare.**<br>\n    -> fw_take_pack(6) -> // P2: sect54 item'], [54, '+ {backpack_items ? FlexibleSaw} [Erase the Flexible Saw.] **Erase the Flexible Saw.**<br>\n    -> fw_take_pack(7) -> // P2: sect54 item'], [54, '+ {backpack_items ? GeigerCounter} [Erase the Geiger Counter.] **Erase the Geiger Counter.**<br>\n    -> fw_take_pack(8) -> // P2: sect54 item'], [54, '+ {backpack_items ? Rope} [Erase the Rope.] **Erase the Rope.**<br>\n    -> fw_take_pack(9) -> // P2: sect54 item'], [54, '+ {backpack_items ? Telescope} [Erase the Telescope.] **Erase the Telescope.**<br>\n    -> fw_take_pack(10) -> // P2: sect54 item'], [54, '+ {backpack_items ? WeldingTorch} [Erase the Welding Torch.] **Erase the Welding Torch.**<br>\n    -> fw_take_pack(11) -> // P2: sect54 item'], [54, '+ {backpack_items ? Oxyacetylene} [Erase the Oxyacetylene.] **Erase the Oxyacetylene.**<br>\n    -> fw_take_pack(12) -> // P2: sect54 item'], [54, '+ {backpack_items ? Siren} [Erase the Siren.] **Erase the Siren.**<br>\n    -> fw_take_pack(13) -> // P2: sect54 item'], [54, '+ {backpack_items ? LeviathanMissile} [Erase the Leviathan Missile.] **Erase the Leviathan Missile.**<br>\n    -> fw_take_pack(14) -> // P2: sect54 item'], [54, '+ {backpack_items ? BoltCutters} [Erase the Bolt Cutters.] **Erase the Bolt Cutters.**<br>\n    -> fw_take_pack(15) -> // P2: sect54 item'], [54, '+ {backpack_items ? FireExtinguisher} [Erase the Fire Extinguisher.] **Erase the Fire Extinguisher.**<br>\n    -> fw_take_pack(16) -> // P2: sect54 item'], [54, '+ {backpack_items ? BoxOfMatches} [Erase the Box of Matches.] **Erase the Box of Matches.**<br>\n    -> fw_take_pack(17) -> // P2: sect54 item']]
QA['knot_asserts_ordered'] += [[88, 'combat_round_limit = 5', '-> combat('],[176, 'combat_round_limit = 4', '-> combat('],[88, 'combat_result == "win"', '-> sect192'],[88, 'combat_result == "win"', '-> sect11'],[176, 'combat_result == "win"', '-> sect320'],[176, 'combat_result == "win"', '-> sect217'],[8, '~ fw_end = fw_end - 2', 'fw_offer_meal'],[27, '~ fw_end = fw_end - 3', 'fw_spend_medikit'],[27, 'fw_spend_medikit', 'fw_shoot(fw_last_fired_kind)'],[107, '~ fw_end = fw_end - 2', 'fw_spend_medikit']]
QA['knot_asserts_absent'] += [[88, 'combat_rounds <= 5'],[176, 'combat_rounds <= 4']]
QA['rules_asserts'] += ['n <= 8 and can_fire(kind) and p2_have >= p2_cost']
QA['fw_shoot_n_max'] = 8

QA['harness_min_obs'] = 12
QA['harness_veteran_min_obs'] = 12
QA['harness_expected_tags'] = 63
# Final review: pin the measured silent-marker sect set.
QA['silent_rnt_marker_sects'] = [9, 12, 23, 26, 30, 32, 39, 48, 58, 61, 65, 78, 84, 98, 109, 128, 132, 136, 142, 147, 153, 166, 167, 169, 172, 182, 189, 191, 196, 197, 202, 211, 212, 219, 239, 240, 241, 242, 246, 252, 257, 264, 268, 273, 275, 287, 290, 299, 301, 303, 305, 309, 319, 337, 338, 342, 349]
# Final review: exact-match pin for fuzz softlock sects
# (measured empty across all presets; any future all-gated
# dead end in the stateful walk fails loud).
QA['fuzz_softlock_allow'] = []
# Final review: BFS skill-kind whitelist (kinds dispatched
# in this book's rules.ink).
QA['state_bfs_skill_kinds'] = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 19, 20]
# Final review: exact multiplicity counts for tunnel-call
# knot pins (Book 4 shape; duplication must fail loud).
QA['knot_asserts_counts'] = [[12, 'fw_skill_test(roll, 19)', 1], [26, 'fw_skill_test(roll, 5)', 1], [39, 'fw_skill_test(roll, 10)', 1], [48, 'fw_skill_test(roll, 6)', 1], [65, 'fw_skill_test(roll, 3)', 1], [197, 'fw_skill_test(roll, 3)', 1], [257, 'fw_skill_test(roll, 3)', 1], [305, 'fw_skill_test(roll, 3)', 1], [109, 'fw_skill_test(roll, 5)', 1], [166, 'fw_skill_test(roll, 3)', 1], [167, 'fw_skill_test(roll, 2)', 1], [172, 'fw_skill_test(roll, 1)', 1], [211, 'fw_skill_test(roll, 10)', 1], [239, 'fw_skill_test(roll, 10)', 1], [252, 'fw_skill_test(roll, 2)', 1], [264, 'fw_skill_test(roll, 20)', 1], [290, 'fw_skill_test(roll, 10)', 1], [299, 'fw_skill_test(roll, 1)', 1], [338, 'fw_skill_test(roll, 10)', 1], [30, 'fw_skill_test(roll, 1)', 1], [30, 'fw_skill_test_total <= 4', 1], [58, 'fw_skill_test(roll, 3)', 1], [58, 'fw_skill_test_total <= 7', 1], [61, 'fw_skill_test(roll, 1)', 1], [61, 'fw_skill_test_total <= 10', 1], [78, 'fw_skill_test(roll, 1)', 1], [78, 'fw_skill_test_total <= 6', 1], [84, 'fw_skill_test(roll, 1)', 1], [84, 'fw_skill_test_total <= 8', 1], [98, 'fw_skill_test(roll, 1)', 1], [98, 'fw_skill_test_total <= 10', 1], [132, 'fw_skill_test(roll, 1)', 1], [132, 'fw_skill_test_total <= 10', 1], [136, 'fw_skill_test(roll, 2)', 1], [136, 'fw_skill_test_total <= 8', 1], [142, 'fw_skill_test(roll, 2)', 1], [142, 'fw_skill_test_total <= 3', 1], [153, 'fw_skill_test(roll, 3)', 1], [153, 'fw_skill_test_total <= 4', 1], [182, 'fw_skill_test(roll, 3)', 1], [182, 'fw_skill_test_total <= 6', 1], [189, 'fw_skill_test(roll, 5)', 1], [189, 'fw_skill_test_total <= 7', 1], [191, 'fw_skill_test(roll, 10)', 1], [191, 'fw_skill_test_total <= 7', 1], [212, 'fw_skill_test(roll, 1)', 1], [212, 'fw_skill_test_total <= 10', 1], [219, 'fw_skill_test(roll, 1)', 1], [219, 'fw_skill_test_total <= 7', 1], [242, 'fw_skill_test(roll, 3)', 1], [242, 'fw_skill_test_total <= 8', 1], [246, 'fw_skill_test(roll, 1)', 1], [246, 'fw_skill_test_total <= 11', 1], [268, 'fw_skill_test(roll, 3)', 1], [268, 'fw_skill_test_total <= 4', 1], [273, 'fw_skill_test(roll, 2)', 1], [273, 'fw_skill_test_total <= 3', 1], [301, 'fw_skill_test(roll, 4)', 1], [301, 'fw_skill_test_total <= 5', 1], [303, 'fw_skill_test(roll, 3)', 1], [303, 'fw_skill_test_total <= 7', 1], [309, 'fw_skill_test(roll, 9)', 1], [309, 'fw_skill_test_total <= 10', 1], [337, 'fw_skill_test(roll, 1)', 1], [337, 'fw_skill_test_total <= 7', 1], [133, 'fw_end + fw_shooting <= 8', 1], [181, 'fw_end + fw_shooting + fw_stealth_eff() <= 20', 1], [248, 'fw_end + fw_shooting <= 6', 1], [278, 'fw_end + fw_shooting <= 7', 1], [339, 'fw_end + fw_shooting <= 7', 1], [36, 'fw_shoot_n(3, fw_p2_rounds)', 1], [125, 'fw_shoot_n(4, fw_p2_rounds)', 1], [148, 'fw_shoot_n(1, fw_p2_rounds)', 1], [323, 'fw_shoot_n(2, fw_p2_rounds)', 1], [11, 'fw_give_meals(3)', 1], [43, 'fw_give_meals(12)', 1], [63, 'fw_give_meals(1)', 1], [150, 'fw_give_meals(3)', 1], [174, 'fw_give_meals(5)', 1], [192, 'fw_give_meals(3)', 1], [310, 'fw_give_meals(2)', 1], [11, 'fw_give_drinks(4)', 1], [174, 'fw_give_drinks(3)', 1], [192, 'fw_give_drinks(4)', 1], [310, 'fw_give_drinks(3)', 1], [69, 'fw_shoot(1)', 1], [69, 'fw_shoot(2)', 1], [69, 'fw_shoot(3)', 1], [69, 'fw_shoot(4)', 1], [86, 'fw_shoot(1)', 1], [86, 'fw_shoot(2)', 1], [86, 'fw_shoot(3)', 1], [86, 'fw_shoot(4)', 1], [8, 'fw_offer_meal', 1], [103, 'fw_offer_meal', 1], [135, 'fw_offer_meal', 1], [175, 'fw_offer_meal', 1], [209, 'fw_offer_meal', 1], [250, 'fw_offer_meal', 1], [283, 'fw_offer_meal', 1], [11, 'fw_give_pack(3)', 1], [11, 'fw_give_pack(4)', 1], [11, 'fw_give_pack(6)', 1], [11, 'fw_give_missile(1)', 1], [11, 'fw_give_missile(3)', 1], [11, 'fw_give_ammo(1, 4)', 1], [11, 'fw_give_ammo(3, 2)', 1], [11, 'fw_give_ammo(3, 3)', 1], [11, 'fw_give_ammo(1, 18)', 1], [11, 'fw_give_medikit(4)', 1], [54, 'fw_take_pack(1)', 1], [54, 'fw_take_pack(2)', 1], [54, 'fw_take_pack(3)', 1], [54, 'fw_take_pack(4)', 1], [54, 'fw_take_pack(5)', 1], [54, 'fw_take_pack(6)', 1], [54, 'fw_take_pack(7)', 1], [54, 'fw_take_pack(8)', 1], [54, 'fw_take_pack(9)', 1], [54, 'fw_take_pack(10)', 1], [54, 'fw_take_pack(11)', 1], [54, 'fw_take_pack(12)', 1], [54, 'fw_take_pack(13)', 1], [54, 'fw_take_pack(14)', 1], [54, 'fw_take_pack(15)', 1], [54, 'fw_take_pack(16)', 1], [54, 'fw_take_pack(17)', 1], [55, 'fw_give_ammo(1, 10)', 1], [55, 'fw_give_missile(1)', 1], [63, 'fw_give_ammo(1, 3)', 1], [63, 'fw_give_missile(1)', 1], [82, 'fw_give_ammo(2, 6)', 1], [82, 'fw_give_pack(2)', 1], [110, 'fw_restore_end(4)', 1], [114, 'fw_take_pack(2)', 1], [117, 'fw_give_ammo(1, 8)', 1], [117, 'fw_give_missile(1)', 1], [137, 'fw_give_medikit(2)', 1], [150, 'fw_give_ammo(2, 22)', 1], [150, 'fw_give_ammo(1, 10)', 1], [150, 'fw_give_ammo(2, 20)', 1], [150, 'fw_give_ammo(1, 15)', 1], [150, 'fw_give_medikit(8)', 1], [150, 'fw_give_missile(4)', 1], [150, 'fw_give_missile(1)', 1], [150, 'fw_give_pack(2)', 1], [150, 'fw_give_pack(5)', 1], [150, 'fw_give_pack(4)', 1], [150, 'fw_give_drinks(3)', 1], [152, 'fw_give_ammo(2, 6)', 1], [152, 'fw_give_ammo(3, 12)', 1], [152, 'fw_give_missile(4)', 1], [152, 'fw_give_missile(3)', 1], [152, 'fw_give_close(1)', 1], [152, 'fw_give_pack(1)', 1], [152, 'fw_give_pack(9)', 1], [165, 'fw_give_pack(1)', 1], [174, 'fw_give_medikit(2)', 1], [174, 'fw_give_pack(1)', 1], [174, 'fw_give_pack(9)', 1], [191, 'fw_take_pack(2)', 1], [192, 'fw_give_ammo(1, 4)', 1], [192, 'fw_give_ammo(3, 2)', 1], [192, 'fw_give_ammo(3, 3)', 1], [192, 'fw_give_ammo(1, 18)', 1], [192, 'fw_give_medikit(4)', 1], [192, 'fw_give_missile(1)', 1], [192, 'fw_give_missile(3)', 1], [192, 'fw_give_pack(3)', 1], [192, 'fw_give_pack(4)', 1], [192, 'fw_give_pack(6)', 1], [229, 'fw_give_pack(5)', 1], [238, 'fw_restore_end(4)', 1], [243, 'fw_give_pack(1)', 1], [247, 'fw_give_pack(16)', 1], [256, 'fw_restore_end(4)', 1], [272, 'fw_give_medikit(1)', 1], [310, 'fw_give_ammo(1, 18)', 1], [310, 'fw_give_ammo(1, 7)', 1], [310, 'fw_give_missile(2)', 1], [310, 'fw_give_missile(1)', 1], [310, 'fw_give_close(1)', 1], [310, 'fw_give_pack(4)', 1], [310, 'fw_give_pack(7)', 1], [310, 'fw_give_pack(6)', 1], [320, 'fw_give_pack(2)', 1], [320, 'fw_give_ammo(2, 6)', 1], [338, 'fw_take_pack(6)', 1], [33, 'fw_offer_drink', 1], [49, 'fw_offer_drink', 1], [150, 'fw_offer_drink', 1], [154, 'fw_offer_drink', 1], [156, 'fw_offer_drink', 1], [227, 'fw_offer_drink', 1], [286, 'fw_offer_drink', 2], [313, 'fw_offer_drink', 1], [12, 'fw_skill_test_total <= 21', 1], [12, 'fw_skill_test_total <= 28', 1], [26, 'fw_skill_test_total <= 9', 1], [39, 'fw_skill_test_total <= 12', 1], [39, 'fw_skill_test_total <= 16', 1], [48, 'fw_skill_test_total <= 8', 1], [48, 'fw_skill_test_total <= 12', 1], [65, 'fw_skill_test_total <= 9', 1], [109, 'fw_skill_test_total <= 9', 1], [142, 'fw_skill_test_total <= 7', 1], [153, 'fw_skill_test_total <= 8', 1], [166, 'fw_skill_test_total <= 4', 1], [166, 'fw_skill_test_total <= 9', 1], [167, 'fw_skill_test_total <= 9', 1], [172, 'fw_skill_test_total <= 9', 1], [197, 'fw_skill_test_total <= 9', 1], [211, 'fw_skill_test_total <= 9', 1], [239, 'fw_skill_test_total <= 8', 1], [239, 'fw_skill_test_total <= 13', 1], [252, 'fw_skill_test_total <= 6', 1], [252, 'fw_skill_test_total <= 10', 1], [257, 'fw_skill_test_total <= 9', 1], [264, 'fw_skill_test_total <= 18', 1], [264, 'fw_skill_test_total <= 22', 1], [273, 'fw_skill_test_total <= 7', 1], [290, 'fw_skill_test_total <= 8', 1], [290, 'fw_skill_test_total <= 13', 1], [299, 'fw_skill_test_total <= 9', 1], [305, 'fw_skill_test_total <= 9', 1], [338, 'fw_skill_test_total <= 9', 1], [27, 'fw_shoot(fw_last_fired_kind)', 1], [27, 'fw_spend_medikit', 1], [107, 'fw_spend_medikit', 2], [180, 'fw_refill_water_cost1', 1], [238, 'fw_refill_water ->', 1], [54, '+ {backpack_items ? SolarTorch} [Erase the Solar Torch.] **Erase the Solar Torch.**<br>\n    -> fw_take_pack(1) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? HEGrenade} [Erase the HE Grenade.] **Erase the HE Grenade.**<br>\n    -> fw_take_pack(2) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Binoculars} [Erase the Binoculars.] **Erase the Binoculars.**<br>\n    -> fw_take_pack(3) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Compass} [Erase the Compass.] **Erase the Compass.**<br>\n    -> fw_take_pack(4) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? CBRadio} [Erase the CB Radio.] **Erase the CB Radio.**<br>\n    -> fw_take_pack(5) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? SignalFlare} [Erase the Signal Flare.] **Erase the Signal Flare.**<br>\n    -> fw_take_pack(6) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? FlexibleSaw} [Erase the Flexible Saw.] **Erase the Flexible Saw.**<br>\n    -> fw_take_pack(7) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? GeigerCounter} [Erase the Geiger Counter.] **Erase the Geiger Counter.**<br>\n    -> fw_take_pack(8) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Rope} [Erase the Rope.] **Erase the Rope.**<br>\n    -> fw_take_pack(9) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Telescope} [Erase the Telescope.] **Erase the Telescope.**<br>\n    -> fw_take_pack(10) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? WeldingTorch} [Erase the Welding Torch.] **Erase the Welding Torch.**<br>\n    -> fw_take_pack(11) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Oxyacetylene} [Erase the Oxyacetylene.] **Erase the Oxyacetylene.**<br>\n    -> fw_take_pack(12) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? Siren} [Erase the Siren.] **Erase the Siren.**<br>\n    -> fw_take_pack(13) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? LeviathanMissile} [Erase the Leviathan Missile.] **Erase the Leviathan Missile.**<br>\n    -> fw_take_pack(14) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? BoltCutters} [Erase the Bolt Cutters.] **Erase the Bolt Cutters.**<br>\n    -> fw_take_pack(15) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? FireExtinguisher} [Erase the Fire Extinguisher.] **Erase the Fire Extinguisher.**<br>\n    -> fw_take_pack(16) -> // P2: sect54 item', 1], [54, '+ {backpack_items ? BoxOfMatches} [Erase the Box of Matches.] **Erase the Box of Matches.**<br>\n    -> fw_take_pack(17) -> // P2: sect54 item', 1]]
