// rules.ink - Freeway Warrior Book 1 (Highway Holocaust) per-book rules.
// Item LISTs, counted-item capacity helpers and the new-character
// tunnel for this book only. Shared state/mechanics live in
// engine/toolkit.ink; the combat table in engine/crt.ink.
//
// Book 1 census (Phase 1, see decisions.log): every item id lives in
// exactly one LIST below; stackables (Meals, Water drinks, Medi-kit
// units, ammunition per calibre) are separate counted VARs in
// toolkit.ink and are counted exactly once by backpack_count() /
// ammo_pouch_weighted(). The Backpack choice list and the maxima are
// this book's printed equipment rules: choose up to four starting
// entries, at most 10 Backpack spaces, at most 2 close-combat and 3
// missile weapons (maxima enforced at pickup by enrich code; the
// creation choices below cannot breach them: one missile weapon, the
// Hunting Knife, up to four entries including Three Meals as one
// entry taking three spaces - interim ruling (f) in decisions.log).

LIST BackpackItems = SolarTorch, HEGrenade, Binoculars, Compass, CBRadio, SignalFlare, FlexibleSaw, GeigerCounter, Rope, Telescope, Salt
VAR backpack_items = ()

LIST CloseWeapons = HuntingKnife, Machete
VAR close_weapons = ()

LIST MissileWeapons = Pistol, MachinePistol, Shotgun, Rifle
VAR missile_weapons = ()

// Rope and Telescope are found-in-play items: Phase 1 coded only
// their possession gates (nav-mech sects 94, 196, 347); pickups are
// Phase 2 mech-item work. Both count 1 Backpack space when held.
// Salt (code 11) is likewise found in play only (final review,
// decisions.log (ah)): one tub marked on the Action Chart at
// sect29 (reached from sects 4/201), 1 Backpack space when held.
// Standard equipment that takes no Backpack space.
LIST StandardKit = Map
VAR standard_kit = ()

// Last-combat END loss tracker (fw_ prefix: BFS untracked-stat
// class). enrich_p1 wraps every combat() call: it sets
// fw_combat_end_before before the call and fw_last_combat_loss
// (before minus after) right after return, for the sect113
// loss-amount gate (decisions.log (l) N3, (q)).
VAR fw_combat_end_before = 0
VAR fw_last_combat_loss = 0

// Creation-wizard scratch (fw_ prefix: BFS untracked-stat class).
VAR fw_skill_points_left = 0
VAR fw_start_picks = 0

=== function backpack_count() ===
// Distinct BackpackItems held (1 space each) plus counted Meals
// (1 space each). Water Canteen, Ammo Pouch, Medi-kit, the Map and
// weapons take no Backpack space. Every member is enumerated here
// exactly once - re-census this helper whenever a LIST member is
// added (the classic two-items-missing-from-the-counter bug).
~ temp bp_count = meals
{backpack_items ? SolarTorch:
    ~ bp_count = bp_count + 1
}
{backpack_items ? HEGrenade:
    ~ bp_count = bp_count + 1
}
{backpack_items ? Binoculars:
    ~ bp_count = bp_count + 1
}
{backpack_items ? Compass:
    ~ bp_count = bp_count + 1
}
{backpack_items ? CBRadio:
    ~ bp_count = bp_count + 1
}
{backpack_items ? SignalFlare:
    ~ bp_count = bp_count + 1
}
{backpack_items ? FlexibleSaw:
    ~ bp_count = bp_count + 1
}
{backpack_items ? GeigerCounter:
    ~ bp_count = bp_count + 1
}
{backpack_items ? Rope:
    ~ bp_count = bp_count + 1
}
{backpack_items ? Telescope:
    ~ bp_count = bp_count + 1
}
{backpack_items ? Salt:
    ~ bp_count = bp_count + 1
}
~ return bp_count

=== function close_weapon_count() ===
~ temp cw_count = 0
{close_weapons ? HuntingKnife:
    ~ cw_count = cw_count + 1
}
{close_weapons ? Machete:
    ~ cw_count = cw_count + 1
}
~ return cw_count

=== new_character ===
// Book 1 opens a first adventure ("New" only; veteran re-entry is a
// Books 2-4 wizard). Rolls are silent; only the resulting totals
// print. Every state change below prints a loud line immediately.
~ fw_cs = 0
~ fw_end = 0
~ fw_end_max = 0
~ fw_dead = 0
~ fw_driving = 3
~ fw_shooting = 3
~ fw_fieldcraft = 3
~ fw_stealth = 3
~ fw_perception = 3
~ meals = 0
~ water_drinks = 0
~ medikit_units = 0
~ ammo_9mm = 0
~ ammo_762 = 0
~ ammo_12g = 0
~ fw_has_knife = 0
~ fw_has_machete = 0
~ fw_weapon_bonus = 0
~ backpack_items = ()
~ close_weapons = ()
~ missile_weapons = ()
~ standard_kit = ()
~ fw_stealth_extra_penalty = 0
~ fw_p2_rounds = 0
~ fw_skill_test_pick = 0
~ fw_skill_test_total = 0
~ fw_rounds_total = 0
~ clear_combat_flags()
~ temp rnt_cs = roll_rnt()
~ fw_cs = rnt_cs + 10
{" "}**Close Combat Skill: {fw_cs}.**
~ temp rnt_end = roll_rnt()
~ fw_end = rnt_end + 20
~ fw_end_max = fw_end
{" "}**ENDURANCE: {fw_end}.**
~ temp rnt_med = roll_rnt()
{ rnt_med == 0:
    ~ rnt_med = 10
}
~ medikit_units = rnt_med + 2
{" "}**Medi-kit units: {medikit_units}.**
~ water_drinks = 4
{" "}**Water Canteen: 4 drinks (2 pints).**
~ close_weapons += HuntingKnife
~ fw_has_knife = 1
{" "}**Hunting Knife taken: Close Combat Skill +2 in close combat.**
~ standard_kit += Map
{" "}**Map taken.**

Allocate 4 additional Survival Skill points (3 points in each skill to start).
-> fw_allocate_skills ->
{" "}**Survival Skills: Driving {fw_driving}, Shooting {fw_shooting}, Field Craft {fw_fieldcraft}, Stealth {fw_stealth}, Perception {fw_perception}. Total 19.**

Choose one starting missile weapon.
+ [Pistol.] **Pistol.**<br>
    ~ missile_weapons += Pistol
    ~ ammo_9mm = 8
    {" "}**Pistol taken with 8 rounds of 9mm ammunition. 9mm ammunition: {ammo_9mm}.**
+ [Machine Pistol.] **Machine Pistol.**<br>
    ~ missile_weapons += MachinePistol
    ~ ammo_9mm = 30
    {" "}**Machine Pistol taken with 30 rounds of 9mm ammunition. 9mm ammunition: {ammo_9mm}. Each firing uses 6 rounds.**
+ [Shotgun.] **Shotgun.**<br>
    ~ missile_weapons += Shotgun
    ~ ammo_12g = 4
    {" "}**Shotgun taken with 4 rounds of 12-gauge ammunition. 12-gauge ammunition: {ammo_12g}.**
+ [Rifle.] **Rifle.**<br>
    ~ missile_weapons += Rifle
    ~ ammo_762 = 4
    {" "}**Rifle taken with 4 rounds of 7.62mm ammunition. 7.62mm ammunition: {ammo_762}.**
-

Choose up to four Backpack items.
~ fw_start_picks = 0
- (pack_loop)
{" "}**Backpack items, page 1 of 2. Picks left: {4 - fw_start_picks}. Backpack: {backpack_count()} of 10.**
+ {fw_start_picks < 4 and not (backpack_items ? SolarTorch)} [Solar Torch.] **Solar Torch.**<br>
    ~ backpack_items += SolarTorch
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Solar Torch taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? HEGrenade)} [HE Grenade.] **HE Grenade.**<br>
    ~ backpack_items += HEGrenade
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**HE Grenade taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? Binoculars)} [Binoculars.] **Binoculars.**<br>
    ~ backpack_items += Binoculars
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Binoculars taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? Compass)} [Compass.] **Compass.**<br>
    ~ backpack_items += Compass
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Compass taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4} [Next page.] **Next page.**<br>
    -> pack_page2
+ [Done.] **Done.**<br>
    -> pack_done
- (pack_page2)
{" "}**Backpack items, page 2 of 2. Picks left: {4 - fw_start_picks}. Backpack: {backpack_count()} of 10.**
+ {fw_start_picks < 4 and not (backpack_items ? CBRadio)} [CB Radio.] **CB Radio.**<br>
    ~ backpack_items += CBRadio
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**CB Radio taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? SignalFlare)} [Signal Flare.] **Signal Flare.**<br>
    ~ backpack_items += SignalFlare
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Signal Flare taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? FlexibleSaw)} [Flexible Saw.] **Flexible Saw.**<br>
    ~ backpack_items += FlexibleSaw
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Flexible Saw taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? GeigerCounter)} [Geiger Counter.] **Geiger Counter.**<br>
    ~ backpack_items += GeigerCounter
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Geiger Counter taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and meals == 0} [Three Meals.] **Three Meals.**<br>
    ~ meals = 3
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Three Meals taken. Meals: {meals}. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4} [Previous page.] **Previous page.**<br>
    -> pack_loop
+ [Done.] **Done.**<br>
    -> pack_done
- (pack_done)
{" "}**Close Combat Skill: {fw_cs}. ENDURANCE: {fw_end} of {fw_end_max}.**
{" "}**Survival Skills: Driving {fw_driving}, Shooting {fw_shooting}, Field Craft {fw_fieldcraft}, Stealth {fw_stealth}, Perception {fw_perception}.**
{" "}**Effective Stealth: {fw_stealth_eff()} (base {fw_stealth}). Backpack: {backpack_count()} of 10. Meals: {meals}. Water: {water_drinks} drinks. Medi-kit units: {medikit_units}.**
{fw_has_knife != 0:
    {" "}**Close-combat weapon: Hunting Knife (+2).**
}
{missile_weapons ? Pistol:
    {" "}**Missile weapon: Pistol. 9mm ammunition: {ammo_9mm}.**
}
{missile_weapons ? MachinePistol:
    {" "}**Missile weapon: Machine Pistol. 9mm ammunition: {ammo_9mm}. Each firing uses 6 rounds.**
}
{missile_weapons ? Shotgun:
    {" "}**Missile weapon: Shotgun. 12-gauge ammunition: {ammo_12g}.**
}
{missile_weapons ? Rifle:
    {" "}**Missile weapon: Rifle. 7.62mm ammunition: {ammo_762}.**
}

->->

=== fw_allocate_skills ===
// Skill-allocation tunnel (extracted from new_character so the
// following missile choices in that knot cannot accumulate with the
// allocation choices). Direct gather under the loop stitch with an
// early-return guard: choices wrapped in a conditional block do not
// pause the weave, so execution fell through to the missile choices
// and accumulated 9 visible choices. Canonical: 3 each + 4 points.
~ fw_skill_points_left = 4
- (skill_loop)
{fw_skill_points_left <= 0:
    ->->
}
{" "}**Skill points to allocate: {fw_skill_points_left}. Driving {fw_driving}, Shooting {fw_shooting}, Field Craft {fw_fieldcraft}, Stealth {fw_stealth}, Perception {fw_perception}.**
+ [Driving +1.] **Driving +1.**<br>
    ~ fw_driving = fw_driving + 1
    ~ fw_skill_points_left = fw_skill_points_left - 1
    {" "}**Driving: {fw_driving}. Points to allocate: {fw_skill_points_left}.**
    -> skill_loop
+ [Shooting +1.] **Shooting +1.**<br>
    ~ fw_shooting = fw_shooting + 1
    ~ fw_skill_points_left = fw_skill_points_left - 1
    {" "}**Shooting: {fw_shooting}. Points to allocate: {fw_skill_points_left}.**
    -> skill_loop
+ [Field Craft +1.] **Field Craft +1.**<br>
    ~ fw_fieldcraft = fw_fieldcraft + 1
    ~ fw_skill_points_left = fw_skill_points_left - 1
    {" "}**Field Craft: {fw_fieldcraft}. Points to allocate: {fw_skill_points_left}.**
    -> skill_loop
+ [Stealth +1.] **Stealth +1.**<br>
    ~ fw_stealth = fw_stealth + 1
    ~ fw_skill_points_left = fw_skill_points_left - 1
    {" "}**Stealth: {fw_stealth}. Points to allocate: {fw_skill_points_left}.**
    -> skill_loop
+ [Perception +1.] **Perception +1.**<br>
    ~ fw_perception = fw_perception + 1
    ~ fw_skill_points_left = fw_skill_points_left - 1
    {" "}**Perception: {fw_perception}. Points to allocate: {fw_skill_points_left}.**
    -> skill_loop

=== fw_chart_items ===
// Per-book victory-chart lines, called by the engine
// fw_victory_chart tunnel (manual veteran re-entry: every held
// named item prints loud so it can be re-entered in the next book).
~ temp chart_any = 0
{backpack_items ? SolarTorch:
    ~ chart_any = 1
    {" "}**Backpack item: Solar Torch.**
}
{backpack_items ? HEGrenade:
    ~ chart_any = 1
    {" "}**Backpack item: HE Grenade.**
}
{backpack_items ? Binoculars:
    ~ chart_any = 1
    {" "}**Backpack item: Binoculars.**
}
{backpack_items ? Compass:
    ~ chart_any = 1
    {" "}**Backpack item: Compass.**
}
{backpack_items ? CBRadio:
    ~ chart_any = 1
    {" "}**Backpack item: CB Radio.**
}
{backpack_items ? SignalFlare:
    ~ chart_any = 1
    {" "}**Backpack item: Signal Flare.**
}
{backpack_items ? FlexibleSaw:
    ~ chart_any = 1
    {" "}**Backpack item: Flexible Saw.**
}
{backpack_items ? GeigerCounter:
    ~ chart_any = 1
    {" "}**Backpack item: Geiger Counter.**
}
{backpack_items ? Rope:
    ~ chart_any = 1
    {" "}**Backpack item: Rope.**
}
{backpack_items ? Telescope:
    ~ chart_any = 1
    {" "}**Backpack item: Telescope.**
}
{backpack_items ? Salt:
    ~ chart_any = 1
    {" "}**Backpack item: Salt.**
}
{close_weapons ? HuntingKnife:
    ~ chart_any = 1
    {" "}**Close-combat weapon: Hunting Knife (+2).**
}
{close_weapons ? Machete:
    ~ chart_any = 1
    {" "}**Close-combat weapon: Machete (+3).**
}
{standard_kit ? Map:
    ~ chart_any = 1
    {" "}**Map.**
}
{chart_any == 0:
    {" "}**No other equipment carried.**
}
->->


// ---------- Phase 2 tunnels (decisions.log (r)) ----------
// One tunnel per repeated multi-line pattern (ruling (j)); enrich_p2
// calls these per section and never inline-duplicates the logic.
// Item codes: Backpack 1 SolarTorch, 2 HEGrenade, 3 Binoculars,
// 4 Compass, 5 CBRadio, 6 SignalFlare, 7 FlexibleSaw, 8 GeigerCounter,
// 9 Rope, 10 Telescope, 11 Salt. Close 1 HuntingKnife, 2 Machete. Missile and
// weapon kinds 1 Pistol, 2 MachinePistol, 3 Shotgun, 4 Rifle.
// Ammo calibre codes 1 = 9mm, 2 = 7.62mm, 3 = 12-gauge.
// Backpack maximum 10 spaces and weapon maxima (2 close, 3 missile)
// refuse LOUD with nothing charged, per rulings (e)/(f)(ii).

VAR fw_skill_test_pick = 0
VAR fw_skill_test_total = 0
VAR fw_p2_rounds = 0
// Summed combat rounds (fw_ prefix: BFS untracked class) for the
// sect286 two-combat gate.
VAR fw_rounds_total = 0

=== fw_give_pack(code) ===
{ code == 1:
    {
    - backpack_items ? SolarTorch:
        {" "}**Solar Torch already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Solar Torch not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += SolarTorch
        {" "}**Solar Torch taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 2:
    {
    - backpack_items ? HEGrenade:
        {" "}**HE Grenade already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: HE Grenade not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += HEGrenade
        {" "}**HE Grenade taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 3:
    {
    - backpack_items ? Binoculars:
        {" "}**Binoculars already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Binoculars not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += Binoculars
        {" "}**Binoculars taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 4:
    {
    - backpack_items ? Compass:
        {" "}**Compass already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Compass not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += Compass
        {" "}**Compass taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 5:
    {
    - backpack_items ? CBRadio:
        {" "}**CB Radio already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: CB Radio not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += CBRadio
        {" "}**CB Radio taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 6:
    {
    - backpack_items ? SignalFlare:
        {" "}**Signal Flare already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Signal Flare not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += SignalFlare
        {" "}**Signal Flare taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 7:
    {
    - backpack_items ? FlexibleSaw:
        {" "}**Flexible Saw already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Flexible Saw not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += FlexibleSaw
        {" "}**Flexible Saw taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 8:
    {
    - backpack_items ? GeigerCounter:
        {" "}**Geiger Counter already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Geiger Counter not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += GeigerCounter
        {" "}**Geiger Counter taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 9:
    {
    - backpack_items ? Rope:
        {" "}**Rope already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Rope not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += Rope
        {" "}**Rope taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 10:
    {
    - backpack_items ? Telescope:
        {" "}**Telescope already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Telescope not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += Telescope
        {" "}**Telescope taken. Backpack: {backpack_count()} of 10.**
    }
}
{ code == 11:
    {
    - backpack_items ? Salt:
        {" "}**Salt already carried. Backpack: {backpack_count()} of 10.**
    - backpack_count() >= 10:
        {" "}**Backpack is full: Salt not taken. Backpack: {backpack_count()} of 10.**
    - else:
        ~ backpack_items += Salt
        {" "}**Salt taken. Backpack: {backpack_count()} of 10.**
    }
}
->->

=== fw_take_pack(code) ===
{ code == 1 and (backpack_items ? SolarTorch):
    ~ backpack_items -= SolarTorch
    {" "}**Solar Torch removed. Backpack: {backpack_count()} of 10.**
}
{ code == 2 and (backpack_items ? HEGrenade):
    ~ backpack_items -= HEGrenade
    {" "}**HE Grenade removed. Backpack: {backpack_count()} of 10.**
}
{ code == 3 and (backpack_items ? Binoculars):
    ~ backpack_items -= Binoculars
    {" "}**Binoculars removed. Backpack: {backpack_count()} of 10.**
}
{ code == 4 and (backpack_items ? Compass):
    ~ backpack_items -= Compass
    {" "}**Compass removed. Backpack: {backpack_count()} of 10.**
}
{ code == 5 and (backpack_items ? CBRadio):
    ~ backpack_items -= CBRadio
    {" "}**CB Radio removed. Backpack: {backpack_count()} of 10.**
}
{ code == 6 and (backpack_items ? SignalFlare):
    ~ backpack_items -= SignalFlare
    {" "}**Signal Flare removed. Backpack: {backpack_count()} of 10.**
}
{ code == 7 and (backpack_items ? FlexibleSaw):
    ~ backpack_items -= FlexibleSaw
    {" "}**Flexible Saw removed. Backpack: {backpack_count()} of 10.**
}
{ code == 8 and (backpack_items ? GeigerCounter):
    ~ backpack_items -= GeigerCounter
    {" "}**Geiger Counter removed. Backpack: {backpack_count()} of 10.**
}
{ code == 9 and (backpack_items ? Rope):
    ~ backpack_items -= Rope
    {" "}**Rope removed. Backpack: {backpack_count()} of 10.**
}
{ code == 10 and (backpack_items ? Telescope):
    ~ backpack_items -= Telescope
    {" "}**Telescope removed. Backpack: {backpack_count()} of 10.**
}
{ code == 11 and (backpack_items ? Salt):
    ~ backpack_items -= Salt
    {" "}**Salt removed. Backpack: {backpack_count()} of 10.**
}
{ code == 1 and not (backpack_items ? SolarTorch):
    {" "}**Solar Torch not carried: nothing removed.**
}
{ code == 2 and not (backpack_items ? HEGrenade):
    {" "}**HE Grenade not carried: nothing removed.**
}
{ code == 3 and not (backpack_items ? Binoculars):
    {" "}**Binoculars not carried: nothing removed.**
}
{ code == 4 and not (backpack_items ? Compass):
    {" "}**Compass not carried: nothing removed.**
}
{ code == 5 and not (backpack_items ? CBRadio):
    {" "}**CB Radio not carried: nothing removed.**
}
{ code == 6 and not (backpack_items ? SignalFlare):
    {" "}**Signal Flare not carried: nothing removed.**
}
{ code == 7 and not (backpack_items ? FlexibleSaw):
    {" "}**Flexible Saw not carried: nothing removed.**
}
{ code == 8 and not (backpack_items ? GeigerCounter):
    {" "}**Geiger Counter not carried: nothing removed.**
}
{ code == 9 and not (backpack_items ? Rope):
    {" "}**Rope not carried: nothing removed.**
}
{ code == 10 and not (backpack_items ? Telescope):
    {" "}**Telescope not carried: nothing removed.**
}
{ code == 11 and not (backpack_items ? Salt):
    {" "}**Salt not carried: nothing removed.**
}
->->

=== fw_give_close(code) ===
{ code == 1:
    {
    - close_weapons ? HuntingKnife:
        {" "}**Hunting Knife already carried.**
    - close_weapon_count() >= 2:
        {" "}**Close-combat weapon maximum reached: Hunting Knife not taken.**
    - else:
        ~ close_weapons += HuntingKnife
        ~ fw_has_knife = 1
        {" "}**Hunting Knife taken. Close Combat Skill +2 in close combat.**
    }
}
{ code == 2:
    {
    - close_weapons ? Machete:
        {" "}**Machete already carried.**
    - close_weapon_count() >= 2:
        {" "}**Close-combat weapon maximum reached: Machete not taken.**
    - else:
        ~ close_weapons += Machete
        ~ fw_has_machete = 1
        {" "}**Machete taken.**
    }
}
->->

=== fw_take_close(code) ===
{ code == 1 and (close_weapons ? HuntingKnife):
    ~ close_weapons -= HuntingKnife
    ~ fw_has_knife = 0
    {" "}**Hunting Knife removed.**
}
{ code == 2 and (close_weapons ? Machete):
    ~ close_weapons -= Machete
    ~ fw_has_machete = 0
    {" "}**Machete removed.**
}
{ code == 1 and not (close_weapons ? HuntingKnife):
    {" "}**Hunting Knife not carried: nothing removed.**
}
{ code == 2 and not (close_weapons ? Machete):
    {" "}**Machete not carried: nothing removed.**
}
->->

=== fw_give_missile(kind) ===
{ kind == 1:
    {
    - missile_weapons ? Pistol:
        {" "}**Pistol already carried.**
    - missile_weapon_count() >= 3:
        {" "}**Missile weapon maximum reached: Pistol not taken.**
    - else:
        ~ missile_weapons += Pistol
        {" "}**Pistol taken.**
    }
}
{ kind == 2:
    {
    - missile_weapons ? MachinePistol:
        {" "}**Machine Pistol already carried.**
    - missile_weapon_count() >= 3:
        {" "}**Missile weapon maximum reached: Machine Pistol not taken.**
    - else:
        ~ missile_weapons += MachinePistol
        {" "}**Machine Pistol taken. Each firing uses 6 rounds of 9mm ammunition.**
    }
}
{ kind == 3:
    {
    - missile_weapons ? Shotgun:
        {" "}**Shotgun already carried.**
    - missile_weapon_count() >= 3:
        {" "}**Missile weapon maximum reached: Shotgun not taken.**
    - else:
        ~ missile_weapons += Shotgun
        {" "}**Shotgun taken.**
    }
}
{ kind == 4:
    {
    - missile_weapons ? Rifle:
        {" "}**Rifle already carried.**
    - missile_weapon_count() >= 3:
        {" "}**Missile weapon maximum reached: Rifle not taken.**
    - else:
        ~ missile_weapons += Rifle
        {" "}**Rifle taken.**
    }
}
->->

=== fw_take_missile(kind) ===
{ kind == 1 and (missile_weapons ? Pistol):
    ~ missile_weapons -= Pistol
    {" "}**Pistol removed.**
}
{ kind == 2 and (missile_weapons ? MachinePistol):
    ~ missile_weapons -= MachinePistol
    {" "}**Machine Pistol removed.**
}
{ kind == 3 and (missile_weapons ? Shotgun):
    ~ missile_weapons -= Shotgun
    {" "}**Shotgun removed.**
}
{ kind == 4 and (missile_weapons ? Rifle):
    ~ missile_weapons -= Rifle
    {" "}**Rifle removed.**
}
{ kind == 1 and not (missile_weapons ? Pistol):
    {" "}**Pistol not carried: nothing removed.**
}
{ kind == 2 and not (missile_weapons ? MachinePistol):
    {" "}**Machine Pistol not carried: nothing removed.**
}
{ kind == 3 and not (missile_weapons ? Shotgun):
    {" "}**Shotgun not carried: nothing removed.**
}
{ kind == 4 and not (missile_weapons ? Rifle):
    {" "}**Rifle not carried: nothing removed.**
}
->->

=== fw_take_all_weapons ===
~ temp p2_weapons_removed = close_weapon_count() + missile_weapon_count()
~ close_weapons -= HuntingKnife
~ close_weapons -= Machete
~ fw_has_knife = 0
~ fw_has_machete = 0
~ missile_weapons -= Pistol
~ missile_weapons -= MachinePistol
~ missile_weapons -= Shotgun
~ missile_weapons -= Rifle
{" "}**All weapons removed: {p2_weapons_removed} removed.**
->->

=== fw_take_all_pack ===
~ temp p2_pack_removed = backpack_count() - meals
~ backpack_items -= SolarTorch
~ backpack_items -= HEGrenade
~ backpack_items -= Binoculars
~ backpack_items -= Compass
~ backpack_items -= CBRadio
~ backpack_items -= SignalFlare
~ backpack_items -= FlexibleSaw
~ backpack_items -= GeigerCounter
~ backpack_items -= Rope
~ backpack_items -= Telescope
{" "}**All Backpack items removed: {p2_pack_removed} removed. Backpack: {backpack_count()} of 10.**
->->

=== fw_give_meals(n) ===
// All-or-nothing against the 10-space Backpack maximum (loud refusal).
{ backpack_count() + n <= 10:
    ~ meals = meals + n
    {" "}**Meals taken: {n}. Meals: {meals}. Backpack: {backpack_count()} of 10.**
- else:
    {" "}**Backpack cannot hold {n} Meals: none taken. Backpack: {backpack_count()} of 10.**
}
->->

=== fw_take_all_meals ===
~ temp taken_meals = meals
~ meals = 0
{" "}**All Meals removed: {taken_meals} removed. Meals: {meals}.**
->->

=== fw_give_medikit(n) ===
// All-or-nothing against the Medi-kit maximum of 12: a refusal
// charges nothing and never silently truncates.
{ medikit_units + n <= 12:
    ~ medikit_units = medikit_units + n
    {" "}**Medi-kit units taken: {n}. Medi-kit units: {medikit_units}.**
- else:
    {" "}**Medi-kit units not taken: {n} requested, {medikit_units} held, maximum 12. Medi-kit units: {medikit_units}.**
}
->->

=== fw_spend_medikit ===
// Spend-only Medi-kit use: spend 1 unit with NO ENDURANCE change;
// loud refusal with nothing charged when no unit is held.
{ medikit_units > 0:
    ~ medikit_units = medikit_units - 1
    {" "}**Medi-kit unit spent. Medi-kit units: {medikit_units}.**
- else:
    {" "}**No Medi-kit unit held: nothing spent. Medi-kit units: {medikit_units}.**
}
->->

=== fw_give_drinks(n) ===
// Canteen capacity is exactly 4 drinks; the loud line reports
// the amount actually taken after the cap (never overstates n).
~ temp p2_drinks_added = n
{ water_drinks + p2_drinks_added > 4:
    ~ p2_drinks_added = 4 - water_drinks
}
{ p2_drinks_added < 0:
    ~ p2_drinks_added = 0
}
~ water_drinks = water_drinks + p2_drinks_added
{" "}**Water taken: {p2_drinks_added}. Water: {water_drinks} drinks.**
->->

=== fw_refill_water ===
~ water_drinks = 4
{" "}**Water Canteen refilled. Water: {water_drinks} drinks.**
->->

=== fw_refill_water_cost1 ===
// Refill charged at 1 Medi-kit unit (no ENDURANCE restore); loud
// refusal with nothing charged when the Canteen is already full
// (checked first) or when no unit is held.
{ water_drinks >= 4:
    {" "}**Water Canteen refill refused: already full. Water: {water_drinks} drinks.**
- else:
    { medikit_units > 0:
        ~ medikit_units = medikit_units - 1
        ~ water_drinks = 4
        {" "}**Water Canteen refilled for 1 Medi-kit unit. Medi-kit units: {medikit_units}. Water: {water_drinks} drinks.**
    - else:
        {" "}**Refill refused: no Medi-kit unit held. Water: {water_drinks} drinks.**
    }
}
->->

=== fw_give_ammo(cal, n) ===
// Ammo-overflow ruling (decisions.log (s)): all-or-nothing against
// the weighted pouch cap of 40 (toolkit can_add_* semantics); a
// refusal charges nothing and never silently truncates.
{ cal == 1:
    {can_add_9mm(n):
        ~ ammo_9mm = ammo_9mm + n
        {" "}**9mm ammunition taken: {n}. 9mm ammunition: {ammo_9mm}.**
    - else:
        {" "}**Ammo Pouch cannot hold {n} rounds of 9mm ammunition: none taken. 9mm ammunition: {ammo_9mm}.**
    }
}
{ cal == 2:
    {can_add_762(n):
        ~ ammo_762 = ammo_762 + n
        {" "}**7.62mm ammunition taken: {n}. 7.62mm ammunition: {ammo_762}.**
    - else:
        {" "}**Ammo Pouch cannot hold {n} rounds of 7.62mm ammunition: none taken. 7.62mm ammunition: {ammo_762}.**
    }
}
{ cal == 3:
    {can_add_12g(n):
        ~ ammo_12g = ammo_12g + n
        {" "}**12-gauge ammunition taken: {n}. 12-gauge ammunition: {ammo_12g}.**
    - else:
        {" "}**Ammo Pouch cannot hold {n} rounds of 12-gauge ammunition: none taken. 12-gauge ammunition: {ammo_12g}.**
    }
}
->->

=== fw_shoot(kind) ===
// One firing via toolkit can_fire/fire_weapon by weapon kind; loud
// refusal (nothing charged) when the weapon or a full firing's
// ammunition is not held.
{ can_fire(kind):
    ~ temp p2_charged = fire_weapon(kind)
    { kind == 1 or kind == 2:
        {" "}**Fired: {p2_charged} rounds of 9mm ammunition used. 9mm ammunition: {ammo_9mm}.**
    }
    { kind == 3:
        {" "}**Fired: {p2_charged} rounds of 12-gauge ammunition used. 12-gauge ammunition: {ammo_12g}.**
    }
    { kind == 4:
        {" "}**Fired: {p2_charged} rounds of 7.62mm ammunition used. 7.62mm ammunition: {ammo_762}.**
    }
- else:
    {" "}**Cannot fire: weapon or ammunition not held. Nothing used.**
}
->->

=== fw_shoot_n(kind, n) ===
// n firings (n <= 6 at every call site), all-or-nothing: refuses
// loud when the weapon is absent or the pouch lacks the full
// n-firing cost, charging nothing. Charged by up to six sequential
// fire_weapon() calls (no loop gather inside the conditional).
~ temp p2_left = n
~ temp p2_cost = ammo_cost_for(kind) * n
~ temp p2_have = 0
~ temp p2_one = 0
{ kind == 1 or kind == 2:
    ~ p2_have = ammo_9mm
}
{ kind == 3:
    ~ p2_have = ammo_12g
}
{ kind == 4:
    ~ p2_have = ammo_762
}
{ n <= 6 and can_fire(kind) and p2_have >= p2_cost:
    { p2_left >= 1:
        ~ p2_one = fire_weapon(kind)
    }
    { p2_left >= 2:
        ~ p2_one = fire_weapon(kind)
    }
    { p2_left >= 3:
        ~ p2_one = fire_weapon(kind)
    }
    { p2_left >= 4:
        ~ p2_one = fire_weapon(kind)
    }
    { p2_left >= 5:
        ~ p2_one = fire_weapon(kind)
    }
    { p2_left >= 6:
        ~ p2_one = fire_weapon(kind)
    }
    { kind == 1 or kind == 2:
        {" "}**Fired {n} times: {p2_cost} rounds of 9mm ammunition used. 9mm ammunition: {ammo_9mm}.**
    }
    { kind == 3:
        {" "}**Fired {n} times: {p2_cost} rounds of 12-gauge ammunition used. 12-gauge ammunition: {ammo_12g}.**
    }
    { kind == 4:
        {" "}**Fired {n} times: {p2_cost} rounds of 7.62mm ammunition used. 7.62mm ammunition: {ammo_762}.**
    }
- else:
    ~ fw_p2_rounds = 0
    {" "}**Cannot fire {n} times: weapon or ammunition not held. Nothing used; rounds credited: 0.**
}
->->

=== fw_offer_meal ===
// Instructed eat: wrap toolkit require_meal() exactly (consume 1
// Meal, else lose 3 ENDURANCE); loud line carries the consequence.
{ meals > 0:
    ~ require_meal()
    {" "}**Meal eaten. Meals: {meals}.**
- else:
    ~ require_meal()
    {" "}**No Meal held: ENDURANCE loss 3. ENDURANCE: {fw_end}.**
}
{ fw_dead:
    -> game_over
}
->->

=== fw_offer_drink ===
// Instructed drink: wrap toolkit require_drink() exactly (consume
// 1 half-pint, else lose 3 ENDURANCE).
{ water_drinks > 0:
    ~ require_drink()
    {" "}**Drink taken. Water: {water_drinks} drinks.**
- else:
    ~ require_drink()
    {" "}**No water remaining: ENDURANCE loss 3. ENDURANCE: {fw_end}.**
}
{ fw_dead:
    -> game_over
}
->->

=== fw_offer_medikit ===
// Instructed Medi-kit use: wrap toolkit use_medikit() exactly
// (spend 1 unit, restore 3 ENDURANCE capped at the initial score;
// nothing charged when no unit is held or ENDURANCE is full).
{ medikit_units > 0 and fw_dead == 0 and fw_end < fw_end_max:
    ~ temp p2_spent = use_medikit()
    { p2_spent == 1:
        {" "}**Medi-kit unit used. ENDURANCE: {fw_end}. Medi-kit units: {medikit_units}.**
    - else:
        {" "}**No Medi-kit unit used. ENDURANCE: {fw_end}. Medi-kit units: {medikit_units}.**
    }
- else:
    {" "}**No Medi-kit unit used. ENDURANCE: {fw_end}. Medi-kit units: {medikit_units}.**
}
->->

=== fw_skill_test(pick, kind) ===
// Printed RNT+skill totals/thresholds, coded once here. The caller
// rolls the pick (roll_rnt token stays at the call site, as in the
// Phase 1 forms) and branches on fw_skill_test_total afterwards.
// The pick and the total never print: every caller is silent-boring,
// so this tunnel reports nothing (decisions.log (aa)).
// Kinds: 1 Shooting, 2 Driving, 3 effective Stealth, 4 Perception,
// 5 Field Craft, 6 Shooting+effective Stealth, 7 Driving+effective
// Stealth, 8 Field Craft+Perception, 9 Driving+Perception,
// 10 effective Stealth+Perception, 11 Shooting+Perception,
// 12 Field Craft+effective Stealth, 13 ENDURANCE+effective Stealth,
// 14 pick+Medi-kit units held, 15 Shooting+fw_p2_rounds,
// 16 pick+1 when effective Stealth >= 4.
~ temp p2_add = 0
{ kind == 1:
    ~ p2_add = fw_shooting
}
{ kind == 2:
    ~ p2_add = fw_driving
}
{ kind == 3:
    ~ p2_add = fw_stealth_eff()
}
{ kind == 4:
    ~ p2_add = fw_perception
}
{ kind == 5:
    ~ p2_add = fw_fieldcraft
}
{ kind == 6:
    ~ p2_add = fw_shooting + fw_stealth_eff()
}
{ kind == 7:
    ~ p2_add = fw_driving + fw_stealth_eff()
}
{ kind == 8:
    ~ p2_add = fw_fieldcraft + fw_perception
}
{ kind == 9:
    ~ p2_add = fw_driving + fw_perception
}
{ kind == 10:
    ~ p2_add = fw_stealth_eff() + fw_perception
}
{ kind == 11:
    ~ p2_add = fw_shooting + fw_perception
}
{ kind == 12:
    ~ p2_add = fw_fieldcraft + fw_stealth_eff()
}
{ kind == 13:
    ~ p2_add = fw_end + fw_stealth_eff()
}
{ kind == 14:
    ~ p2_add = medikit_units
}
{ kind == 15:
    ~ p2_add = fw_shooting + fw_p2_rounds
}
{ kind == 16:
    { fw_stealth_eff() >= 4:
        ~ p2_add = 1
    }
}
~ fw_skill_test_pick = pick
~ fw_skill_test_total = pick + p2_add
->->
