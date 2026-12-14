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

LIST BackpackItems = SolarTorch, HEGrenade, Binoculars, Compass, CBRadio, SignalFlare, FlexibleSaw, GeigerCounter
VAR backpack_items = ()

LIST CloseWeapons = HuntingKnife, Machete
VAR close_weapons = ()

LIST MissileWeapons = Pistol, MachinePistol, Shotgun, Rifle
VAR missile_weapons = ()

// Standard equipment that takes no Backpack space.
LIST StandardKit = Map
VAR standard_kit = ()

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
~ fw_weapon_bonus = 0
~ backpack_items = ()
~ close_weapons = ()
~ missile_weapons = ()
~ standard_kit = ()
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
~ fw_skill_points_left = 4
- (skill_loop)
{ fw_skill_points_left > 0:
    {" "}**Skill points to allocate: {fw_skill_points_left}.** Driving {fw_driving}, Shooting {fw_shooting}, Field Craft {fw_fieldcraft}, Stealth {fw_stealth}, Perception {fw_perception}.
    + [Driving +1.] **Driving +1.**
        ~ fw_driving = fw_driving + 1
        ~ fw_skill_points_left = fw_skill_points_left - 1
        {" "}**Driving: {fw_driving}. Points to allocate: {fw_skill_points_left}.**
        -> skill_loop
    + [Shooting +1.] **Shooting +1.**
        ~ fw_shooting = fw_shooting + 1
        ~ fw_skill_points_left = fw_skill_points_left - 1
        {" "}**Shooting: {fw_shooting}. Points to allocate: {fw_skill_points_left}.**
        -> skill_loop
    + [Field Craft +1.] **Field Craft +1.**
        ~ fw_fieldcraft = fw_fieldcraft + 1
        ~ fw_skill_points_left = fw_skill_points_left - 1
        {" "}**Field Craft: {fw_fieldcraft}. Points to allocate: {fw_skill_points_left}.**
        -> skill_loop
    + [Stealth +1.] **Stealth +1.**
        ~ fw_stealth = fw_stealth + 1
        ~ fw_skill_points_left = fw_skill_points_left - 1
        {" "}**Stealth: {fw_stealth}. Points to allocate: {fw_skill_points_left}.**
        -> skill_loop
    + [Perception +1.] **Perception +1.**
        ~ fw_perception = fw_perception + 1
        ~ fw_skill_points_left = fw_skill_points_left - 1
        {" "}**Perception: {fw_perception}. Points to allocate: {fw_skill_points_left}.**
        -> skill_loop
- else:
    -> skill_done
}
- (skill_done)
{" "}**Survival Skills: Driving {fw_driving}, Shooting {fw_shooting}, Field Craft {fw_fieldcraft}, Stealth {fw_stealth}, Perception {fw_perception}. Total 19.**

Choose one starting missile weapon.
+ [Pistol.] **Pistol.**
    ~ missile_weapons += Pistol
    ~ ammo_9mm = 8
    {" "}**Pistol taken with 8 rounds of 9mm ammunition. 9mm ammunition: {ammo_9mm}.**
+ [Machine Pistol.] **Machine Pistol.**
    ~ missile_weapons += MachinePistol
    ~ ammo_9mm = 30
    {" "}**Machine Pistol taken with 30 rounds of 9mm ammunition. 9mm ammunition: {ammo_9mm}. Each firing uses 6 rounds.**
+ [Shotgun.] **Shotgun.**
    ~ missile_weapons += Shotgun
    ~ ammo_12g = 4
    {" "}**Shotgun taken with 4 rounds of 12-gauge ammunition. 12-gauge ammunition: {ammo_12g}.**
+ [Rifle.] **Rifle.**
    ~ missile_weapons += Rifle
    ~ ammo_762 = 4
    {" "}**Rifle taken with 4 rounds of 7.62mm ammunition. 7.62mm ammunition: {ammo_762}.**
-

Choose up to four Backpack items.
~ fw_start_picks = 0
- (pack_loop)
{" "}**Backpack items, page 1 of 2. Picks left: {4 - fw_start_picks}. Backpack: {backpack_count()} of 10.**
+ {fw_start_picks < 4 and not (backpack_items ? SolarTorch)} [Solar Torch.] **Solar Torch.**
    ~ backpack_items += SolarTorch
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Solar Torch taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? HEGrenade)} [HE Grenade.] **HE Grenade.**
    ~ backpack_items += HEGrenade
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**HE Grenade taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? Binoculars)} [Binoculars.] **Binoculars.**
    ~ backpack_items += Binoculars
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Binoculars taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4 and not (backpack_items ? Compass)} [Compass.] **Compass.**
    ~ backpack_items += Compass
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Compass taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_loop
+ {fw_start_picks < 4} [Next page.] **Next page.**
    -> pack_page2
+ [Done.] **Done.**
    -> pack_done
- (pack_page2)
{" "}**Backpack items, page 2 of 2. Picks left: {4 - fw_start_picks}. Backpack: {backpack_count()} of 10.**
+ {fw_start_picks < 4 and not (backpack_items ? CBRadio)} [CB Radio.] **CB Radio.**
    ~ backpack_items += CBRadio
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**CB Radio taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? SignalFlare)} [Signal Flare.] **Signal Flare.**
    ~ backpack_items += SignalFlare
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Signal Flare taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? FlexibleSaw)} [Flexible Saw.] **Flexible Saw.**
    ~ backpack_items += FlexibleSaw
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Flexible Saw taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and not (backpack_items ? GeigerCounter)} [Geiger Counter.] **Geiger Counter.**
    ~ backpack_items += GeigerCounter
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Geiger Counter taken. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4 and meals == 0} [Three Meals.] **Three Meals.**
    ~ meals = 3
    ~ fw_start_picks = fw_start_picks + 1
    {" "}**Three Meals taken. Meals: {meals}. Backpack: {backpack_count()} of 10. Picks left: {4 - fw_start_picks}.**
    -> pack_page2
+ {fw_start_picks < 4} [Previous page.] **Previous page.**
    -> pack_loop
+ [Done.] **Done.**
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
{close_weapons ? HuntingKnife:
    ~ chart_any = 1
    {" "}**Close-combat weapon: Hunting Knife (+2).**
}
{close_weapons ? Machete:
    ~ chart_any = 1
    {" "}**Close-combat weapon: Machete.**
}
{standard_kit ? Map:
    ~ chart_any = 1
    {" "}**Map.**
}
{chart_any == 0:
    {" "}**No other equipment carried.**
}
->->
