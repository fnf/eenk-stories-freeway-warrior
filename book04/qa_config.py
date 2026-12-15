# QA config for Freeway Warrior Book 4 (data only).
# Phase 4 (decisions.log (i)): every pin below is a value
# measured from this book's generated chunks/rules (full-build
# gate output cross-checked against draft chunks and print),
# mirroring the Book 3 Phase 4 pin families. Image pins include
# the 4 Story-So-Far spot markers (small1-4.png in the main
# file, qa_full census logic: section markers + main-file).

QA = {
    'book': '04',
    'label_digit_re': r'(?i)\bsection\s+\d+\b|\bsect\.?\s*\d+\b|\b(?:turn|go|move|proceed|head)\s+to\s+\d+\b',
    'combat_call_re': '->\\s*combat\\(',
    'capped_re': 'combat_capped\\(\\s*"[^"]*"\\s*,\\s*\\d+\\s*,\\s*\\d+\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)\\s*,\\s*(\\d+)',
    'mech_kw_re': r'endurance|combat skill|random number|driving|shooting|field craft|stealth|perception|meals?|water|drink|medi-kit|ammunition|rounds?\b',
    'mech_code_re': r'fw_cs|fw_end|fw_end_max|fw_driving|fw_shooting|fw_fieldcraft|fw_stealth|fw_perception|\bmeals\b|water_drinks|medikit_units|ammo_9mm|ammo_762|ammo_12g|roll_rnt\(|require_meal\(|require_drink\(|use_medikit\(|check_death\(|combat\(|backpack_items|close_weapons|missile_weapons|backpack_count\(|close_weapon_count\(|missile_weapon_count\(|can_fire\(|fire_weapon\(|has_missile_weapon\(|temp_cs_mod|combat_round_limit|combat_rounds|fw_has_knife|fw_weapon_bonus|fw_stealth_eff\(|fw_last_combat_loss|fw_combat_end_before|fw_give_pack\(|fw_take_pack\(|fw_give_close\(|fw_take_close\(|fw_give_missile\(|fw_take_missile\(|fw_take_all_weapons|fw_take_all_pack|fw_give_meals\(|fw_take_all_meals|fw_give_medikit\(|fw_give_drinks\(|fw_refill_water|fw_give_ammo\(|fw_shoot\(|fw_shoot_n\(|fw_offer_meal|fw_offer_drink|fw_offer_medikit|fw_skill_test\(|fw_p2_rounds|fw_spend_medikit|fw_weapon_delay_rounds|fw_rounds_total|fw_combat_first_gloss|fw_combat_first_eloss|fw_combat_ignore_if_player_outdamaged|fw_combat_ignore_rounds|fw_combat_ignore_enemy_rounds|temp_cs_mod_start_round|fw_stealth_extra_penalty|fw_restore_end',
    'fw_combat_model': True,
    'montecarlo_enabled': True,
    'exploit_cycles_strict': True,
    'crt_path': '../engine/crt.ink',
    'expected_crt_sha256': 'c26ff5d7b233436e7c6b667863952738152e355315a0bb3fa9d7d382618ce18e',
    # Phase 4 measured pins (decisions.log (i); review round
    # (j) does not move combat/RNT/image/terminal counts):
    'expected_combat_knots': 26,
    'expected_combat_blocks': 26,
    'expected_rnt_knots': 62,
    'expected_combat_list': [5, 21, 24, 27, 56, 78, 83, 89, 105, 119, 122, 140, 159, 180, 181, 193, 203, 205, 234, 239, 268, 275, 284, 285, 303, 313],
    'expected_rnt_list': [18, 22, 31, 34, 42, 43, 44, 50, 62, 63, 65, 68, 70, 81, 82, 86, 88, 90, 101, 106, 109, 111, 123, 124, 133, 135, 144, 146, 158, 168, 169, 170, 175, 177, 190, 194, 209, 214, 221, 222, 223, 224, 226, 230, 236, 238, 245, 248, 254, 256, 266, 267, 272, 299, 302, 307, 316, 330, 336, 343, 346, 348],
    # 40 section markers + 4 story_so_far (main file) markers;
    # small1-4 are each also referenced from sections, so the
    # unique FILE count does not grow from the TSSF copies.
    'expected_image_markers': 44,
    'expected_image_files': 32,
    'expected_terminals': [26, 38, 75, 79, 87, 98, 108, 137, 142, 162, 164, 187, 197, 208, 261, 269, 287, 288, 297, 333, 350],
    'expected_combat_params': {'5': [[14, 18, 0, 0, -1]], '21': [[21, 26, 0, 0, -1]], '24': [[16, 21, 0, 0, -1]], '27': [[17, 20, 0, 0, -1]], '56': [[13, 22, 0, 0, -1]], '78': [[16, 26, 0, 0, -1]], '83': [[21, 26, 0, 0, -1]], '89': [[15, 23, 0, 0, -1]], '105': [[18, 20, 0, 0, -1]], '119': [[15, 25, 0, 0, -1]], '122': [[16, 28, 0, 0, -1]], '140': [[14, 19, 0, 0, -1]], '159': [[13, 20, 0, 0, -1]], '180': [[16, 24, 0, 0, -1]], '181': [[16, 24, 0, 0, -1]], '193': [[14, 27, 0, 0, -1]], '203': [[17, 10, 0, 0, -1]], '205': [[15, 23, 0, 0, -1]], '234': [[18, 20, 0, 0, -1]], '239': [[13, 13, 0, 0, -1]], '268': [[13, 25, 0, 0, -1]], '275': [[16, 23, 0, 0, -1]], '284': [[14, 24, 0, 0, -1]], '285': [[15, 23, 0, 0, -1]], '303': [[16, 24, 0, 0, -1]], '313': [[16, 24, 0, 0, -1]]},
    'expected_gated_count': 10,
    # Sect28 cluster (Phase 2 ruling, decisions.log (g)): print
    # entry is by turning to the sect337 answer number, with no
    # sect-to-sect link, so the cluster stays disconnected and
    # is orphan-listed whole per the Book 1/2 precedent (root
    # plus every sect reachable only through it).
    'orphan_allow': [16, 28, 284, 312],
    # Signal pins (exact-match measured uncovered sets, (i)):
    # ammo - 89/239/284 combat-rounds prose beside coded
    # ignore-rounds, 157 Rex Tyler's spent pistol, 207 Kate
    # almost out of ammunition beside the coded Rifle gate, 259
    # Rickenbacker's burst beside the coded missile gate, 225
    # evidence-inventory rounds listing, 276/301 enemy shotgun
    # fired in the air (+ 'turn round' false substring);
    # meal - 145 sparse colony meal, 155 shared meal, 250 a meal
    # she ate, 253 finishing-your-meal beside the coded restore
    # (none prints a chart erase); water - scenery/history/
    # idiom mentions (1 adequacy, 5 watery eyes, 55/174 well
    # story, 62 fresh-water well report, 84 river waters, 109
    # Gila ford, 118/244 colony supply in the compartment,
    # 144 damaged canteen in an empty car, 150 dry watercourses,
    # 152 hoped-for wash water, 159/291/306 brown-water swarm
    # metaphor, 175 rainwater gully/eyes watering, 204 colony
    # water fears, 238 dry watercourse, 320 water-ration bet,
    # 342 boiled water for the Atropine solution), enemy/companion
    # drinking (93/117/180/303 clansmen swigging canteens, 253
    # Kate drinking soup, 319 Rickenbacker offering water),
    # 100/319 too-short colonist supplies, 9 search-for-food-
    # and-water beside the coded meal offer, 243 colony queue/
    # Kate's ration beside the coded meal offer; medikit - 11
    # deferred conditional use (see mech_nodigit_allow), 173
    # pouch noticed (spend coded at successor sect265), 229
    # Kate's own Medi-kit (companion, no erase), 288 fruitless
    # serum search, 346 coded kind-14 roll (count read inside
    # fw_skill_test, no chunk token).
    'signal_nocode_allow': {'ammo': [4, 89, 157, 182, 199, 207, 225, 239, 259, 271, 276, 284, 301], 'meal': [145, 155, 250, 253], 'water': [1, 5, 9, 55, 62, 84, 93, 100, 109, 117, 118, 144, 150, 152, 159, 174, 175, 180, 204, 238, 243, 244, 253, 291, 303, 306, 319, 320, 342], 'medikit': [11, 173, 229, 288, 346]},
    # Measured digit+keyword prose, no chart instruction (i):
    # 1 colony/food-and-water adequacy, 37/94/157/217/331 plaza
    # 'around'+DC1 false hits (37/94 shots charged at sect14),
    # 40 Interstate 8 + completed drive, 55 Interstate 8 + well
    # story (Plastic Tube inert), 84 Interstate 10 + river waters,
    # 93/117 100-yards scene (enemy canteen swig), 100/319 stitch
    # food/water shortage narrative, 155 shared meal (no erase),
    # 225 stitch evidence inventory (not loot), 235 Interstate 10
    # + driving mirror, 329 completed driving manoeuvre, 11 the
    # deferred conditional Medi-kit restore (see nodigit below).
    # Sect290 left the set when its menu firings were coded (i).
    # Review round (j) adds 4/182/199/271: hit-leg deductions for
    # the sect154 shots, now charged once at the predecessor
    # menu (the sect37/94 at-sect14 pattern).
    'mech_untodoed_allow': [1, 4, 11, 37, 40, 55, 84, 93, 94, 100, 117, 155, 157, 182, 199, 217, 225, 235, 271, 319, 329, 331],
    # Generic wizard/tunnel smoke needles (verified present in
    # book04/rules.ink); directed knot/choice/rule asserts are
    # the Phase 4 blocks at the tail of this file plus the
    # review round (j) blocks appended after them.
    'rules_asserts': ['- (pack_page2)', '[Next page.]', '[Previous page.]', '=== fw_chart_items ===', '=== veteran_character ===', '=== new_character_new ===', '=== new_character ===', '=== fw_allocate_skills ===', '=== fw_skill_test(pick, kind) ===', '=== fw_give_pack(code) ===', '=== fw_give_ammo(cal, n) ===', '=== fw_offer_drink ===', '~ fw_skill_points_left = 4', 'fw_cs > 19', 'fw_end_max > 29', 'medikit_units > 12', 'water_drinks > 4', '[Signal Flare.] **Signal Flare.**<br>', 'LIST BackpackItems = SolarTorch, HEGrenade, Binoculars, Compass, CBRadio, SignalFlare, FlexibleSaw, GeigerCounter, Rope, Telescope, WeldingTorch, Oxyacetylene, Siren, LeviathanMissile, BoltCutters, FireExtinguisher, BoxOfMatches', '[New hero.]', '[Veteran hero.]'],
    'rules_asserts_counts': {},
    'state_bfs_strict': True,
    'state_bfs_skill_lo': 0,
    'state_bfs_skill_hi': 16,
    'state_bfs_creation_med': [0, 12],
    'state_bfs_veteran_initial': True,
    'state_bfs_stealth_pack_codes': [],
    # Derivation (i): 20 Phase 2 hand-RNT sects (18 skill totals
    # incl. sect44 kind21 + parity 86/222), 4 candidate re-codes
    # (170/175 kind22, 190/272 kind21), 28 Phase 3 skill_rnt rows
    # = 52 mixed sects. Review round (j) adds sects 31/169/177/
    # 343 (skill totals the draft left as pure picks - see
    # decisions.log (j)): 56 mixed. Pure picks left:
    # [62,88,90,109,124,135].
    'rnt_mix_skip': [18, 22, 31, 34, 42, 43, 44, 50, 63, 65, 68, 70, 81, 82, 86, 101, 106, 111, 123, 133, 144, 146, 158, 168, 169, 170, 175, 177, 190, 194, 209, 214, 221, 222, 223, 224, 226, 230, 236, 238, 245, 248, 254, 256, 266, 267, 272, 299, 302, 307, 316, 330, 336, 343, 346, 348],
    # Readability armed (Book 3 (g) pattern): split-long pages
    # resolve every knot (diagnostic count 0, max wrapped 39.5).
    'readability_fail': True,
    'readability_split_marker': '// P1: split long',
    'readability_allow': [],
    'danger_choices': {},
    'raw_choice_many_max': 8,
    'raw_choice_many_allow': [],
    'knot_asserts': [],
    'knot_asserts_ordered': [],
    'knot_asserts_absent': [],
    'choice_asserts': [],
    'state_bfs_max_expansions': 2000000,
    'state_bfs_allow': [],
    'state_bfs_strict_unknowns': True,
    'harness_steps': 300,
    'harness_rnt': 5,
    'harness_seed': 1,
    'nodigit_scan': True,
    # Sect11 only (i): deferred conditional Medi-kit use prints
    # 'restore 1 ENDURANCE' uncoded - optional, >=3-units gate,
    # footnote (3) leaves two readings (+1 over usual 3, or 1
    # instead of 3); no existing tunnel codes it faithfully.
    'mech_nodigit_allow': [11],
    'presentation_audit_extra': True,
    'harness_ledger_extra_fields': [['PR', 'fw_p2_rounds', 'p2_rounds'], ['LK', 'fw_last_fired_kind', 'last_kind'], ['CIF', 'combat_ignore_first', 'combat_ignore_first'], ['CIR', 'fw_combat_ignore_rounds', 'combat_ignore_rounds'], ['ELR', 'fw_combat_evasion_last_round', 'evasion_last'], ['WDL', 'fw_weapon_delay_rounds', 'weapon_delay'], ['CRL', 'combat_round_limit', 'round_limit'], ['CWL', 'combat_win_at_limit', 'win_at_limit']],
    # Book 4 kinds beyond 1-16 (g)/(h)/(j): 19 END+Driving
    # (sect238, Book 3 formula), 21 END+Perception (44/190/272),
    # 22 END alone (170/175), 23 Field Craft + possession bonus
    # (sect343, review round (j) probe P64). Kinds 17/18 (B2)
    # and 20 (B3) reserved. harness_expected_tags pins the probe
    # set size (review round (j); absent key = no-op in Books 1-3).
    'harness_skill_probe_kinds': [19, 21, 22, 23],
    'harness_expected_tags': 65,
    'harness_probe_extras': ['restore_end', 'spend_medikit', 'take_pack', 'give_medikit', 'refill_water', 'shoot_n_kinds', 'shoot_n_rounds', 'skill_kinds', 'last_fired_kind', 'shoot_n_max', 'combat_flags'],
    'harness_veteran_play': True,
    'fw_shoot_n_max': 8,
    'harness_min_obs': 20,
    'harness_veteran_min_obs': 20,
}

# --- Phase 4 (decisions.log (i)): directed pins measured from
# this book's chunks/rules/verdicts (combat sub-mechanics, every
# fw_skill_test kind/threshold/target incl. kinds 19/21/22,
# parity sects, sect45 thresh, nav gates/fact diverts, offers/
# restores, Phase 4 loot consumables, predecessor-menu firings
# at sects 14/126/154/290, absent pins for the 52 silent sects).

QA['knot_asserts'] = [[18, 'fw_skill_test(roll, 1)'],[22, 'fw_skill_test(roll, 5)'],[34, 'fw_skill_test(roll, 1)'],[42, 'fw_skill_test(roll, 1)'],[43, 'fw_skill_test(roll, 3)'],[44, 'fw_skill_test(roll, 21)'],[50, 'fw_skill_test(roll, 2)'],[63, 'fw_skill_test(roll, 2)'],[65, 'fw_skill_test(roll, 1)'],[68, 'fw_skill_test(roll, 1)'],[70, 'fw_skill_test(roll, 11)'],[81, 'fw_skill_test(roll, 1)'],[82, 'fw_skill_test(roll, 1)'],[101, 'fw_skill_test(roll, 1)'],[106, 'fw_skill_test(roll, 1)'],[111, 'fw_skill_test(roll, 3)'],[123, 'fw_skill_test(roll, 1)'],[133, 'fw_skill_test(roll, 1)'],[144, 'fw_skill_test(roll, 10)'],[146, 'fw_skill_test(roll, 1)'],[158, 'fw_skill_test(roll, 11)'],[168, 'fw_skill_test(roll, 5)'],[170, 'fw_skill_test(roll, 22)'],[175, 'fw_skill_test(roll, 22)'],[190, 'fw_skill_test(roll, 21)'],[194, 'fw_skill_test(roll, 3)'],[209, 'fw_skill_test(roll, 1)'],[214, 'fw_skill_test(roll, 13)'],[221, 'fw_skill_test(roll, 3)'],[223, 'fw_skill_test(roll, 2)'],[224, 'fw_skill_test(roll, 13)'],[226, 'fw_skill_test(roll, 1)'],[230, 'fw_skill_test(roll, 1)'],[236, 'fw_skill_test(roll, 1)'],[238, 'fw_skill_test(roll, 19)'],[245, 'fw_skill_test(roll, 13)'],[248, 'fw_skill_test(roll, 1)'],[254, 'fw_skill_test(roll, 1)'],[256, 'fw_skill_test(roll, 3)'],[266, 'fw_skill_test(roll, 2)'],[267, 'fw_skill_test(roll, 1)'],[272, 'fw_skill_test(roll, 21)'],[299, 'fw_skill_test(roll, 1)'],[302, 'fw_skill_test(roll, 1)'],[307, 'fw_skill_test(roll, 1)'],[316, 'fw_skill_test(roll, 6)'],[330, 'fw_skill_test(roll, 4)'],[336, 'fw_skill_test(roll, 1)'],[346, 'fw_skill_test(roll, 14)'],[348, 'fw_skill_test(roll, 2)'],[18, 'fw_skill_test_total <= 5'],[22, 'fw_skill_test_total <= 9'],[34, 'fw_skill_test_total <= 9'],[42, 'fw_skill_test_total <= 9'],[43, 'fw_skill_test_total <= 5'],[43, 'fw_skill_test_total <= 9'],[44, 'fw_skill_test_total <= 29'],[50, 'fw_skill_test_total <= 5'],[50, 'fw_skill_test_total <= 8'],[63, 'fw_skill_test_total <= 7'],[63, 'fw_skill_test_total <= 10'],[65, 'fw_skill_test_total <= 9'],[68, 'fw_skill_test_total <= 9'],[70, 'fw_skill_test_total <= 9'],[81, 'fw_skill_test_total <= 6'],[82, 'fw_skill_test_total <= 9'],[101, 'fw_skill_test_total <= 7'],[106, 'fw_skill_test_total <= 8'],[111, 'fw_skill_test_total <= 9'],[123, 'fw_skill_test_total <= 9'],[133, 'fw_skill_test_total <= 10'],[144, 'fw_skill_test_total <= 13'],[146, 'fw_skill_test_total <= 5'],[158, 'fw_skill_test_total <= 10'],[168, 'fw_skill_test_total <= 11'],[170, 'fw_skill_test_total <= 24'],[175, 'fw_skill_test_total <= 24'],[190, 'fw_skill_test_total <= 26'],[194, 'fw_skill_test_total <= 8'],[209, 'fw_skill_test_total <= 7'],[214, 'fw_skill_test_total <= 22'],[221, 'fw_skill_test_total <= 5'],[221, 'fw_skill_test_total <= 9'],[223, 'fw_skill_test_total <= 7'],[223, 'fw_skill_test_total <= 10'],[224, 'fw_skill_test_total <= 25'],[224, 'fw_skill_test_total <= 29'],[226, 'fw_skill_test_total <= 6'],[230, 'fw_skill_test_total <= 8'],[236, 'fw_skill_test_total <= 5'],[238, 'fw_skill_test_total <= 27'],[245, 'fw_skill_test_total <= 22'],[248, 'fw_skill_test_total <= 7'],[254, 'fw_skill_test_total <= 9'],[256, 'fw_skill_test_total <= 7'],[266, 'fw_skill_test_total <= 8'],[267, 'fw_skill_test_total <= 8'],[272, 'fw_skill_test_total <= 17'],[299, 'fw_skill_test_total <= 5'],[302, 'fw_skill_test_total <= 7'],[307, 'fw_skill_test_total <= 7'],[316, 'fw_skill_test_total <= 9'],[316, 'fw_skill_test_total <= 14'],[330, 'fw_skill_test_total <= 7'],[336, 'fw_skill_test_total <= 10'],[346, 'fw_skill_test_total <= 12'],[348, 'fw_skill_test_total <= 7'],[348, 'fw_skill_test_total <= 10'],[24, 'fw_weapon_delay_rounds = 1'],[24, 'fw_weapon_delay_rounds = 0'],[119, 'fw_weapon_delay_rounds = 1'],[119, 'fw_weapon_delay_rounds = 0'],[122, 'fw_weapon_delay_rounds = 1'],[122, 'fw_weapon_delay_rounds = 0'],[193, 'fw_weapon_delay_rounds = 1'],[193, 'fw_weapon_delay_rounds = 0'],[140, 'fw_weapon_delay_rounds = 2'],[140, 'fw_weapon_delay_rounds = 0'],[268, 'fw_weapon_delay_rounds = 2'],[268, 'fw_weapon_delay_rounds = 0'],[5, 'combat_ignore_first = 1'],[5, 'combat_ignore_first = 0'],[181, 'combat_ignore_first = 1'],[181, 'combat_ignore_first = 0'],[205, 'combat_ignore_first = 1'],[205, 'combat_ignore_first = 0'],[285, 'combat_ignore_first = 1'],[285, 'combat_ignore_first = 0'],[313, 'combat_ignore_first = 1'],[313, 'combat_ignore_first = 0'],[89, 'fw_combat_ignore_rounds = 2'],[89, 'fw_combat_ignore_rounds = 0'],[239, 'fw_combat_ignore_rounds = 2'],[239, 'fw_combat_ignore_rounds = 0'],[284, 'fw_combat_ignore_rounds = 2'],[284, 'fw_combat_ignore_rounds = 0'],[234, 'fw_weapon_bonus = 2'],[234, 'fw_weapon_bonus = 0'],[275, 'combat_round_limit = 4'],[275, 'combat_win_at_limit = 1'],[275, 'combat_round_limit = 0'],[119, '~ fw_end = fw_end - 1'],[350, 'fw_victory_chart'],[78, 'fw_shoot(1)'],[95, 'fw_shoot(4)'],[122, 'fw_shoot(2)'],[193, 'fw_shoot(4)'],[268, 'fw_shoot(3)'],[8, 'close_weapon_count() == 0'],[59, 'missile_weapon_count() > 0'],[259, 'missile_weapon_count() > 0'],[282, 'missile_weapon_count() > 0'],[314, 'missile_weapon_count() > 0'],[304, 'backpack_items ? HEGrenade'],[130, 'backpack_items ? HEGrenade'],[41, 'backpack_items ? HEGrenade'],[198, 'backpack_items ? HEGrenade'],[196, 'backpack_items ? HEGrenade'],[196, 'missile_weapon_count() > 0'],[9, 'fw_offer_meal'],[16, 'fw_offer_drink'],[85, 'fw_offer_drink'],[97, 'fw_offer_drink'],[104, 'fw_offer_drink'],[110, 'fw_offer_drink'],[129, 'fw_offer_drink'],[129, 'fw_offer_meal'],[150, 'fw_restore_end(2)'],[151, 'fw_offer_drink'],[172, 'fw_offer_drink'],[172, 'fw_offer_meal'],[183, 'fw_offer_drink'],[184, 'fw_offer_drink'],[200, 'fw_offer_drink'],[229, 'fw_restore_end(3)'],[232, 'fw_offer_drink'],[243, 'fw_offer_meal'],[253, 'fw_restore_end(3)'],[312, 'fw_offer_drink'],[45, 'fw_end + fw_driving <= 24'],[45, 'fw_end + fw_driving <= 30'],[51, 'fw_give_drinks(2)'],[51, 'fw_give_meals(1)'],[242, 'fw_give_drinks(2)'],[242, 'fw_give_meals(1)'],[305, 'fw_give_meals(5)'],[335, 'fw_give_meals(1)'],[86, 'roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8'],[222, 'roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8'],[19, 'backpack_items ? SolarTorch'],[19, 'backpack_items ? BoxOfMatches'],[96, 'backpack_items ? Binoculars'],[96, 'backpack_items ? Telescope'],[115, 'backpack_items ? Binoculars'],[115, 'backpack_items ? Telescope'],[300, 'backpack_items ? Binoculars'],[300, 'backpack_items ? Telescope'],[207, 'missile_weapons ? Rifle'],[218, 'can_fire(1) or can_fire(2) or can_fire(3) or can_fire(4)'],[318, 'backpack_items ? CBRadio']]
QA['knot_asserts_ordered'] = [[18, 'fw_skill_test_total <= 5', '-> sect98'],[22, 'fw_skill_test_total <= 9', '-> sect130'],[34, 'fw_skill_test_total <= 9', '-> sect186'],[42, 'fw_skill_test_total <= 9', '-> sect328'],[43, 'fw_skill_test_total <= 5', '-> sect162'],[43, 'fw_skill_test_total <= 9', '-> sect292'],[44, 'fw_skill_test_total <= 29', '-> sect140'],[50, 'fw_skill_test_total <= 5', '-> sect137'],[50, 'fw_skill_test_total <= 8', '-> sect6'],[63, 'fw_skill_test_total <= 7', '-> sect58'],[63, 'fw_skill_test_total <= 10', '-> sect201'],[65, 'fw_skill_test_total <= 9', '-> sect194'],[68, 'fw_skill_test_total <= 9', '-> sect313'],[70, 'fw_skill_test_total <= 9', '-> sect205'],[81, 'fw_skill_test_total <= 6', '-> sect275'],[82, 'fw_skill_test_total <= 9', '-> sect94'],[101, 'fw_skill_test_total <= 7', '-> sect275'],[106, 'fw_skill_test_total <= 8', '-> sect94'],[111, 'fw_skill_test_total <= 9', '-> sect273'],[123, 'fw_skill_test_total <= 9', '-> sect194'],[133, 'fw_skill_test_total <= 10', '-> sect313'],[144, 'fw_skill_test_total <= 13', '-> sect298'],[146, 'fw_skill_test_total <= 5', '-> sect205'],[158, 'fw_skill_test_total <= 10', '-> sect287'],[168, 'fw_skill_test_total <= 11', '-> sect21'],[170, 'fw_skill_test_total <= 24', '-> sect269'],[175, 'fw_skill_test_total <= 24', '-> sect261'],[190, 'fw_skill_test_total <= 26', '-> sect159'],[194, 'fw_skill_test_total <= 8', '-> sect38'],[209, 'fw_skill_test_total <= 7', '-> sect94'],[214, 'fw_skill_test_total <= 22', '-> sect134'],[221, 'fw_skill_test_total <= 5', '-> sect162'],[221, 'fw_skill_test_total <= 9', '-> sect292'],[223, 'fw_skill_test_total <= 7', '-> sect58'],[223, 'fw_skill_test_total <= 10', '-> sect201'],[224, 'fw_skill_test_total <= 25', '-> sect333'],[224, 'fw_skill_test_total <= 29', '-> sect170'],[226, 'fw_skill_test_total <= 6', '-> sect275'],[230, 'fw_skill_test_total <= 8', '-> sect313'],[236, 'fw_skill_test_total <= 5', '-> sect33'],[238, 'fw_skill_test_total <= 27', '-> sect87'],[245, 'fw_skill_test_total <= 22', '-> sect108'],[248, 'fw_skill_test_total <= 7', '-> sect328'],[254, 'fw_skill_test_total <= 9', '-> sect94'],[256, 'fw_skill_test_total <= 7', '-> sect330'],[266, 'fw_skill_test_total <= 8', '-> sect142'],[267, 'fw_skill_test_total <= 8', '-> sect328'],[272, 'fw_skill_test_total <= 17', '-> sect63'],[299, 'fw_skill_test_total <= 5', '-> sect98'],[302, 'fw_skill_test_total <= 7', '-> sect328'],[307, 'fw_skill_test_total <= 7', '-> sect275'],[316, 'fw_skill_test_total <= 9', '-> sect113'],[316, 'fw_skill_test_total <= 14', '-> sect294'],[330, 'fw_skill_test_total <= 7', '-> sect92'],[336, 'fw_skill_test_total <= 10', '-> sect313'],[346, 'fw_skill_test_total <= 12', '-> sect288'],[348, 'fw_skill_test_total <= 7', '-> sect58'],[348, 'fw_skill_test_total <= 10', '-> sect201'],[234, 'fw_weapon_bonus = 2', '-> combat('],[275, 'combat_round_limit = 4', '-> combat('],[119, '~ fw_end = fw_end - 1', '-> combat('],[45, 'fw_end + fw_driving <= 24', '-> sect187'],[45, 'fw_end + fw_driving <= 30', '-> sect165'],[86, 'roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8', '-> sect197'],[222, 'roll == 0 or roll == 2 or roll == 4 or roll == 6 or roll == 8', '-> sect73']]
QA['knot_asserts_absent'] = [[18, '**You pick'],[18, '**If'],[22, '**You pick'],[22, '**If'],[34, '**You pick'],[34, '**If'],[42, '**You pick'],[42, '**If'],[43, '**You pick'],[43, '**If'],[44, '**You pick'],[44, '**If'],[50, '**You pick'],[50, '**If'],[63, '**You pick'],[63, '**If'],[65, '**You pick'],[65, '**If'],[68, '**You pick'],[68, '**If'],[70, '**You pick'],[70, '**If'],[81, '**You pick'],[81, '**If'],[82, '**You pick'],[82, '**If'],[86, '**You pick'],[86, '**If'],[101, '**You pick'],[101, '**If'],[106, '**You pick'],[106, '**If'],[111, '**You pick'],[111, '**If'],[123, '**You pick'],[123, '**If'],[133, '**You pick'],[133, '**If'],[144, '**You pick'],[144, '**If'],[146, '**You pick'],[146, '**If'],[158, '**You pick'],[158, '**If'],[168, '**You pick'],[168, '**If'],[170, '**You pick'],[170, '**If'],[175, '**You pick'],[175, '**If'],[190, '**You pick'],[190, '**If'],[194, '**You pick'],[194, '**If'],[209, '**You pick'],[209, '**If'],[214, '**You pick'],[214, '**If'],[221, '**You pick'],[221, '**If'],[222, '**You pick'],[222, '**If'],[223, '**You pick'],[223, '**If'],[224, '**You pick'],[224, '**If'],[226, '**You pick'],[226, '**If'],[230, '**You pick'],[230, '**If'],[236, '**You pick'],[236, '**If'],[238, '**You pick'],[238, '**If'],[245, '**You pick'],[245, '**If'],[248, '**You pick'],[248, '**If'],[254, '**You pick'],[254, '**If'],[256, '**You pick'],[256, '**If'],[266, '**You pick'],[266, '**If'],[267, '**You pick'],[267, '**If'],[272, '**You pick'],[272, '**If'],[299, '**You pick'],[299, '**If'],[302, '**You pick'],[302, '**If'],[307, '**You pick'],[307, '**If'],[316, '**You pick'],[316, '**If'],[330, '**You pick'],[330, '**If'],[336, '**You pick'],[336, '**If'],[346, '**You pick'],[346, '**If'],[348, '**You pick'],[348, '**If']]
QA['choice_asserts'] = [[14, 82, 'fw_shoot(1)'],[14, 209, 'fw_shoot(2)'],[14, 254, 'fw_shoot(4)'],[14, 106, 'fw_shoot(3)'],[126, 18, 'fw_shoot(1)'],[126, 70, 'fw_shoot(2)'],[126, 299, 'fw_shoot(4)'],[126, 146, 'fw_shoot(3)'],[154, 42, 'fw_shoot(1)'],[154, 248, 'fw_shoot(2)'],[154, 267, 'fw_shoot(4)'],[154, 302, 'fw_shoot(3)'],[290, 307, 'fw_shoot(1)'],[290, 226, 'fw_shoot(2)'],[290, 101, 'fw_shoot(4)'],[290, 81, 'fw_shoot(3)']]
QA['rules_asserts'] += ['{ kind == 19:'+chr(10)+'    ~ p2_add = fw_end + fw_driving', '{ kind == 21:'+chr(10)+'    ~ p2_add = fw_end + fw_perception', '{ kind == 22:'+chr(10)+'    ~ p2_add = fw_end', 'n <= 8 and can_fire(kind) and p2_have >= p2_cost', 'VAR fw_last_fired_kind = 0', '~ fw_last_fired_kind = kind']
QA['rules_asserts_counts'].update({'~ backpack_items += SignalFlare': 3, '~ backpack_items += BoxOfMatches': 2, 'fw_stealth_extra_penalty = 2': 0, 'fw_driving > 12': 4, 'fw_driving < 0': 4, 'fw_shooting > 12': 4, 'fw_shooting < 0': 4, 'fw_fieldcraft > 12': 4, 'fw_fieldcraft < 0': 4, 'fw_stealth > 12': 4, 'fw_stealth < 0': 4, 'fw_perception > 12': 4, 'fw_perception < 0': 4, '~ fw_last_fired_kind = 0': 2})
# --- Review round (j) (decisions.log (j)): sects 31/169/177/343
# skill totals, sect213 nav divert, sect270 predecessor charges,
# sect154 single-charge absent pins, loot/loss exact-arg pins,
# else-target adjacency for every skill/parity/thresh/pure-pick
# roll, nav two-line adjacency, gated-choice binding, sect275
# result gates, multiplicity ordered pins, rules smoke needles.
QA['knot_asserts'] += [[31, 'fw_skill_test(roll, 12)'], [31, 'fw_skill_test_total <= 12'], [169, 'fw_skill_test(roll, 10)'], [169, 'fw_skill_test_total <= 14'], [177, 'fw_skill_test(roll, 1)'], [177, 'fw_skill_test_total <= 8'], [343, 'fw_skill_test(roll, 23)'], [343, 'fw_skill_test_total <= 8'], [18, '- else:\n    -> sect285'], [31, '- else:\n    -> sect258'], [45, '- else:\n    -> sect274'], [50, '- else:\n    -> sect240'], [81, '- else:\n    -> sect191'], [86, '- else:\n    -> sect73'], [101, '- else:\n    -> sect191'], [106, '- else:\n    -> sect37'], [133, '- else:\n    -> sect192'], [144, '- else:\n    -> sect176'], [146, '- else:\n    -> sect132'], [158, '- else:\n    -> sect46'], [168, '- else:\n    -> sect8'], [169, '- else:\n    -> sect139'], [177, '- else:\n    -> sect345'], [194, '- else:\n    -> sect257'], [209, '- else:\n    -> sect37'], [214, '- else:\n    -> sect66'], [222, '- else:\n    -> sect197'], [226, '- else:\n    -> sect191'], [230, '- else:\n    -> sect192'], [236, '- else:\n    -> sect143'], [238, '- else:\n    -> sect174'], [245, '- else:\n    -> sect116'], [248, '- else:\n    -> sect4'], [256, '- else:\n    -> sect212'], [266, '- else:\n    -> sect219'], [267, '- else:\n    -> sect199'], [299, '- else:\n    -> sect285'], [302, '- else:\n    -> sect182'], [307, '- else:\n    -> sect191'], [330, '- else:\n    -> sect280'], [336, '- else:\n    -> sect192'], [343, '- else:\n    -> sect7'], [346, '- else:\n    -> sect110'], [43, 'fw_take_pack(5)'], [47, 'fw_give_pack(15)'], [51, 'fw_give_pack(3)'], [51, 'fw_give_pack(2)'], [51, 'fw_give_missile(2)'], [51, 'fw_give_missile(1)'], [51, 'fw_give_ammo(1, 28)'], [60, 'fw_give_pack(16)'], [60, 'fw_give_medikit(3)'], [76, 'fw_refill_water'], [99, 'fw_give_close(1)'], [99, 'fw_give_ammo(1, 2)'], [99, 'fw_give_ammo(3, 4)'], [99, 'fw_give_ammo(2, 5)'], [105, 'fw_give_close(1)'], [107, 'fw_take_pack(2)'], [110, 'fw_spend_medikit'], [118, 'fw_take_pack(16)'], [148, 'fw_give_pack(4)'], [148, 'fw_give_missile(1)'], [148, 'fw_give_ammo(1, 5)'], [167, 'fw_give_pack(1)'], [167, 'fw_give_missile(4)'], [167, 'fw_give_ammo(2, 8)'], [206, 'fw_give_pack(8)'], [211, 'fw_restore_end(3)'], [211, 'fw_refill_water'], [212, 'fw_take_pack(2)'], [215, 'fw_give_missile(3)'], [215, 'fw_give_ammo(3, 2)'], [215, 'fw_give_medikit(4)'], [239, 'fw_take_pack(2)'], [242, 'fw_give_pack(3)'], [242, 'fw_give_pack(2)'], [242, 'fw_give_missile(2)'], [242, 'fw_give_missile(1)'], [242, 'fw_give_ammo(1, 28)'], [265, 'fw_spend_medikit'], [305, 'fw_give_pack(1)'], [305, 'fw_give_pack(3)'], [305, 'fw_give_pack(2)'], [305, 'fw_give_pack(9)'], [305, 'fw_give_missile(2)'], [305, 'fw_give_ammo(1, 12)'], [312, 'fw_give_pack(1)'], [312, 'fw_give_missile(1)'], [312, 'fw_give_ammo(1, 10)'], [312, 'fw_give_drinks(2)'], [322, 'fw_give_missile(1)'], [322, 'fw_give_ammo(1, 5)'], [322, 'fw_give_medikit(1)'], [330, 'fw_take_pack(2)'], [335, 'fw_give_pack(2)'], [335, 'fw_give_missile(1)'], [335, 'fw_give_ammo(1, 14)'], [341, 'fw_give_missile(1)'], [341, 'fw_give_missile(4)'], [341, 'fw_give_ammo(2, 5)'], [341, 'fw_give_ammo(1, 18)'], [341, 'fw_give_ammo(3, 3)'], [344, 'fw_give_pack(1)'], [344, 'fw_give_pack(15)'], [6, '~ fw_end = fw_end - 2'], [16, '~ fw_end = fw_end - 2'], [58, '~ fw_end = fw_end - 5'], [73, '~ fw_end = fw_end - 3'], [76, '~ fw_end = fw_end - 4'], [102, '~ fw_end = fw_end - 2'], [110, '~ fw_end = fw_end - 2'], [111, '~ fw_end = fw_end - 2'], [113, '~ fw_end = fw_end - 4'], [134, '~ fw_end = fw_end - 10'], [139, '~ fw_end = fw_end - 2'], [153, '~ fw_end = fw_end - 2'], [165, '~ fw_end = fw_end - 4'], [170, '~ fw_end = fw_end - 2'], [185, '~ fw_end = fw_end - 5'], [201, '~ fw_end = fw_end - 3'], [216, '~ fw_end = fw_end - 2'], [232, '~ fw_end = fw_end - 2'], [244, '~ fw_end = fw_end - 4'], [257, '~ fw_end = fw_end - 1'], [273, '~ fw_end = fw_end - 5'], [280, '~ fw_end = fw_end - 1'], [292, '~ fw_end = fw_end - 2'], [294, '~ fw_end = fw_end - 2'], [298, '~ fw_end = fw_end - 2'], [312, '~ fw_end = fw_end - 2'], [330, '~ fw_end = fw_end - 3'], [62, 'roll <= 2'], [62, '- else:\n    -> sect238'], [88, 'roll <= 3'], [88, '- else:\n    -> sect180'], [90, 'roll <= 6'], [90, '- else:\n    -> sect79'], [109, 'roll <= 4'], [109, '- else:\n    -> sect114'], [124, 'roll <= 4'], [124, '- else:\n    -> sect266'], [135, 'roll <= 3'], [135, '- else:\n    -> sect303'], [19, '{backpack_items ? SolarTorch:\n    ~ nav_item = 1'], [19, '{backpack_items ? BoxOfMatches:\n    ~ nav_item = 1'], [19, '{nav_item:\n    -> sect190'], [19, '- else:\n    -> sect44'], [96, '{backpack_items ? Binoculars:\n    ~ nav_item = 1'], [96, '{backpack_items ? Telescope:\n    ~ nav_item = 1'], [96, '{nav_item:\n    -> sect49'], [96, '- else:\n    -> sect223'], [115, '{backpack_items ? Binoculars:\n    ~ nav_item = 1'], [115, '{backpack_items ? Telescope:\n    ~ nav_item = 1'], [115, '{nav_item:\n    -> sect276'], [115, '- else:\n    -> sect301'], [300, '{backpack_items ? Binoculars:\n    ~ nav_item = 1'], [300, '{backpack_items ? Telescope:\n    ~ nav_item = 1'], [300, '{nav_item:\n    -> sect251'], [300, '- else:\n    -> sect338'], [207, '{missile_weapons ? Rifle:\n    -> sect36'], [207, '- else:\n    -> sect154'], [218, '- else:\n    -> sect119'], [318, '{backpack_items ? CBRadio:\n    -> sect43'], [318, '- else:\n    -> sect221'], [213, '{backpack_items ? FireExtinguisher:\n    -> sect118'], [213, '- else:\n    -> sect244'], [213, 'backpack_items ? FireExtinguisher'], [275, 'combat_result == "win"'], [275, 'combat_win_at_limit = 0'], [275, '- else:\n    -> sect128'], [196, '+ [Use it (2).]']]
QA['knot_asserts_ordered'] += [[31, 'fw_skill_test_total <= 12', '-> sect346'], [169, 'fw_skill_test_total <= 14', '-> sect297'], [177, 'fw_skill_test_total <= 8', '-> sect222'], [343, 'fw_skill_test_total <= 8', '-> sect185'], [62, 'roll <= 2', '-> sect55'], [88, 'roll <= 3', '-> sect117'], [90, 'roll <= 6', '-> sect178'], [109, 'roll <= 4', '-> sect252'], [124, 'roll <= 4', '-> sect317'], [135, 'roll <= 3', '-> sect93'], [111, '~ fw_end = fw_end - 2', 'fw_skill_test(roll, 3)'], [170, '~ fw_end = fw_end - 2', 'fw_skill_test(roll, 22)'], [330, '~ fw_end = fw_end - 3', 'fw_skill_test(roll, 4)'], [330, 'fw_take_pack(2)', '~ temp roll = roll_rnt()'], [110, 'fw_spend_medikit', '~ fw_end = fw_end - 2'], [105, 'fw_give_close(1)', '-> combat('], [85, 'fw_offer_drink', 'fw_offer_drink', 1], [110, 'fw_offer_drink', 'fw_offer_drink', 1], [265, 'fw_spend_medikit', 'fw_spend_medikit', 2], [211, 'fw_restore_end(3)', 'fw_restore_end(3)', 1]]
QA['knot_asserts_absent'] += [[31, '**You pick'], [31, '**If'], [169, '**You pick'], [169, '**If'], [177, '**You pick'], [177, '**If'], [343, '**You pick'], [343, '**If'], [62, '**You pick'], [62, '**If'], [88, '**You pick'], [88, '**If'], [90, '**You pick'], [90, '**If'], [109, '**You pick'], [109, '**If'], [124, '**You pick'], [124, '**If'], [135, '**You pick'], [135, '**If'], [275, 'combat_rounds'], [4, 'fw_shoot('], [182, 'fw_shoot('], [199, 'fw_shoot('], [271, 'fw_shoot(']]
QA['choice_asserts'] += [[8, 105, 'close_weapon_count() == 0'], [41, 107, 'backpack_items ? HEGrenade'], [59, 14, 'missile_weapon_count() > 0'], [130, 107, 'backpack_items ? HEGrenade'], [196, 239, 'backpack_items ? HEGrenade'], [196, 126, 'missile_weapon_count() > 0'], [198, 107, 'backpack_items ? HEGrenade'], [259, 177, 'missile_weapon_count() > 0'], [282, 14, 'missile_weapon_count() > 0'], [304, 256, 'backpack_items ? HEGrenade'], [314, 103, 'missile_weapon_count() > 0'], [270, 133, 'fw_shoot(1)'], [270, 230, 'fw_shoot(2)'], [270, 336, 'fw_shoot(4)'], [270, 68, 'fw_shoot(3)']]
QA['rules_asserts'] += ['=== fw_spend_medikit ===', '=== fw_give_close(code) ===', '=== fw_give_missile(kind) ===', '=== fw_take_pack(code) ===', '=== fw_take_close(code) ===', '=== fw_give_meals(n) ===', '=== fw_give_medikit(n) ===', '=== fw_give_drinks(n) ===', '=== fw_restore_end(n) ===', '=== fw_refill_water ===', '=== fw_offer_meal ===', '=== fw_shoot(kind) ===', 'VAR fw_p2_rounds = 0', 'medikit_units + n <= 12', '{ kind == 23:\n    ~ p2_add = fw_fieldcraft\n    { backpack_items ? FlexibleSaw or backpack_items ? BoltCutters:']
QA['rules_asserts_counts'].update({'~ clear_combat_flags()': 2, 'fw_stealth_extra_penalty = 0': 3})
