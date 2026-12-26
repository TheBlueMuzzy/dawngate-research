"""
The fight engine: Basko clearing jungle camps, and Basko bursting a shaper.

It steps time forward in small slices (KNOBS["dt"], 0.05 s). Each slice:
  1. Basko casts an ability if one is worth casting, else swings if his
     attack is ready.
  2. Unbreakable (W) chains tick once per second.
  3. Damage over time (item burns, potions) ticks.
  4. Every creature that is due swings at Basko.
  5. Basko regenerates.

Which shaper: setup["shaper"] ("basko", the default, "petrus", "salous",
"freia", "desecrator" or "viridian"). make_engine() picks the engine class;
PetrusEngine, SalousEngine, FreiaEngine, DesecratorEngine and ViridianEngine
(bottom of the engine section) swap in that shaper's kit and keeps everything else (items, passive
stones, Hunter bonuses, Lifedrain, Warden...).

All random things use their average (crit, Hunter bonus vim, Consume),
so the same input always gives the same answer.

Ability use in the jungle (Basko pays only cooldowns, so: use everything):
  * W first - it chains the whole camp, damages them each second and
    shields him.
  * Q when it is empowered (another ability in the last 3 s).
  * E first cast, then E second cast just before Q comes back, so that
    Q is empowered again.
  * A plain Q only if no other ability is ready within 1 s.
  * Basic attacks in between. The target is the creature with the least
    Health, so small creatures die first and stop hitting.
"""
import copy
import math
import sys

import basko as bk
import gamedata
import petrus as pt
import salous as sl
import freia as fr
import desecrator as ds
import viridian as vr
import items as itm
from knobs import KNOBS, enemy_damage_split

HUNTER = gamedata.map_data()["roles"]["Hunter"]["numbers"]
HUNTER_DMG = 1 + HUNTER["damage_bonus_pct"] / 100.0
HUNTER_HEAL = HUNTER["heal_pct_creature_max_hp"] / 100.0
JUNGLE = gamedata.jungle()
BUFFS = JUNGLE["buffs"]
PASSIVES = gamedata.passive_stones()


def hunter_on(e):
    """Hunter's creature bonuses (+10% damage, kill heal, bonus vim) apply to
    this enemy: every non-shaper, unless it says otherwise (the Parasite:
    knob parasite_hunter, tools/parasite.py)."""
    return not e.is_shaper and getattr(e, "hunter_ok", True)


def scaled(lo, hi, level):
    """'5-14 (by level)' -> value at this level, straight line 1..max."""
    top = KNOBS["scaling_max_level"]
    f = min(1.0, max(0.0, (level - 1) / (top - 1)))
    return lo + (hi - lo) * f


def creature_level(game_time_s):
    """Level 1 until 6:00, level 2 at 6:00, +1 each minute after, max 30."""
    if game_time_s < 360:
        return 1
    return min(30, 2 + int((game_time_s - 360) // 60))


def passive_set(setup):
    """setup["passive"] may be None, one id, or a list/tuple of ids."""
    p = setup.get("passive")
    if not p:
        return frozenset()
    if isinstance(p, str):
        return frozenset([p])
    return frozenset(p)


# ------------------------------------------------------------------ units
class Enemy:
    def __init__(self, name, max_hp, armor, mr, attack, interval, is_shaper=False,
                 vim=0.0, xp=0.0, buff=None, power=0.0):
        self.name = name
        self.max_hp = self.hp = max_hp
        self.armor, self.mr = armor, mr
        self.attack, self.power = attack, power
        self.interval = interval
        self.is_shaper = is_shaper
        self.vim, self.xp, self.buff = vim, xp, buff
        self.alive = True
        self.aggro = False    # creatures only fight back once they are hit
        self.next_swing = 0.0
        self.debuff = {}      # name -> (stacks, expires)
        self.dots = []        # [damage per second, ends, kind]
        self.burn_until = -1  # Spirit Burn active until
        self.stunned_until = -1.0
        # a root (Salous E, Desecrator E): can't move or dash, still casts
        # and attacks. The old gank loops read it like a stun (stops the run).
        self.rooted_until = -1.0
        self.move = 0.0       # movement speed (gank target only)
        # a slow on its running (gank target only): share taken off, until
        self.slow_pct, self.slow_until = 0.0, -1.0

    def stacks(self, name, t):
        s = self.debuff.get(name)
        return s[0] if s and s[1] > t else 0

    def add_stack(self, name, t, dur, cap):
        n = min(cap, self.stacks(name, t) + 1)
        self.debuff[name] = (n, t + dur)


def make_creature(cid, game_time_s):
    c = JUNGLE["creatures"][cid]
    lvl = creature_level(game_time_s)
    g = lambda d: d["base"] + (d["per_level"] or 0) * (lvl - 1)
    return Enemy(
        name=c["name"], max_hp=g(c["health"]), armor=g(c["armor"]), mr=g(c["spell_armor"]),
        attack=c["attack_damage"], power=g(c["power"]), interval=c["attack_interval_s"],
        vim=g(c["vim"]), xp=g(c["experience"]), buff=c.get("buff"))


def make_target(level):
    """A typical enemy shaper: roster average base stats at that level."""
    avg, _ = gamedata.roster_average()
    hp = avg["hp"][0] + avg["hp"][1] * (level - 1) + KNOBS["target_item_health"]
    ar = avg["armor"][0] + avg["armor"][1] * (level - 1) + KNOBS["target_item_armor"]
    mr = avg["mr"][0] + avg["mr"][1] * (level - 1) + KNOBS["target_item_mr"]
    return Enemy("Average shaper", hp, ar, mr, attack=0, interval=1e9, is_shaper=True)


# ------------------------------------------------------------------ engine
class Engine:
    """Basko's state during fights. `setup` is a dict:
        page      - loadout totals (page_stats.page_totals)
        passive   - the page's passive stones: a list/tuple of ids, one id,
                    or None (a page may hold several, each at most once)
        items     - list of item names (not consumables)
        consumables - list of consumable names
        order     - ability order for levels 1-5, e.g. 'WQEWW'
        kills0    - creature kills before this sim (for kill-stacking items)
    """

    # Basko's passive Underdog (35% of one stat below 50% Health). Other
    # shapers' engines switch it off.
    HAS_UNDERDOG = True
    # The shaper's base stats (None = Basko's, also Petrus's and Salous's).
    # Desecrator and Viridian set their own (Freia overrides stats()).
    BASE_STATS = None

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        self.setup = setup
        self.page = setup["page"]
        self.passives = passive_set(setup)
        self.prof = itm.profile(setup.get("items", []), game_time_s=t, bought_at=setup.get("bought_at"))
        self.fx = self.prof["fx"]
        self.underdog_stat = itm.underdog_stat(setup.get("items", []), self.page)
        self.order = setup["order"]
        self.tactic = setup.get("tactic", "all_in")
        self.level = level
        self.xp = xp
        self.t = t
        self.kills = setup.get("kills0", 0)
        self.ranks = bk.ranks_at(self.order, level, setup.get("max_order"))
        # cooldowns (time when ready)
        self.ready = {"Q": 0.0, "W": 0.0, "E": 0.0, "R": 0.0}
        self.e2_from, self.e2_until = 1e9, -1.0
        self.last_other_ability = -99.0
        self.q_amp = False     # Basko: a W/E/R cast's amp buff is waiting for a Q (one Q uses it up)
        self.last_ability = -99.0
        self.cast_lock = 0.0
        self.attack_ready = 0.0
        self.w_until, self.w_next_tick, self.w_links = -1.0, 1e9, []
        self.shields = []               # [amount, expires, source]
        self.buffs = {}                 # name -> expires
        self.haste_burst_until = -1.0   # Haste Buff's +20 after an ability
        self.surge_until = self.po_until = -1.0
        self.surge_ready = self.po_ready = 0.0
        self.underdog_until, self.underdog_ready = -1.0, 0.0
        self.last_dealt, self.combat_since = -99.0, None
        self.last_taken = -99.0
        self.armor_dr_stacks, self.armor_dr_until = 0, -1.0
        self.rh_stacks, self.rh_until = 0, -1.0
        self.ex_procs = {}              # item proc name -> next ready time
        self.aftermath_ready = 0.0
        self.hellfire_count = 0
        self.leech_ready = 0.0
        self.vanq_ready = 0.0           # Vanquish spell cooldown
        self.vanq_dmg = 0.0
        self.potion_until, self.potions = -1.0, setup.get("consumables", []).count("Vitality Potion")
        self.moxie_until = self.prowess_until = -1.0
        self.flasks_pending = [c for c in setup.get("consumables", []) if c.startswith("Flask")]
        self.cornered_until = -1.0
        self.ashborn_ready, self.ashborn_until = 0.0, -1.0
        self.shieldwall_ready, self.shieldwall_until = 0.0, -1.0
        self.avatar_ready, self.avatar_until = 0.0, -1.0
        self.avatar_ext = 0               # Hope: +1 s per hit dealt, max 3
        self.wt_stacks, self.wt_until = 0, -1.0   # Will Thief stacks on us (+3 MR each)
        # Faith (Arcane Aegis), game files: charges all the time, so a fight
        # starts with the full 375 magic-only shield.
        self.aegis, self.aegis_t = 375.0, 0.0
        self.laststand_ready = 0.0
        self.warden_ready = True
        self.rogue_ready = True
        self.dmg_dealt = 0.0
        self.vim = 0.0
        self.in_combat = False
        self.out_of_combat_since = 0.0
        self.travel_bonus = 0.0
        # Gank-only state (None / 0 during the clear):
        self.gap = None              # distance to the target in units; None = in melee
        # an enemy kit's root on him (enemy_kits.Fight.root): no walking,
        # dashing or leaping until then (see can_move); -1 = never rooted
        self.rooted_until = -1.0
        self.enemy_shapers_near = 0  # Brawler counts these
        self.grass_share = KNOBS["grass_fraction_of_travel"]   # Adventurer
        self.last_hit_shaper = -99.0  # Berserker: last time he damaged a shaper
        self.reaper_until = -1.0
        self.shaper_kills = 0
        self.enemies = []
        # bookkeeping for the reports (no effect on the fight)
        self.ld_healed = 0.0          # Health gained from Lifedrain
        self.dmg_taken = 0.0          # damage taken after Armor/MR, before shields
        self.dealt_by = {}            # damage dealt by tag: basic / ability / item
        self.dealt_src = {}           # (tag, calling function) -> damage, if setup["trace_sources"]
        self.casts = {"Q": 0, "W": 0, "E": 0, "R": 0}
        self.q_emp = 0                # Basko: empowered Revolts (another ability in the last 3 s)
        st = self.stats()
        self.hp = st.max_hp
        self.enemies = []

    # ------------------------------------------------------------ stats
    def temp(self):
        t, fx = self.t, self.fx
        tmp = {}
        pf = pm = hf = 0.0
        pmult = hmult = mmult = 1.0
        # kill-stacking items
        # Stacks count kills since the item was bought (soul_kills0, set when it
        # is bought mid-game in second_loop.set_items; 0 = owned all along).
        # Buy-time model (tools/petrus_identity.py): setup["soul_kills0"] = kills when
        # Might was bought, setup["soul_master_kills0"] = kills when Strife was bought.
        kills = max(0, self.kills - getattr(self, "soul_kills0", self.setup.get("soul_kills0", 0)))
        if fx.get("soul_collector"):
            st = min(30, kills)
            tmp["hp_flat_perm"] = 4 * st
            tmp["power_perm"] = 0.5 * st
        sm0 = self.setup.get("soul_master_kills0")
        if fx.get("soul_master") and sm0 is not None and not fx.get("soul_collector"):
            # Might's stacks earned before it became Strife carry forward
            st = min(30, max(0, sm0 - self.setup.get("soul_kills0", 0)))
            tmp["hp_flat_perm"] = 4 * st
            tmp["power_perm"] = 0.5 * st
        if fx.get("soul_master"):
            extra = max(0, kills - (30 if fx.get("soul_collector") else 0))
            if sm0 is not None:
                extra = max(0, self.kills - sm0)
            # Game files (modifier_Item_Legendary_OnLastHit_PermanentPowerHealth):
            # stack i gives 3 x 0.995^i Health and 0.25 x 0.995^i Power, up to
            # 400 stacks -> 600 x (1 - 0.995^k) Health, 50 x (1 - 0.995^k) Power.
            k = min(extra, 400)
            share = 1 - 0.995 ** k
            tmp["hp_flat_perm"] = tmp.get("hp_flat_perm", 0) + 600 * share
            tmp["power_perm"] = tmp.get("power_perm", 0) + 50 * share
        if self.buffs.get("power_buff", -1) > t:
            pf += BUFFS["power_buff"]["numbers"]["flat_power"]
            pmult *= 1 + BUFFS["power_buff"]["numbers"]["total_power_pct"] / 100.0
        if self.buffs.get("haste_buff", -1) > t:
            hf += BUFFS["haste_buff"]["numbers"]["passive_haste"]
            if self.haste_burst_until > t:
                hf += BUFFS["haste_buff"]["numbers"]["on_ability_haste"]
        if self.buffs.get("armor_buff", -1) > t:
            tmp["armor_flat"] = tmp.get("armor_flat", 0) + BUFFS["armor_buff"]["numbers"]["armor"]
        if self.prowess_until > t:
            pf += 15
            hf += 25
        if self.moxie_until > t:
            tmp["hp_flat"] = 90 + 15 * self.level
        if self.surge_until > t:
            pmult *= 1 + fx["surge"]
        if self.po_until > t:
            pmult *= 1.10
            hmult *= 1.20
            mmult *= 1.20
            tmp["move_pct"] = tmp.get("move_pct", 0) + 10
        if fx.get("enlightenment"):
            pmult *= 1 + fx["enlightenment"]
        if fx.get("juggernaut"):
            tmp["power_per_hp"] = fx["juggernaut"]
        if "hoplite" in self.passives:
            tmp["power_per_armor"] = 0.10
        if "ravager" in self.passives and self.combat_since is not None and t - self.last_dealt <= 3.0:
            ramp = min(1.0, (t - self.combat_since) / 10.0)
            pf += scaled(7, 26, self.level) * ramp
        if fx.get("rising_hunger") and self.rh_until > t:
            pf += 7 * self.rh_stacks
            tmp["lifedrain_flat"] = tmp.get("lifedrain_flat", 0) + self.rh_stacks   # game files: 5 stacks = 5% (tooltip says 4)
        missing = 1 - self.hp_frac()
        if fx.get("last_stand"):
            pf += 40 * missing
        if fx.get("desperate_thirst"):
            hf += 30 * missing
            tmp["lifedrain_flat"] = tmp.get("lifedrain_flat", 0) + 10 * missing
        if self.shieldwall_until > t:
            tmp["armor_flat"] = tmp.get("armor_flat", 0) + 35
            tmp["mr_flat"] = tmp.get("mr_flat", 0) + 35
        if self.avatar_until > t:
            # Hope (Avatar), game files: +50% Armor AND +50% MR
            tmp["armor_flat"] = tmp.get("armor_flat", 0) + 0.5 * self._raw_armor()
            tmp["mr_flat"] = tmp.get("mr_flat", 0) + 0.5 * self._raw_mr()
        if fx.get("will_thief") and self.wt_until > t:
            # Will Thief, game files: +3 MR to us per stack
            tmp["mr_flat"] = tmp.get("mr_flat", 0) + 3 * self.wt_stacks
        if self.underdog_until > t:
            tmp["underdog"] = self.underdog_stat
        if fx.get("wellspring"):
            tmp["regen_flat"] = 0  # handled in regen()
        if not self.in_combat:
            if "outrider" in self.passives and t - self.out_of_combat_since >= KNOBS["outrider_refresh_s"]:
                tmp["move_pct"] = tmp.get("move_pct", 0) + 10
        if "adventurer" in self.passives:
            # +8% in tall grass, spread over the walk as the grass share.
            # In or out of combat ("You gain 8% bonus Movement Speed in tall
            # grass" - no combat rule); it used to be out of combat only,
            # which mattered once the gank escape ends in the brush.
            tmp["move_pct"] = tmp.get("move_pct", 0) + 8 * self.grass_share
        # Scavenger: +10% speed while a visible nearby enemy shaper is under 40%
        if "scavenger" in self.passives and any(
                e.is_shaper and e.hp / e.max_hp < 0.40 for e in self.alive_enemies()):
            tmp["move_pct"] = tmp.get("move_pct", 0) + 10
        # Brawler: 3-6 Armor and MR per nearby enemy shaper
        if "brawler" in self.passives and self.enemy_shapers_near:
            b = scaled(3, 6, self.level) * self.enemy_shapers_near
            tmp["armor_flat"] = tmp.get("armor_flat", 0) + b
            tmp["mr_flat"] = tmp.get("mr_flat", 0) + b
        # Reaper: +30 Power for 10 s after a kill or assist on a shaper
        if "reaper" in self.passives and self.reaper_until > t:
            pf += 30
        tmp["power_flat"] = pf
        tmp["haste_flat"] = hf
        tmp["power_mult"] = pmult
        tmp["haste_mult"] = hmult
        tmp["mastery_mult"] = mmult
        return tmp

    def _raw_armor(self):
        return (bk.base_line("armor", self.level, self.BASE_STATS) + bk.permanent_flat(self.page, self.prof, "Armor"))

    def _raw_mr(self):
        return (bk.base_line("magic_resistance", self.level, self.BASE_STATS)
                + bk.permanent_flat(self.page, self.prof, "MagicResist"))

    def stats(self):
        s = bk.compute_stats(self.level, self.page, self.prof, self.temp(), bs=self.BASE_STATS)
        # Defiance (Cornered Beast), game files: +50% cooldown reduction while
        # under 25% Health (on top of the loadout's, same 90% ceiling).
        if getattr(self, "cornered_active", False):
            if getattr(self, "hp", 0) >= 0.25 * s.max_hp:   # healed back up: off
                self.cornered_active = False
            else:
                s.cdr = min(0.9, s.cdr + 0.5)
        return s

    def hp_frac(self):
        if not hasattr(self, "hp"):
            return 1.0
        return self.hp / max(1.0, self._last_max_hp) if hasattr(self, "_last_max_hp") else 1.0

    # ------------------------------------------------------------ levelling
    def gain_xp(self, amount):
        self.xp += amount * (1 + bk.permanent_flat(self.page, self.prof, "Experience_pct") / 100.0)
        need = KNOBS["xp_to_next_level"]
        while self.level - 1 < len(need) and self.xp >= need[self.level - 1]:
            self.xp -= need[self.level - 1]
            old = self.stats().max_hp
            self.level += 1
            self.ranks = bk.ranks_at(self.order, self.level, self.setup.get("max_order"))
            self.hp += self.stats().max_hp - old

    # ------------------------------------------------------------ damage out
    def ability_mult(self, st):
        return 1 + bk.MASTERY_OVERLOAD * st.mastery + self.fx.get("prodigy", 0.0)

    def hit(self, tgt, raw, kind, tag, aoe=False, st=None, procs=True):
        """Deal `raw` damage of `kind` ('phys', 'magic', 'true') to `tgt`.
        tag: 'basic', 'ability' or 'item'. Returns damage done."""
        if not tgt.alive or raw <= 0:
            return 0.0
        st = st or self.stats()
        t = self.t
        if kind == "phys":
            d = tgt.armor * (1 - 0.05 * tgt.stacks("sunder_a", t))
        elif kind == "magic":
            d = tgt.mr * (1 - 0.05 * tgt.stacks("sunder_m", t))
            d -= 3 * tgt.stacks("will_thief", t)
            d -= self.fx.get("despair_aura", 0)
        else:
            d = 0.0
        # Rage, Furious Assault: basics + abilities pierce 50% of the target's
        # BONUS defences (item Armor/MR; only the duel enemy has any: bonus_armor/bonus_mr)
        if self.fx.get("furious_assault") and tag in ("basic", "ability") and kind != "true":
            if not tgt.is_shaper and KNOBS.get("rage_pierce_creatures"):
                d *= 0.5      # what-if: a creature's whole Armor/MR counts as bonus
            else:
                d -= 0.5 * getattr(tgt, "bonus_armor" if kind == "phys" else "bonus_mr", 0.0)
        eff = max(0.0, d * (1 - st.pen_pct) - st.pen_flat) if kind != "true" else 0.0
        dmg = raw * 100.0 / (100.0 + eff)
        if hunter_on(tgt):
            dmg *= HUNTER_DMG
        dmg *= 1 + 0.05 * tgt.stacks("exploit", t)
        if kind == "magic" and tgt.stacks("chaos", t):
            dmg *= 1.10
        tgt.hp -= dmg
        if not tgt.aggro:
            # "Jungle creatures attack whoever damages them" (patch 29)
            tgt.aggro = True
            tgt.next_swing = t + KNOBS["creature_first_swing_s"]
        self.dmg_dealt += dmg
        self.last_dealt = t
        if self.combat_since is None:
            self.combat_since = t
        # Lifedrain (33% for area and damage over time)
        ld = st.lifedrain + (self.fx.get("blood_fever", 0) / 100.0 if tag == "ability" else 0.0)
        if ld > 0:
            before = self.hp
            self.heal(dmg * ld * (0.33 if aoe else 1.0))
            self.ld_healed += self.hp - before       # Health actually gained
        self.dealt_by[tag] = self.dealt_by.get(tag, 0.0) + dmg
        if self.setup.get("trace_sources"):
            # Sim 2.0 (b) playstyle layer: the calling function = the source
            # (opt-in: detail runs only; a frame lookup per hit is slow)
            f, names = sys._getframe(1), []
            while f is not None and len(names) < 4:
                names.append(f.f_code.co_name)
                f = f.f_back
            src = ">".join(names)
            self.dealt_src[(tag, src)] = self.dealt_src.get((tag, src), 0.0) + dmg
        if procs and tag in ("basic", "ability"):
            self.on_damage(tgt, dmg, kind, tag, st)
            if tgt.is_shaper:
                self.last_hit_shaper = t       # Berserker (not from items)
        if tgt.hp <= 0 and tgt.alive and not getattr(tgt, "immortal", False):
            self.kill(tgt)
        elif tgt.hp <= 0 and tgt.is_shaper and not getattr(tgt, "credited", False):
            # The gank target is kept alive so damage keeps counting, but the
            # moment its Health would hit 0 counts as Basko's kill (Reaper).
            tgt.credited = True
            self.shaper_kills += 1
            self.reaper_until = t + 10
        return dmg

    def relentless(self, t):
        return 50.0 if getattr(self, "relentless_until", -1.0) > t else 0.0

    def on_damage(self, tgt, dmg, kind, tag, st):
        t, fx = self.t, self.fx
        if fx.get("relentless"):          # Pursuit: he runs 50 faster, the enemy 50 slower, for 2 s (gank chase and escape)
            self.relentless_until = t + 2.0
        # Hope (Avatar), game files: each non-item hit we deal adds 1 s, up to 3 times
        if self.avatar_until > t and self.avatar_ext < 3:
            self.avatar_until += 1.0
            self.avatar_ext += 1
        if self.buffs.get("armor_buff", -1) > t:
            self.armor_dr_stacks = min(10, (self.armor_dr_stacks if self.armor_dr_until > t else 0) + 1)
            self.armor_dr_until = t + 3
        if fx.get("life_leech") and t >= self.leech_ready:
            self.heal(fx["life_leech"] * (2 if tgt.is_shaper else 1))
            self.leech_ready = t + 0.5
        if fx.get("sundering"):
            tgt.add_stack("sunder_a" if kind == "phys" else "sunder_m", t, 4, 4)
        if fx.get("will_thief"):
            # game files: any non-item damage (physical too) steals 3 MR a stack
            tgt.add_stack("will_thief", t, 4, 5)
            self.wt_stacks = min(5, (self.wt_stacks if self.wt_until > t else 0) + 1)
            self.wt_until = t + 4
        if fx.get("subdue"):
            tgt.debuff["subdue"] = (1, t + 3)
        if fx.get("power_lock"):
            tgt.debuff["power_lock"] = (1, t + 3)
        if fx.get("target_power_down"):
            tgt.debuff["power_down"] = (1, t + 3)
        if fx.get("shock") and t >= self.ex_procs.get("shock", 0):
            self.ex_procs["shock"] = t + 10
            self.hit(tgt, 20 + 0.5 * st.power, "magic", "item", st=st)
        if fx.get("chain_lightning") and t >= self.ex_procs.get("chain", 0):
            self.ex_procs["chain"] = t + 6
            for e in self.alive_enemies()[:4]:
                e.debuff["chaos"] = (1, t + 3)
                self.hit(e, 75 + 0.10 * dmg, "magic", "item", aoe=True, st=st)

    def on_hit(self, tgt, st, from_q=False, basic_dmg=0.0, shard=False):
        """On-hit item effects: basic attacks and empowered Revolt."""
        t, fx = self.t, self.fx
        if fx.get("precision"):
            self.hit(tgt, fx["precision"], "phys", "item", st=st)
        if fx.get("contempt"):
            self.hit(tgt, fx["contempt"], "magic", "item", st=st)
        if fx.get("giant_killer"):
            bonus_hp = 0.0
            # game files: the 225 cap (non-shapers) is on the 2% part only
            pct = 0.02 * tgt.max_hp if tgt.is_shaper else min(225, 0.02 * tgt.max_hp)
            dmg = 20 + pct + 0.08 * bonus_hp
            self.hit(tgt, dmg, "phys", "item", st=st)
        if fx.get("exploit_weakness"):
            self.hit(tgt, 20, "phys", "item", st=st)
            tgt.add_stack("exploit", t, 3, 5)
        for key in ("blaze", "hellfire"):
            if fx.get(key):
                live = [d for d in tgt.dots if d[2] == key and d[1] > t]
                if len(live) < 3:
                    tgt.dots.append([10.0, t + 3, key])
                else:
                    live[0][1] = t + 3
        if fx.get("hellfire"):
            self.hellfire_count += 1
            if self.hellfire_count % 3 == 0:
                for e in self.alive_enemies():
                    self.hit(e, 75 + 0.3 * st.power, "magic", "item", aoe=True, st=st)
        if fx.get("static_discharge") and not shard:
            d = self.hit(tgt, 15 + 0.1 * st.power, "magic", "item", st=st)
            others = [e for e in self.alive_enemies() if e is not tgt]
            if others:
                self.hit(others[0], 0.5 * basic_dmg, "magic", "item", st=st)   # game files: half the basic only
        # Conquest (Aftermath), game files: a cast while the 3 s timer is free
        # arms the next basic for 6 s and starts the timer AT THE CAST
        # (used_ability); the basic uses it up.
        if fx.get("aftermath") and not shard and getattr(self, "aftermath_until", -1.0) >= t:
            self.aftermath_until = -1.0
            self.hit(tgt, 70 + 1.2 * st.power, "phys", "item", st=st)

    def basic_attack(self, tgt, st):
        crit_mult = 2.0 + self.fx.get("obliterate", 0)
        chance = min(1.0, st.mastery / 100.0)
        raw = st.attack_dmg * (1 + chance * (crit_mult - 1))
        if self.fx.get("windstrike"):
            raw *= 1 + 0.25 * 0.5
        dmg = self.hit(tgt, raw, "phys", "basic", st=st)
        if self.fx.get("puncture"):
            self.hit(tgt, 0.10 * st.attack_dmg, "true", "item", st=st)   # game files: the stat, no crit/Furor
        self._basic_landed(tgt, st)
        if "duelist" in self.passives:
            tgt.add_stack("duelist", self.t, 4, 3)
            per = scaled(5, 14, self.level) + 0.03 * st.power
            self.hit(tgt, per * tgt.stacks("duelist", self.t), "magic", "item", st=st)
        if "rogue" in self.passives and tgt.is_shaper and self.rogue_ready and KNOBS["rogue_first_hit"]:
            self.rogue_ready = False
            self.hit(tgt, scaled(12, 75, self.level) + 0.10 * st.power, "magic", "item", st=st)
        self.on_hit(tgt, st, basic_dmg=dmg)
        # Fate (Collateral Damage), game files: up to 3 other enemies near the
        # target each get a shard of 40% of the hit. A shard IS a basic attack
        # (IsBasic, can't crit): Lifedrain at the area rate, and on-hit items
        # fire on it (Resonance and Conquest's empowered hit excepted).
        if self.fx.get("collateral"):
            for e in [e for e in self.alive_enemies() if e is not tgt][:3]:
                d = self.hit(e, 0.40 * dmg, "phys", "basic", aoe=True, st=st)
                self._basic_landed(e, st)
                self.on_hit(e, st, basic_dmg=d, shard=True)
        self.attack_ready = self.t + st.attack_interval

    def _basic_landed(self, tgt, st):
        """On-hit effects every basic attack (Fate shards too) applies."""
        if self.fx.get("fast_forward"):
            cut = 0.5 * (1.0 if tgt.is_shaper else 0.5)
            for a in ("Q", "W", "E", "R"):   # game files: R too
                if a in self.ready:
                    self.ready[a] -= cut
        if self.fx.get("rising_hunger"):
            self.rh_stacks = min(5, (self.rh_stacks if self.rh_until > self.t else 0) + 1)
            self.rh_until = self.t + 4

    def ability_hit(self, tgt, raw, kind, st, aoe=False, single=False, dot=False):
        """Ability damage: overload from Mastery, plus Vanguard."""
        raw = raw * self.ability_mult(st)
        if self.fx.get("vanguard"):
            # game files: 10% Armor per Vanguard item; a damage-over-time tick gets 1/3
            raw += self.fx["vanguard"] * st.armor * (1 / 3 if dot else 1)
        d = self.hit(tgt, raw, kind, "ability", aoe=aoe, st=st)
        if self.fx.get("spirit_burn") and tgt.alive and tgt.burn_until <= self.t:
            total = 0.06 * tgt.max_hp
            if not tgt.is_shaper:
                total = min(320, total)
            tgt.dots.append([total / 3.0, self.t + 3, "burn"])
            tgt.burn_until = self.t + 3
        if single and self.fx.get("stormcall") and self.t >= self.ex_procs.get("storm", 0):
            self.ex_procs["storm"] = self.t + 6
            # Game files (Stormcall): the 5% max-Health part is capped at 320
            # against anything but a shaper.
            pct = 0.05 * tgt.max_hp if tgt.is_shaper else min(320, 0.05 * tgt.max_hp)
            self.hit(tgt, 20 + 0.5 * st.power + pct, "magic", "item", st=st)
        return d

    # ------------------------------------------------------------ abilities
    def used_ability(self, slot, st):
        t = self.t
        self.casts[slot] = self.casts.get(slot, 0) + 1
        self.last_ability = t
        if self.fx.get("aftermath") and t >= self.aftermath_ready:
            self.aftermath_ready = t + 3
            self.aftermath_until = t + 6
        if slot != "Q":
            self.last_other_ability = t
            self.q_amp = True
        self.haste_burst_until = t + BUFFS["haste_buff"]["numbers"]["on_ability_duration_s"]
        if self.fx.get("surge") and t >= self.surge_ready:
            self.surge_until, self.surge_ready = t + 4, t + 2
        if self.fx.get("power_overwhelming") and t >= self.po_ready:
            self.po_until, self.po_ready = t + 3, t + 2.5
        self.cast_lock = t + KNOBS["cast_time_s"]

    def cast_W(self, st):
        r = self.ranks["W"]
        self.used_ability("W", st)
        self.ready["W"] = self.t + bk.ability_cooldown(bk.cd_value(bk.W_CD, r), st)
        self.w_until = self.t + bk.W_DURATION
        self.w_next_tick = self.t + 1.0
        self.w_links = [e for e in self.alive_enemies()]

    def w_tick(self, st):
        r = self.ranks["W"]
        cap = bk.W_SHIELD_CAP[r - 1] + bk.W_SHIELD_CAP_RATIO * st.power
        for e in list(self.w_links):
            if not e.alive:
                continue
            self.ability_hit(e, bk.W_TICK[r - 1] + bk.W_TICK_RATIO * st.power, "magic", st, aoe=True, dot=True)
            amount = bk.W_SHIELD[r - 1] + bk.W_SHIELD_RATIO * st.power
            if not e.is_shaper:
                amount *= bk.W_VS_CREATURE
            current_w = sum(s[0] for s in self.shields if s[2] == "W" and s[1] > self.t)
            amount = max(0.0, min(amount, cap - current_w))
            if amount > 0:
                self.shields.append([amount, self.t + bk.W_SHIELD_LIFE, "W"])

    def close_gap(self):
        """A dash or pull: Basko ends up in melee range (gank chase only)."""
        if self.gap is not None and self.can_move():
            self.gap = min(self.gap, bk.ATTACK_RANGE)

    def can_move(self):
        """False while an enemy kit roots him (enemy_kits.Fight.root): his
        dashes, leaps and pulls wait for it to end; his other abilities and
        basic attacks go on. Only kit enemies root, so the old fights never
        see False."""
        return self.t >= self.rooted_until

    def cast_E1(self, st):
        r = self.ranks["E"]
        self.used_ability("E", st)
        self.close_gap()        # Onslaught steps forward
        self.e2_from = self.t + KNOBS["e_recast_delay_s"]
        self.e2_until = self.t + KNOBS["e_recast_window_s"]
        # Game files (ability_Enforcer_E_ForwardSlash Tick/Deactivate): the
        # cooldown is paid at the recast, or when the window ends unused.
        # Here: as if unused; cast_E2 moves it to recast time + cooldown.
        self.ready["E"] = self.e2_until + bk.ability_cooldown(bk.E_CD, st)
        for e in self.alive_enemies():
            self.ability_hit(e, bk.E_DMG[r - 1] + bk.E_RATIO * st.power, "phys", st, aoe=True)

    def cast_E2(self, st):
        r = self.ranks["E"]
        self.used_ability("E", st)
        self.e2_from, self.e2_until = 1e9, -1.0
        self.ready["E"] = self.t + bk.ability_cooldown(bk.E_CD, st)   # paid at the recast
        self.close_gap()        # the second cast leaps
        for e in self.alive_enemies():
            self.ability_hit(e, bk.E_DMG[r - 1] + bk.E_RATIO * st.power, "phys", st, aoe=True)
            e.next_swing = max(e.next_swing, self.t + 0.75)   # 0.75 s stun
            e.stunned_until = self.t + 0.75

    def q_empowered(self):
        """A W/E/R cast in the last 3 s whose amp no Q has used yet (game
        files: ability_Enforcer_Q_Bash deletes the buff = one empowered Q per
        W/E/R cast)."""
        return self.q_amp and self.t - self.last_other_ability <= 3.0

    def cast_Q(self, tgt, st):
        r = self.ranks["Q"]
        emp = self.q_empowered()
        self.q_emp += emp
        self.q_amp = False
        self.used_ability("Q", st)
        self.ready["Q"] = self.t + bk.ability_cooldown(bk.Q_CD, st)
        self.close_gap()        # Revolt rushes the target
        if emp:
            self.ability_hit(tgt, bk.Q_EMP[r - 1] + bk.Q_EMP_RATIO * st.power, "phys", st, single=True)
            if tgt.alive:
                self.on_hit(tgt, st, from_q=True)
        else:
            self.ability_hit(tgt, bk.Q_BASE[r - 1] + bk.Q_RATIO * st.power, "phys", st, single=True)

    def cast_R(self, tgt, st):
        r = self.ranks["R"]
        self.used_ability("R", st)
        self.ready["R"] = self.t + bk.ability_cooldown(bk.R_CD[r - 1], st)
        self.close_gap()        # Uprising pulls Basko to the target
        frac = tgt.hp / tgt.max_hp
        m = min(1.0, max(0.0, (1 - frac) / 0.75))
        lo = bk.R_MIN[r - 1] + bk.R_MIN_RATIO * st.power
        hi = bk.R_MAX[r - 1] + bk.R_MAX_RATIO * st.power
        self.ability_hit(tgt, lo + (hi - lo) * m, "phys", st, single=True)

    def choose_and_act(self, st, r_policy=None, window_end=None):
        """Pick what Basko does this slice. Returns True if he acted."""
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        # Hit creatures that are already fighting first, smallest first.
        angry = [e for e in foes if e.aggro]
        tgt = min(angry or foes, key=lambda e: e.hp)
        # Tactic "one_by_one": no area abilities while another creature in
        # the camp is still calm (area damage would wake it up).
        aoe_ok = self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)
        rk = self.ranks
        canQ = rk["Q"] > 0 and t >= self.ready["Q"]
        canW = rk["W"] > 0 and t >= self.ready["W"] and aoe_ok
        canE1 = rk["E"] > 0 and t >= self.ready["E"] and self.e2_until < t and aoe_ok
        canE2 = self.e2_from <= t <= self.e2_until and aoe_ok
        canR = rk["R"] > 0 and t >= self.ready["R"] and tgt.is_shaper
        if not self.can_move():          # rooted: Q rushes, E steps / leaps, R pulls him
            canQ = canE1 = canE2 = canR = False
        can_attack = True
        if self.gap is not None:
            # Gank chase: each ability needs the target within its range.
            g = self.gap
            canQ = canQ and g <= bk.Q_RANGE
            canW = canW and g <= bk.W_RANGE
            canE1 = canE1 and g <= bk.E_RANGE
            canE2 = canE2 and g <= bk.E_RANGE
            canR = canR and g <= bk.R_RANGE
            can_attack = g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Out of reach: W first (slow, and it empowers Q), then the
                # first thing that closes the gap. R closes from 1000 if
                # nothing else can.
                if canW:
                    self.cast_W(st)
                    return True
                if canE1:
                    self.cast_E1(st)
                    return True
                if canQ:
                    self.cast_Q(tgt, st)
                    return True
                if canE2:
                    self.cast_E2(st)
                    return True
                if canR and g > bk.Q_RANGE and self.ready["Q"] - t > 0.5:
                    self.cast_R(tgt, st)
                    return True
                return False
        if canR and r_policy == "opener":
            self.cast_R(tgt, st)
            return True
        if canR and r_policy == "finisher":
            low = tgt.hp / tgt.max_hp <= 0.25
            late = window_end is not None and t + KNOBS["cast_time_s"] + 0.1 >= window_end
            if low or late:
                self.cast_R(tgt, st)
                return True
        if canW:
            self.cast_W(st)
            return True
        if canQ and self.q_empowered():
            self.cast_Q(tgt, st)
            return True
        if canE1:
            self.cast_E1(st)
            return True
        q_soon = rk["Q"] > 0 and self.ready["Q"] - t <= 0.5
        if canE2 and (q_soon or self.e2_until - t < 0.3):
            self.cast_E2(st)
            return True
        if canQ:
            soon = [self.ready["W"] - t if rk["W"] else 99,
                    self.ready["E"] - t if rk["E"] else 99,
                    (self.e2_from - t) if self.e2_until >= t else 99]
            if min(soon) > 1.0 or not aoe_ok:
                self.cast_Q(tgt, st)
                return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    # ------------------------------------------------------------ damage in
    def heal(self, amount):
        if amount <= 0:
            return
        amount *= 1 + self.fx.get("vital_blessing", 0.0)
        # Mortal Strike (the Parasite's fire, tools/parasite.py): less healing while it burns
        if self.t < getattr(self, "heal_cut_until", -1.0):
            amount *= 1 - self.heal_cut
        mx = self._last_max_hp
        self.hp = min(mx, self.hp + amount)

    def take_hit(self, e, st):
        t = self.t
        power = e.power - (10 if e.stacks("power_down", t) or e.stacks("subdue", t) or e.stacks("power_lock", t) else 0)
        raw = e.attack + max(0.0, power)
        dmg = raw * 100.0 / (100.0 + max(0.0, st.armor))
        dmg -= self.fx.get("toughness_flat", 0) * (2 if e.is_shaper else 1)
        dmg = max(0.0, dmg)
        dmg *= (1 - self.fx.get("basic_dr", 0)) * (1 - self.fx.get("basic_dr2", 0))
        if self.armor_dr_until > t:
            dmg *= 1 - 0.01 * self.armor_dr_stacks
        if e.stacks("power_lock", t):
            dmg *= 0.9
        if self.avatar_until > t:
            dmg *= 0.9
        self.take_damage(dmg, st)
        # Adamance Lockdown: each physical hit from a shaper = a stack for 4 s
        # (ASSUMED: a new stack refreshes the 4 s); at 5 nearby enemies lose
        # 40% attack speed (and 30% move speed) for 3 s.
        if self.fx.get("lockdown") and e.is_shaper:
            n = getattr(self, "lock_stacks", 0) if getattr(self, "lock_stack_until", -1) > t else 0
            n += 1
            self.lock_stack_until = t + 4
            if n >= 5:
                n = 0
                for o in self.alive_enemies():
                    o.debuff["lockdown"] = (1, t + 3)
            self.lock_stacks = n

    def take_magic(self, raw, st):
        """Magic damage from an enemy shaper's abilities (gank only)."""
        mr = max(0.0, st.mr)
        dmg = raw * 100.0 / (100.0 + mr)
        # Power Lock (Subjugation): "all damage they deal" -10%, magic too
        # (1v1 duel/gank: the locked enemy is the one casting)
        if any(o.stacks("power_lock", self.t) for o in self.alive_enemies()):
            dmg *= 0.9
        if self.avatar_until > self.t:     # Hope: the 10% DR is on all damage
            dmg *= 0.9
        # Will (Void), game files: -10% magic damage, at most 10 a hit
        if self.fx.get("void"):
            dmg -= min(10.0, 0.10 * dmg)
        # Faith (Arcane Aegis): magic-only shield, +25 every 3 s up to 375
        if self.fx.get("arcane_aegis"):
            t = self.t
            n = int((t - self.aegis_t) // 3)
            if n > 0:
                self.aegis = min(375.0, self.aegis + 25 * n)
                self.aegis_t += 3 * n
            used = min(self.aegis, dmg)
            self.aegis -= used
            dmg -= used
        self.take_damage(dmg, st)

    def take_damage(self, dmg, st):
        t = self.t
        self.last_taken = t
        # Berserker: 5% less damage for 2 s after he damages an enemy shaper
        if "berserker" in self.passives and t - self.last_hit_shaper <= 2.0:
            dmg *= 0.95
        self.dmg_taken += dmg
        for s in sorted(self.shields, key=lambda s: s[1]):
            if s[1] <= t or dmg <= 0:
                continue
            used = min(s[0], dmg)
            s[0] -= used
            dmg -= used
        self.shields = [s for s in self.shields if s[0] > 1e-9 and s[1] > t]
        if dmg <= 0:
            return
        if self.fx.get("last_stand") and t >= self.laststand_ready and (self.hp - dmg) / st.max_hp < 0.30:
            self.laststand_ready = t + 60
            self.shields.append([350.0, t + 5, "laststand"])
            return self.take_damage(dmg, st)
        self.hp -= dmg
        frac = self.hp / st.max_hp
        if self.HAS_UNDERDOG and frac < 0.5 and t >= self.underdog_ready:
            self.underdog_until, self.underdog_ready = t + bk.UNDERDOG_S, t + bk.UNDERDOG_CD
        if frac < 0.5 and self.fx.get("shield_wall") and t >= self.shieldwall_ready:
            self.shieldwall_until, self.shieldwall_ready = t + 4, t + 30
        if frac < 0.5 and self.fx.get("avatar") and t >= self.avatar_ready:
            self.avatar_until, self.avatar_ready = t + 3, t + 30
            self.avatar_ext = 0
        if frac < 0.30 and self.fx.get("ashborn") and t >= self.ashborn_ready:
            self.ashborn_until, self.ashborn_ready = t + 5, t + 120
        # Defiance (Cornered Beast), game files: dropping under 25% resets Q, W
        # and E and gives +50% cooldown reduction (see stats()); back at 25% or
        # more it switches off and can fire again (no cooldown).
        if self.fx.get("cornered_beast"):
            if frac < 0.25 and not getattr(self, "cornered_active", False):
                for a in ("Q", "W", "E"):
                    self.ready[a] = t
                self.cornered_active = True
            elif frac >= 0.25:
                self.cornered_active = False

    def escape_boost(self, st):
        """Gank escape: use a kit speed-up if one is ready. Basko has none."""
        return None

    # ------------------------------------------------------------ rewards
    def vanquish(self, enemies, camp_type=None):
        """Vanquish (spell, opendawngate.com/wiki/spells/vanquish): 300 + 30 x
        level true damage to one creature, 75 s cooldown. Used when ready at
        the start of a camp on the creature with the most Health, only on
        the camp types in knob vanquish_camp_types (Muzzy 2026-12-19: big
        camps, money pigs, Parasite; small camps are easy). camp_type None
        = any camp. Assumed: no Lifedrain, no Hunter bonus, no item procs."""
        if not KNOBS["vanquish"] or self.t < self.vanq_ready:
            return 0.0
        types = KNOBS["vanquish_camp_types"]
        if camp_type is not None and types is not None and camp_type not in types:
            return 0.0
        alive = [e for e in enemies if e.alive]
        if not alive:
            return 0.0
        tgt = max(alive, key=lambda e: e.hp)
        # the Hunter bonus (+10% vs creatures) applies to Vanquish too: Muzzy's match 4 log (2026-12-21)
        # shows "base 330.00 ... outgoing 363.00" on the first buff at level 1
        raw = KNOBS["vanquish_base"] + KNOBS["vanquish_per_level"] * self.level
        dmg = min(tgt.hp, raw * (HUNTER_DMG if hunter_on(tgt) else 1.0))
        tgt.hp -= dmg
        if not tgt.aggro:
            tgt.aggro = True
            tgt.next_swing = self.t + KNOBS["creature_first_swing_s"]
        self.dmg_dealt += dmg
        self.vanq_dmg += dmg
        self.dealt_by["spell"] = self.dealt_by.get("spell", 0.0) + dmg
        self.vanq_ready = self.t + KNOBS["vanquish_cooldown_s"]
        if tgt.hp <= 0 and tgt.alive:
            self.kill(tgt)
        return dmg

    def kill(self, e):
        e.alive = False
        e.hp = 0
        self.kills += 1
        self.vim += e.vim + (KNOBS["hunter_bonus_vim_expected"] if hunter_on(e) else 0)
        if hunter_on(e):
            self.heal(HUNTER_HEAL * e.max_hp)
        c = self.fx.get("consume")
        if c:
            self.heal(c[0] * c[1] * 2)       # doubled for melee shapers
        if e.buff:
            self.buffs[e.buff] = self.t + BUFFS[e.buff]["duration_s"]
        self.gain_xp(e.xp)

    def alive_enemies(self):
        return [e for e in self.enemies if e.alive]

    # ------------------------------------------------------------ one slice
    def tick(self, dt, st):
        """Everything that happens over time, in or out of a fight."""
        t = self.t
        mx = st.max_hp
        regen = st.regen5 / 5.0
        if self.fx.get("wellspring"):
            regen *= 1 + max(0.0, 1 - self.hp / mx)
        heal = regen * dt
        if self.potion_until > t:
            heal += 10.0 * dt
        if self.moxie_until > t and self.in_combat:
            heal += 0.006 * mx * dt
        if self.ashborn_until > t:
            heal += 0.30 * mx / 5.0 * dt
        self.heal(heal)
        # potion: drink when 150+ Health is missing
        if self.potions > 0 and self.potion_until <= t and mx - self.hp >= 150:
            self.potions -= 1
            self.potion_until = t + 15
        # Warden: shield after 10 s without taking damage
        if "warden" in self.passives and t - self.last_taken >= 10 and \
                not any(s[2] == "warden" and s[1] > t for s in self.shields):
            self.shields.append([0.07 * mx, 1e9, "warden"])
        # damage over time on enemies
        for e in self.alive_enemies():
            for d in e.dots:
                if d[1] > t:
                    self.hit(e, d[0] * dt, "magic", "item", aoe=True, st=st, procs=False)
        # Glory's aura
        if self.fx.get("blazing_aura") and self.in_combat:
            for e in self.alive_enemies():
                d = self.hit(e, (20 + 0.015 * mx) * dt, "magic", "item", aoe=True, st=st, procs=False)
                self.glory_dealt = getattr(self, "glory_dealt", 0.0) + (d or 0.0)   # bookkeeping

    def step(self, dt, r_policy=None, window_end=None):
        st = self.stats()
        self._last_max_hp = st.max_hp
        if not getattr(self, "backed_off", False):            # out of the fight for a moment (knob fight_rhythm): no hits, no casts
            self.choose_and_act(st, r_policy, window_end)
        if self.w_until >= self.t >= self.w_next_tick - 1e-9:
            self.w_tick(self.stats())
            self.w_next_tick += 1.0
        st = self.stats()
        self._last_max_hp = st.max_hp
        self.tick(dt, st)
        for e in self.alive_enemies():
            if e.aggro and e.attack > 0 and self.t >= e.next_swing:
                if hasattr(e, "swing_at"):
                    e.swing_at(self, st)      # an enemy with its own basic (the Parasite)
                else:
                    self.take_hit(e, st)
                slow = 1 / 0.7 if e.stacks("subdue", self.t) else 1.0
                if e.stacks("lockdown", self.t):
                    slow = 1 / 0.6
                # an attack-speed slow from a kit (Desecrator's W): share taken off
                aslow = e.stacks("atk_slow", self.t)
                if aslow:
                    slow *= 1 / (1 - aslow)
                e.next_swing = self.t + e.interval * slow
        self.t += dt

    # ------------------------------------------------------------ fights
    def start_fight(self, enemies):
        self.enemies = enemies
        self.in_combat = True
        self.combat_since = None
        for f in list(self.flasks_pending):
            if f == "Flask of Moxie":
                self.moxie_until = self.t + 120
                self.hp += 90 + 15 * self.level
            elif f == "Flask of Prowess":
                self.prowess_until = self.t + 120
            self.flasks_pending.remove(f)

    def fight(self, enemies, max_s=180.0, no_death=False):
        """Fight until the camp is dead. With no_death, Basko keeps going
        below 0 Health (used for the smooth score: the minus number says
        how much Health he was short)."""
        self.start_fight(enemies)
        dt = KNOBS["dt"]
        end = self.t + max_s
        camp_type = getattr(self, "fight_camp_type", None)
        while self.alive_enemies() and (self.hp > 0 or no_death) and self.t < end:
            # Vanquish the moment it comes back mid-fight, not only at the start of a camp (knob
            # vanquish_mid_fight; Muzzy's match 4: the fungus buff died in 10.2 s, the sim needed 15+)
            if (KNOBS.get("vanquish_mid_fight", True) and camp_type is not None
                    and self.t >= self.vanq_ready and KNOBS["vanquish"]):
                self.vanquish(self.alive_enemies(), camp_type)
            self.step(dt)
        self.in_combat = False
        self.out_of_combat_since = self.t
        self.combat_since = None
        return self.hp > 0 and not self.alive_enemies()

    def wait(self, seconds, step=0.25):
        """Walk or stand around (no enemies) for `seconds`."""
        end = self.t + seconds
        while self.t < end - 1e-9:
            d = min(step, end - self.t)
            st = self.stats()
            self._last_max_hp = st.max_hp
            self.tick(d, st)
            self.t += d

    def walk(self, metres, step=0.25):
        """Walk a distance; speed can change on the way (Outrider)."""
        units = metres * 34.0
        while units > 1e-6:
            st = self.stats()
            self._last_max_hp = st.max_hp
            d = min(step, units / st.move)
            self.tick(d, st)
            units -= st.move * d
            self.t += d


# ------------------------------------------------------------------ Petrus
class PetrusEngine(Engine):
    """Petrus's kit on top of the shared engine (numbers in petrus.py).

    What changes from Basko: no Underdog, his own Q/W/E/R and his own
    choices. Items, passive stones, Hunter bonuses, Lifedrain, Warden,
    levelling and the creatures' swings all come from Engine unchanged.

    Choices in the jungle:
      * W first: leap in, hit the camp, stun it 0.75 s.
      * Q on the creature with the most max Health (Q hits a share of it).
      * E (3 s spin) when neither Q nor W comes ready within the spin, and
        the spin would do more than his attacks in the same 3 s (spin_now
        says why). He lets the spin run its course.
      * Basic attacks in between (none while spinning, knob).
    In a gank or duel: W to close the gap + stun, Q, E, and R as opener or
    finisher (both are tried, the better one kept, like Basko's R).
    """
    HAS_UNDERDOG = False

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        self.spin_until = -1.0        # E spin running until
        self.spin_next_tick = 1e9
        super().__init__(setup, level=level, t=t, xp=xp)

    # ------------------------------------------------------------ stats
    def temp(self):
        tmp = super().temp()
        if self.spin_until > self.t:
            tmp["move_pct"] = tmp.get("move_pct", 0) + pt.E_MOVE_PCT
        return tmp

    def spinning(self):
        return self.spin_until > self.t

    # ------------------------------------------------------------ abilities
    def used_ability(self, slot, st):
        # "It can also be ended early by casting any other ability."
        if slot != "E" and self.spinning():
            self.spin_until = self.t
            self.spin_next_tick = 1e9
        super().used_ability(slot, st)
        # game files: each ability's own wind-up
        self.cast_lock = self.t + KNOBS["petrus_cast_time_s"].get(slot, KNOBS["cast_time_s"])

    def in_reach(self, e, reach):
        """Is enemy `e` within `reach` units? In the jungle and the duel the
        fight is in melee (gap None), so everything is in reach."""
        return self.gap is None or not e.is_shaper or self.gap <= reach

    def cast_W(self, st):
        r = self.ranks["W"]
        self.used_ability("W", st)
        self.ready["W"] = self.t + bk.ability_cooldown(pt.cd_value(pt.W_CD, r), st)
        self.close_gap()          # Force Slam leaps onto the target
        for e in self.alive_enemies():
            self.ability_hit(e, pt.W_DMG[r - 1] + pt.W_RATIO * st.power, "phys", st, aoe=True)
            e.next_swing = max(e.next_swing, self.t + pt.W_STUN)
            e.stunned_until = max(e.stunned_until, self.t + pt.W_STUN)

    def cast_Q(self, tgt, st):
        r = self.ranks["Q"]
        self.used_ability("Q", st)
        self.ready["Q"] = self.t + bk.ability_cooldown(pt.cd_value(pt.Q_CD, r), st)
        raw = pt.q_damage(r, st.power, tgt.max_hp, not tgt.is_shaper, KNOBS["petrus_q_cap_on"])
        self.ability_hit(tgt, raw, "phys", st, single=True)

    def cast_E(self, st):
        r = self.ranks["E"]
        self.used_ability("E", st)
        self.ready["E"] = self.t + bk.ability_cooldown(pt.cd_value(pt.E_CD, r), st)
        self.spin_until = self.t + pt.E_DURATION
        # Game files: casting E puts any of Q/W/R that is under 0.5 s from
        # ready back to 0.5 s (so the spin isn't ended at once).
        for a in ("Q", "W", "R"):
            self.ready[a] = max(self.ready[a], self.t + 0.5)
        # Game files (modifier_Artificer_E_Spin Activate): the first hit lands
        # at the cast, then one every 0.5 s: 0, 0.5 ... 2.5 = 6 hits.
        self._last_max_hp = st.max_hp
        self.spin_tick(st)
        self.spin_next_tick = self.t + KNOBS["petrus_e_tick_s"]

    def escape_boost(self, st):
        """Gank escape: spin (E) for its +15% speed if it is ready."""
        if self.ranks["E"] > 0 and self.t >= self.ready["E"] and not self.spinning():
            self.cast_E(st)

    def spin_tick(self, st):
        """One tick of the spin: a share of the total to everyone near.
        Each enemy shaper hit cuts Q, W and R cooldowns by 0.33 s."""
        r = self.ranks["E"]
        # Rounding guard: the ticks are 0.5 s apart, the same as Life
        # Leech's 0.5 s gate (Hunger's heal on hit). Two ticks are exactly
        # 0.5 s apart, but adding up the time step leaves a speck of rounding
        # (1e-15 s), so the gate was "not ready yet" on some ticks at some
        # time steps and not others: about 10 Health a camp, adding up over
        # the clear. Treat "ready within a microsecond" as ready.
        if 0.0 < self.leech_ready - self.t < 1e-6:
            self.leech_ready = self.t
        n_ticks = pt.E_DURATION / KNOBS["petrus_e_tick_s"]
        per = (pt.E_DMG[r - 1] + pt.E_RATIO * st.power) / n_ticks
        for e in self.alive_enemies():
            if not self.in_reach(e, pt.E_RADIUS):
                continue
            self.ability_hit(e, per, "phys", st, aoe=True)
            if e.is_shaper:
                for a in ("Q", "W", "R"):
                    self.ready[a] -= pt.E_CDR_PER_SHAPER_HIT

    def r_raw(self, st):
        r = self.ranks["R"]
        raw = pt.R_DMG[r - 1] + pt.R_RATIO * st.power
        if KNOBS["petrus_r_wall_hit"]:
            raw += pt.R_WALL[r - 1] + pt.R_WALL_RATIO * st.power
        return raw

    def cast_R(self, tgt, st):
        r = self.ranks["R"]
        self.used_ability("R", st)
        self.ready["R"] = self.t + bk.ability_cooldown(pt.cd_value(pt.R_CD, r), st)
        self.ability_hit(tgt, self.r_raw(st), "phys", st, single=True)
        # launched away: lands farther off (gank chase only), can't act in the air
        tgt.stunned_until = max(tgt.stunned_until, self.t + KNOBS["petrus_r_airborne_s"])
        tgt.next_swing = max(tgt.next_swing, self.t + KNOBS["petrus_r_airborne_s"])
        if self.gap is not None:
            self.gap += KNOBS["petrus_r_knockback_units"]

    # ------------------------------------------------------------ choices
    def choose_and_act(self, st, r_policy=None, window_end=None):
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        angry = [e for e in foes if e.aggro]
        big = max(foes, key=lambda e: (e.max_hp, e.hp))        # Q: most max Health
        # basic attacks: smallest first, or (knob petrus_basic_target "biggest") on the big creature the way
        # Muzzy plays it (match 4 log: the small ones die late, from the spin, the big one early)
        if KNOBS.get("petrus_basic_target", "smallest") == "biggest":
            tgt = big
        else:
            tgt = min(angry or foes, key=lambda e: e.hp)
        aoe_ok = self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)
        rk = self.ranks
        spinning = self.spinning()
        canQ = rk["Q"] > 0 and t >= self.ready["Q"]
        canW = rk["W"] > 0 and t >= self.ready["W"] and aoe_ok and self.can_move()   # W leaps
        canE = rk["E"] > 0 and t >= self.ready["E"] and aoe_ok and not spinning
        canR = rk["R"] > 0 and t >= self.ready["R"] and tgt.is_shaper
        can_attack = KNOBS["petrus_e_can_attack"] or not spinning
        if self.gap is not None:
            # Gank chase: each ability needs the target within its range.
            g = self.gap
            canQ = canQ and g <= pt.Q_RANGE
            canW = canW and g <= pt.W_RANGE
            canR = canR and g <= pt.R_RANGE
            can_attack = can_attack and g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Out of reach: leap in with W; else spin (it speeds him up
                # 15% and hits once he is within 275); else Q if in its range.
                if canW:
                    self.cast_W(st)
                    return True
                if canE:
                    self.cast_E(st)
                    return True
                if canQ and not spinning:
                    self.cast_Q(tgt, st)
                    return True
                return False
        if canR and r_policy == "opener":
            self.cast_R(tgt, st)
            return True
        if canR and r_policy == "finisher":
            # cast when R alone would about finish him, or at the window's end
            est = self.r_raw(st) * 100.0 / (100.0 + max(0.0, tgt.armor - st.pen_flat))
            low = tgt.hp <= est or tgt.hp / tgt.max_hp <= 0.25
            late = window_end is not None and t + KNOBS["cast_time_s"] + 0.1 >= window_end
            if low or late:
                self.cast_R(tgt, st)
                return True
        if spinning:
            # let the spin run its course; attack only if the knob allows it
            if can_attack and t >= self.attack_ready:
                self.basic_attack(tgt, st)
                return True
            return False
        weave = KNOBS.get("petrus_weave", "off")
        armed = self.fx.get("aftermath") and getattr(self, "aftermath_until", -1.0) >= t
        if (tgt.is_shaper and can_attack and t >= self.attack_ready
                and ((weave == "aftermath" and armed) or weave == "always")):
            # weave (knob petrus_weave): land the basic before the next
            # ability (burst check 2026-12-22), paying the basic's wind-up
            self.basic_attack(tgt, st)
            self.cast_lock = t + KNOBS["petrus_basic_windup_s"]
            return True
        if canW:
            self.cast_W(st)
            return True
        if canQ:
            self.cast_Q(tgt if tgt.is_shaper else big, st)
            return True
        if canE and self.spin_now(foes, tgt, st, aoe_ok):
            self.cast_E(st)
            return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    def est_dmg(self, raw, e, st):
        """Rough damage `raw` physical does to `e` after its Armor (and the
        Hunter bonus vs creatures). Only for choices, not for the real hit."""
        d = raw * 100.0 / (100.0 + max(0.0, e.armor - st.pen_flat))
        return d * HUNTER_DMG if hunter_on(e) else d

    def spin_now(self, foes, tgt, st, aoe_ok):
        """Start the E spin now? Two checks, both built so that a tiny
        change in timing can't flip a whole fight (the old rule did: see
        STATE.md, Petrus early score swinging with the time step).

        1. Don't spin over W. A spin blocks his other abilities for its
           3 s (casting one ends it, wasting the rest). If W (leap, area
           hit, stun: his opener) comes ready within knob petrus_e_wait_s,
           he attacks and waits for it. The old rule had no wait: W coming
           ready 0.01 s too late meant spin first and W 3 s late, which
           reshuffled every cooldown for the rest of the clear (page 3:
           one camp 10 s -> 14 s, about 180 Health).
           Why not wait for Q too: Q is one hit on one creature, so pushing
           it back costs little, while holding the spin costs 3 s of area
           damage on the whole camp. Tried 2026-12-19: waiting for Q made
           some camps ~2 s longer and brought back flips at the wait's edge;
           waiting for W only gives the same clears for any wait 0.5-3 s.
        2. Worth more than attacks? He can't attack while spinning, so the
           spin (its damage on each creature it hits, no more than each
           one's Health left) must beat what his attacks would do in the
           same 3 s (no more than the Health left). Near the edge both
           choices do about the same damage, so a flip is cheap.
        Against a shaper he always spins (each tick also cuts his Q/W/R
        cooldowns)."""
        t = self.t
        wait = KNOBS["petrus_e_wait_s"]
        rk = self.ranks
        if rk["W"] > 0 and aoe_ok and self.ready["W"] - t < wait:
            return False
        if tgt.is_shaper:
            return True
        per = (pt.E_DMG[rk["E"] - 1] + pt.E_RATIO * st.power) * self.ability_mult(st)
        spin = sum(min(e.hp, self.est_dmg(per, e, st)) for e in foes if self.in_reach(e, pt.E_RADIUS))
        n_att = pt.E_DURATION / st.attack_interval
        attacks = min(sum(e.hp for e in foes), n_att * self.est_dmg(st.attack_dmg, tgt, st))
        return spin > attacks

    # ------------------------------------------------------------ one slice
    def step(self, dt, r_policy=None, window_end=None):
        # the spin's ticks land before this slice's choices
        if self.spin_until - 1e-6 > self.t >= self.spin_next_tick - 1e-9:
            st = self.stats()
            self._last_max_hp = st.max_hp
            self.spin_tick(st)
            self.spin_next_tick += KNOBS["petrus_e_tick_s"]
        super().step(dt, r_policy, window_end)


# ------------------------------------------------------------------ Salous
class SalousEngine(Engine):
    """Salous's kit on top of the shared engine (numbers in salous.py).

    What changes from Basko: no Underdog, his own Q/W/E/R, his passive
    speed, and his own choices. Items, passive stones, Hunter bonuses,
    Lifedrain, Warden, levelling and the creatures' swings come from Engine.

    Choices (no "is it worth it" cut-offs: every ability is used as soon
    as it is ready, so a tiny change in timing can't flip a decision):
      * W first: Haste (faster attacks, shorter cooldowns) and the seals.
      * Q shockwave (marks up to 3 creatures / the target), then one lunge
        per marked enemy straight away (the marks last only 4 s).
      * E on the enemy his attacks are on.
      * Basic attacks in between, smallest creature first.
      * R on shapers only, as opener or finisher (both tried, like Basko).
    Gank chase: Q shockwave from up to 1000, lunge in (that closes the
    gap), W for its Haste (Haste adds move speed) if still out of reach.
    """
    HAS_UNDERDOG = False

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        self.w_haste, self.w_haste_until = 0.0, -1.0     # W's Haste bonus
        self.seals_left, self.seals_until, self.seal_next = 0, -1.0, 1e9
        self.q_marks, self.q_marks_until = [], -1.0      # lunges still owed
        self.shaper_hit_at = {}                          # passive: id -> last hit time
        super().__init__(setup, level=level, t=t, xp=xp)

    # ------------------------------------------------------------ stats
    def temp(self):
        tmp = super().temp()
        if self.w_haste_until > self.t:
            # the same path as every other Haste: attack speed, cooldowns, speed
            tmp["haste_flat"] = tmp.get("haste_flat", 0.0) + self.w_haste
        n = sum(1 for at in self.shaper_hit_at.values() if self.t - at <= sl.PASSIVE_WINDOW_S)
        if n:
            tmp["move_pct"] = tmp.get("move_pct", 0) + sl.passive_move_pct(n)
        return tmp

    def on_damage(self, tgt, dmg, kind, tag, st):
        # passive: "damaged with an attack or ability" (not items) an enemy shaper
        if tgt.is_shaper:
            self.shaper_hit_at[id(tgt)] = self.t
        super().on_damage(tgt, dmg, kind, tag, st)

    def in_reach(self, e, reach):
        """In the jungle and the duel the fight is in melee (gap None)."""
        return self.gap is None or not e.is_shaper or self.gap <= reach

    def area_ok(self, foes):
        """May area damage land? Tactic one_by_one: not while another
        creature in the camp is still calm (it would wake up)."""
        return self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)

    # ------------------------------------------------------------ abilities
    def cast_W(self, st):
        r = self.ranks["W"]
        self.used_ability("W", st)
        self.ready["W"] = self.t + bk.ability_cooldown(sl.cd_value(sl.W_CD, r), st)
        self.w_haste =sl.W_HASTE[r - 1]
        self.w_haste_until = self.t + sl.W_DURATION
        self.seals_left = sl.W_SEALS
        self.seals_until = self.t + sl.W_DURATION
        self.seal_next = self.t + KNOBS["salous_w_seal_break_s"]

    def escape_boost(self, st):
        """Gank escape: W for its Haste (Haste adds move speed) if ready.
        His passive (+8% after damaging a shaper, 5 s) counts on its own."""
        if self.ranks["W"] > 0 and self.t >= self.ready["W"]:
            self.cast_W(st)

    def seal_check(self, st):
        """A seal breaks when an enemy is in contact and its turn has come:
        damage to every nearby enemy. The last one refreshes the Haste."""
        t = self.t
        if self.seals_left <= 0 or t > self.seals_until or t < self.seal_next - 1e-9:
            return
        foes = self.alive_enemies()
        near = [e for e in foes if self.in_reach(e, sl.W_RADIUS)]
        if not near or not self.area_ok(foes):
            # Nothing touching, or (tactic one_by_one) calm creatures close
            # by that the seal's blast would wake: he keeps the seals off
            # them. The next seal breaks as soon as it can.
            return
        r = self.ranks["W"]
        for e in near:
            self.ability_hit(e, sl.W_DMG[r - 1] + sl.W_RATIO * st.power, "phys", st, aoe=True)
        self.seals_left -= 1
        self.seal_next = t + KNOBS["salous_w_seal_break_s"]
        if self.seals_left == 0:
            self.w_haste_until = t + sl.W_DURATION   # "Haste bonus is refreshed"

    def cast_Q1(self, tgt, st, aoe_ok):
        """The shockwave: the target plus up to 2 behind it (in a camp)."""
        r = self.ranks["Q"]
        self.used_ability("Q", st)
        hits = [tgt]
        if self.gap is None and aoe_ok:
            # creatures already fighting first, then the rest, smallest first
            others = sorted((e for e in self.alive_enemies() if e is not tgt),
                            key=lambda e: (not e.aggro, e.hp))
            hits += others[:max(0, KNOBS["salous_q_camp_hits"] - 1)]
        for e in hits:
            self.ability_hit(e, sl.Q_DMG[r - 1] + sl.Q_RATIO * st.power, "phys", st, aoe=True)
        self.q_marks = [e for e in hits if e.alive]
        self.q_marks_until = self.t + sl.Q_MARK_S
        # Game files (ability_Penitent_Q_ChakraStrike fn 3): the cooldown is
        # paid in Deactivate = after the last lunge, or when the window ends.
        # Here: as if the window runs out; cast_Q2 pulls it in after the last
        # lunge (marked enemies that died count as used: UNSURE, the script
        # only says "last lunge").
        self.q_cd_s = bk.ability_cooldown(sl.cd_value(sl.Q_CD, r), st)
        self.ready["Q"] = (self.q_marks_until if self.q_marks else self.t) + self.q_cd_s

    def live_marks(self):
        if self.t > self.q_marks_until:
            return []
        return [e for e in self.q_marks if e.alive]

    def cast_Q2(self, tgt, st):
        """A recast: lunge onto one marked enemy (once per mark)."""
        r = self.ranks["Q"]
        self.used_ability("Q", st)
        self.q_marks = [e for e in self.q_marks if e is not tgt]
        if not any(e.alive for e in self.q_marks):   # last lunge: Deactivate pays the cooldown now
            self.ready["Q"] = self.t + self.q_cd_s
        self.close_gap()
        self.ability_hit(tgt, sl.Q_LUNGE[r - 1] + sl.Q_LUNGE_RATIO * st.power, "phys", st, single=True)

    def cast_E(self, tgt, st):
        r = self.ranks["E"]
        self.used_ability("E", st)
        self.ready["E"] = self.t + bk.ability_cooldown(sl.cd_value(sl.E_CD, r), st)
        self.ability_hit(tgt, sl.E_DMG[r - 1] + sl.E_RATIO * st.power, "phys", st, single=True)
        # root: can't move (gank chase); it still attacks, so next_swing stays
        tgt.rooted_until = max(tgt.rooted_until, self.t + sl.E_ROOT)

    def r_raw(self, st):
        r = self.ranks["R"]
        return sl.R_DMG[r - 1] + sl.R_RATIO * st.power

    def cast_R(self, tgt, st):
        r = self.ranks["R"]
        self.used_ability("R", st)
        self.ready["R"] = self.t + bk.ability_cooldown(sl.cd_value(sl.R_CD, r), st)
        dist = 0.0 if self.gap is None else self.gap
        for e in self.alive_enemies():
            if not self.in_reach(e, sl.R_RANGE):
                continue
            self.ability_hit(e, self.r_raw(st), "phys", st, aoe=True)
            if dist <= KNOBS["salous_r_adjacent_units"]:
                e.stunned_until = max(e.stunned_until, self.t + sl.R_STUN)
                e.next_swing = max(e.next_swing, self.t + sl.R_STUN)
            else:
                e.slow_pct, e.slow_until = sl.r_slow(dist), self.t + sl.R_SLOW_S

    # ------------------------------------------------------------ choices
    def choose_and_act(self, st, r_policy=None, window_end=None):
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        angry = [e for e in foes if e.aggro]
        tgt = min(angry or foes, key=lambda e: e.hp)          # smallest first
        aoe_ok = self.area_ok(foes)
        rk = self.ranks
        marks = self.live_marks()
        lunge_to = tgt if tgt in marks else (min(marks, key=lambda e: e.hp) if marks else None)
        # Tactic one_by_one: the shockwave is aimed so only the target is
        # hit (cast_Q1 with aoe_ok False), so Q1 is allowed either way.
        canQ1 = rk["Q"] > 0 and t >= self.ready["Q"]
        canQ2 = lunge_to is not None and self.can_move()          # the lunge moves him
        canW = rk["W"] > 0 and t >= self.ready["W"] and aoe_ok
        canE = rk["E"] > 0 and t >= self.ready["E"]
        canR = rk["R"] > 0 and t >= self.ready["R"] and tgt.is_shaper
        can_attack = True
        if self.gap is not None:
            # Gank chase: each ability needs the target within its range.
            # A lunge reaches a marked target anywhere the shockwave could.
            g = self.gap
            canQ1 = canQ1 and g <= sl.Q_RANGE
            canQ2 = canQ2 and g <= sl.Q_RANGE
            canE = canE and g <= sl.E_RANGE
            canR = canR and g <= sl.R_RANGE
            can_attack = g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Out of reach: shockwave, then lunge in; else W for speed;
                # R as an opener slows it from up to 680.
                if canQ1:
                    self.cast_Q1(tgt, st, aoe_ok)
                    return True
                if canQ2:
                    self.cast_Q2(lunge_to, st)
                    return True
                if canW:
                    self.cast_W(st)
                    return True
                if canR and r_policy == "opener":
                    self.cast_R(tgt, st)
                    return True
                return False
        if canR and r_policy == "opener":
            self.cast_R(tgt, st)
            return True
        if canR and r_policy == "finisher":
            # cast when R alone would about finish him, or at the window's end
            est = self.r_raw(st) * 100.0 / (100.0 + max(0.0, tgt.armor - st.pen_flat))
            low = tgt.hp <= est or tgt.hp / tgt.max_hp <= 0.25
            late = window_end is not None and t + KNOBS["cast_time_s"] + 0.1 >= window_end
            if low or late:
                self.cast_R(tgt, st)
                return True
        if canW:
            self.cast_W(st)
            return True
        if canQ1:
            self.cast_Q1(tgt, st, aoe_ok)
            return True
        if canQ2:
            self.cast_Q2(lunge_to, st)
            return True
        if canE:
            self.cast_E(tgt, st)
            return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    # ------------------------------------------------------------ one slice
    def step(self, dt, r_policy=None, window_end=None):
        # seals break before this slice's choices
        if self.seals_left > 0:
            st = self.stats()
            self._last_max_hp = st.max_hp
            self.seal_check(st)
        super().step(dt, r_policy, window_end)


# ------------------------------------------------------------------ Freia
class FreiaEngine(Engine):
    """Freia's kit on top of the shared engine (numbers in freia.py).

    What changes from Basko: her own base stats and Haste ratios (1 attack
    speed, 0.2% cooldown a point), no Underdog, Rage + Mounting Fury, her
    own Q/W/E/R with 50-Rage recasts, and her own choices. Items (her basic
    attacks go through Engine.basic_attack, so every on-hit item works),
    passive stones, Hunter bonuses, Lifedrain, Warden, levelling and the
    creatures' swings come from Engine.

    Lifedrain: the bleed's ticks heal 33% like every other damage over time
    (Basko's W ticks, Petrus's spin ticks: ability_hit with aoe=True); the
    Q recast (the bleed's rest at once + the extra hit) is one single-target
    hit, so it heals in full. W's hit is an area hit (33%).

    Choices (no "is it worth it" cut-offs: every ability as soon as ready):
      * R first if ready (shapers only; knob freia_r_camp_types for camps).
      * First casts W, Q, E (W leaps in and hits the whole camp).
      * Recasts whenever she has 50 Rage and a window is open, in the
        order of knob freia_recast_priority ("QWE"). Q and E recasts only
        on the enemy the first cast hit (the "second enemy" use is not
        modelled).
      * Basic attacks in between, smallest creature first (as Salous).
      * R ignores the opener/finisher policy: it is a buff, used at once.
    Gank chase: W leaps in from up to 600, the W recast dashes in again; E's
    40% slow and the E recast's 1 s stun slow / stop the target's run
    (Enemy.slow_pct, stunned_until: the same hooks as Salous's R and E).
    Escape: an open W recast (50 Rage) for +60% move speed 3 s.
    """
    HAS_UNDERDOG = False

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        # Rage: 0 at the start of the game; any later engine (gank, duel)
        # starts where Rage settles out of combat (50).
        game_start = level == 1 and t == 0.0 and xp == 0.0
        self.rage = KNOBS["freia_rage_start"] if game_start else float(fr.RAGE_SPLIT)
        self.fury = []                                   # Mounting Fury stacks: expiry times
        self.wrath_until = -1.0
        self.recast_until = {"Q": -1.0, "W": -1.0, "E": -1.0}
        self.recast_tgt = {"Q": None, "E": None}         # who the first cast hit
        self.pending_cd = {}                             # knob freia_cd_from_first_cast False
        self.gouges = []                                 # [target, raw per tick, ticks left, next tick]
        self.w_speed_until = -1.0
        self.camp_type = None                            # set at each camp (see vanquish)
        self.charge_ready = 0.0                          # Impulse's Zealous Charge (item dash)
        super().__init__(setup, level=level, t=t, xp=xp)

    # ------------------------------------------------------------ stats
    def stats(self):
        return bk.compute_stats(self.level, self.page, self.prof, self.temp(), bs=fr.BS)

    def _raw_armor(self):
        return bk.base_line("armor", self.level, fr.BS) + bk.permanent_flat(self.page, self.prof, "Armor")

    def _raw_mr(self):
        return bk.base_line("magic_resistance", self.level, fr.BS) + bk.permanent_flat(self.page, self.prof, "MagicResist")

    def fury_stacks(self):
        return sum(1 for e in self.fury if e > self.t)

    def temp(self):
        tmp = super().temp()
        n = self.fury_stacks()
        if n:
            per = fr.fury_haste_per_stack(self.level) * (2 if self.wrath_until > self.t else 1)
            # the same path as every other Haste: attack speed, cooldowns, speed
            tmp["haste_flat"] = tmp.get("haste_flat", 0.0) + n * per
        if self.w_speed_until > self.t:
            tmp["move_pct"] = tmp.get("move_pct", 0) + fr.W_MOVE_PCT
        return tmp

    # ------------------------------------------------------------ passive
    def add_fury(self, stacks):
        t = self.t
        live = sorted(e for e in self.fury if e > t)
        live += [t + fr.FURY_S] * stacks
        if KNOBS["freia_fury_refresh_all"]:
            live = [t + fr.FURY_S] * len(live)
        self.fury = live[-fr.FURY_MAX:]                  # the oldest drop off past 6
        self.hold_fury_in_wrath()

    def hold_fury_in_wrath(self):
        """Game files: while Wrath (R) lasts the stacks don't run out; they
        get their 3 s back when it ends."""
        if self.wrath_until > self.t:
            self.fury = [max(e, self.wrath_until + fr.FURY_S) for e in self.fury if e > self.t]

    def basic_attack(self, tgt, st):
        bonus = 0.0
        if self.wrath_until > self.t and self.ranks["R"] > 0:
            missing = 1 - tgt.hp / tgt.max_hp
            bonus = fr.r_bonus(self.ranks["R"], st.power, missing)
        super().basic_attack(tgt, st)              # damage + every on-hit item
        if bonus > 0 and tgt.alive:
            # Wrath's bonus: basic attack damage, no second round of procs
            self.hit(tgt, bonus, "phys", "basic", st=st, procs=False)
        self.rage = min(fr.RAGE_MAX, self.rage + fr.RAGE_PER_ATTACK)
        self.add_fury(2 if tgt.is_shaper else 1)

    def tick(self, dt, st):
        super().tick(dt, st)
        if self.rage < fr.RAGE_SPLIT:
            self.rage = min(fr.RAGE_SPLIT, self.rage + KNOBS["freia_rage_regen_per_s"] * dt)
        elif self.rage > fr.RAGE_SPLIT and not self.in_combat:
            self.rage = max(fr.RAGE_SPLIT, self.rage - KNOBS["freia_rage_decay_per_s"] * dt)

    # ------------------------------------------------------------ helpers
    def in_reach(self, e, reach):
        """In the jungle and the duel the fight is in melee (gap None)."""
        return self.gap is None or not e.is_shaper or self.gap <= reach

    def area_ok(self, foes):
        return self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)

    def vanquish(self, enemies, camp_type=None):
        self.camp_type = camp_type                 # R may be allowed on this camp
        return super().vanquish(enemies, camp_type)

    def first_cast(self, slot, cd_list, st):
        """Start a first cast: cooldown and the recast window."""
        self.used_ability(slot, st)
        cd = fr.ability_cooldown(fr.cd_value(cd_list, self.ranks[slot]), st)
        window = fr.recast_window(slot)
        if KNOBS["freia_cd_from_first_cast"]:
            self.ready[slot] = self.t + cd
        else:
            self.ready[slot] = self.t + window + cd   # counted from the window's end...
            self.pending_cd[slot] = cd                 # ...or from the recast
        self.recast_until[slot] = self.t + window

    def recast_open(self, slot):
        if self.rage < fr.RECAST_COST or self.t > self.recast_until[slot]:
            return False
        if slot in self.recast_tgt:
            tgt = self.recast_tgt[slot]
            return tgt is not None and tgt.alive
        return True

    def spend_recast(self, slot, st):
        self.rage -= fr.RECAST_COST
        self.recast_until[slot] = -1.0
        self.used_ability(slot, st)
        if not KNOBS["freia_cd_from_first_cast"]:
            self.ready[slot] = self.t + self.pending_cd.get(slot, 0.0)

    # ------------------------------------------------------------ abilities
    def cast_Q1(self, tgt, st):
        """Gouge: a bleed over 3 s, dealt in ticks (knob freia_q_tick_s)."""
        self.first_cast("Q", fr.Q_CD, st)
        n = max(1, round(fr.Q_BLEED_S / KNOBS["freia_q_tick_s"]))
        per = fr.bleed_total(self.ranks["Q"], st.power) / n
        self.gouges = [g for g in self.gouges if g[0] is not tgt]
        self.gouges.append([tgt, per, n, self.t + KNOBS["freia_q_tick_s"]])
        self.recast_tgt["Q"] = tgt

    def cast_Q2(self, st):
        """Recast on the Gouged target: the bleed's rest at once + extra."""
        tgt = self.recast_tgt["Q"]
        self.spend_recast("Q", st)
        rest = sum(g[1] * g[2] for g in self.gouges if g[0] is tgt)
        self.gouges = [g for g in self.gouges if g[0] is not tgt]
        r = self.ranks["Q"]
        extra = fr.Q_EXTRA[r - 1] + fr.Q_EXTRA_RATIO * st.power
        self.ability_hit(tgt, rest + extra, "phys", st, single=True)

    def gouge_ticks(self, st):
        tick = KNOBS["freia_q_tick_s"]
        for g in self.gouges:
            if g[0].alive and g[2] > 0 and self.t >= g[3] - 1e-9:
                self.ability_hit(g[0], g[1], "phys", st, aoe=True)   # damage over time
                g[2] -= 1
                g[3] += tick
        self.gouges = [g for g in self.gouges if g[0].alive and g[2] > 0]

    def w_hit(self, st):
        r = self.ranks["W"]
        for e in self.alive_enemies():
            self.ability_hit(e, fr.W_DMG[r - 1] + fr.W_RATIO * st.power, "phys", st, aoe=True)

    def cast_W1(self, st):
        self.first_cast("W", fr.W_CD, st)
        self.close_gap()                       # leaps onto the target
        self.w_hit(st)

    def cast_W2(self, st):
        self.spend_recast("W", st)
        self.close_gap()                       # dashes again
        self.w_hit(st)
        self.w_speed_until = self.t + fr.W_MOVE_S

    def cast_E1(self, tgt, st):
        self.first_cast("E", fr.E_CD, st)
        r = self.ranks["E"]
        self.ability_hit(tgt, fr.E_DMG[r - 1] + fr.E_RATIO * st.power, "phys", st, single=True)
        tgt.slow_pct, tgt.slow_until = fr.E_SLOW, self.t + fr.E_SLOW_S   # gank chase only
        self.recast_tgt["E"] = tgt

    def cast_E2(self, st):
        tgt = self.recast_tgt["E"]
        self.spend_recast("E", st)
        if KNOBS["freia_e_recast_damage"]:
            r = self.ranks["E"]
            self.ability_hit(tgt, fr.E_DMG[r - 1] + fr.E_RATIO * st.power, "phys", st, single=True)
        tgt.stunned_until = max(tgt.stunned_until, self.t + fr.E_STUN)
        tgt.next_swing = max(tgt.next_swing, self.t + fr.E_STUN)

    def cast_R(self, tgt, st):
        r = self.ranks["R"]
        self.used_ability("R", st)
        self.ready["R"] = self.t + fr.ability_cooldown(fr.cd_value(fr.R_CD, r), st)
        self.wrath_until = self.t + fr.R_DURATION
        self.hold_fury_in_wrath()
        for e in self.alive_enemies():
            if self.in_reach(e, fr.R_RADIUS):
                # feared: no swings (a feared runner still runs, so no stun)
                e.next_swing = max(e.next_swing, self.t + fr.R_FEAR_S)

    def escape_boost(self, st):
        """Gank escape: an open W recast (50 Rage) for +60% speed, 3 s."""
        if self.recast_open("W"):
            self.spend_recast("W", st)
            self.w_speed_until = self.t + fr.W_MOVE_S

    # ------------------------------------------------------------ choices
    def choose_and_act(self, st, r_policy=None, window_end=None):
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        angry = [e for e in foes if e.aggro]
        tgt = min(angry or foes, key=lambda e: e.hp)          # smallest first
        aoe_ok = self.area_ok(foes)
        rk = self.ranks
        camps_ok = KNOBS["freia_r_camp_types"] or ()
        # While a slot's recast window is open its button is the recast: no new
        # first cast, even if a cooldown cut (Zeal's Fast Forward) made it "ready".
        free = {s: t > self.recast_until[s] for s in "QWE"}
        can = {
            "R": rk["R"] > 0 and t >= self.ready["R"] and (tgt.is_shaper or self.camp_type in camps_ok),
            "W1": rk["W"] > 0 and t >= self.ready["W"] and free["W"] and aoe_ok,
            "Q1": rk["Q"] > 0 and t >= self.ready["Q"] and free["Q"],
            "E1": rk["E"] > 0 and t >= self.ready["E"] and free["E"],
            "Q2": self.recast_open("Q"),
            "W2": self.recast_open("W") and aoe_ok,
            "E2": self.recast_open("E"),
        }
        if not self.can_move():          # rooted: W leaps / dashes
            can["W1"] = can["W2"] = False
        can_attack = True
        if self.gap is not None:
            # Gank chase: each ability needs the target within its range.
            g = self.gap
            reach = {"R": fr.R_RADIUS, "W1": fr.W_RANGE, "W2": KNOBS["freia_w_recast_range"],
                     "Q1": KNOBS["freia_q_range"], "Q2": KNOBS["freia_q_range"],
                     "E1": fr.E_RANGE, "E2": fr.E_RANGE}
            can = {k: v and g <= reach[k] for k, v in can.items()}
            can_attack = g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Impulse (Zealous Charge): an attack order out of melee range
                # dashes her to the enemy shaper; 20 s cooldown. Used first,
                # so W stays for damage. Range not in the data: knob.
                if ("Impulse" in self.setup.get("items", []) and self.t >= self.charge_ready and self.can_move()
                        and g <= self.setup.get("zealous_charge_range", KNOBS["zealous_charge_range"])):
                    self.close_gap()
                    self.charge_ready = self.t + 20.0
                    return True
                # Out of reach: leap in (W), or dash in again (W recast).
                if can["W1"]:
                    self.cast_W1(st)
                    return True
                if can["W2"]:
                    self.cast_W2(st)
                    return True
        if can["R"]:
            self.cast_R(tgt, st)
            return True
        if can["W1"]:
            self.cast_W1(st)
            return True
        if can["Q1"]:
            self.cast_Q1(tgt, st)
            return True
        if can["E1"]:
            self.cast_E1(tgt, st)
            return True
        for slot in KNOBS["freia_recast_priority"]:
            if can[slot + "2"]:
                {"Q": self.cast_Q2, "W": self.cast_W2, "E": self.cast_E2}[slot](st)
                return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    # ------------------------------------------------------------ one slice
    def step(self, dt, r_policy=None, window_end=None):
        # the bleed's ticks land before this slice's choices
        if self.gouges:
            st = self.stats()
            self._last_max_hp = st.max_hp
            self.gouge_ticks(st)
        super().step(dt, r_policy, window_end)


# ------------------------------------------------------------------ Desecrator
class DesecratorEngine(Engine):
    """Desecrator's kit on top of the shared engine (numbers in
    desecrator.py, spec notes/sim2/kits.md section 3).

    What changes from Basko: his own base stats (BASE_STATS, Haste 0.5 for
    both attack speed and cooldowns), no Underdog, MAGIC damage on every
    ability and on the passive (Engine.hit uses the target's MR for
    kind "magic"), and his own choices.

    Passive Mindrot: a basic attack adds magic damage, once per 5 s per
    target, DOUBLE vs creatures. So his basics go to a creature whose
    Mindrot timer is free first (smallest first), then the smallest.

    Choices in the jungle (no "is it worth it" cut-offs):
      * Q first: every creature takes the big first-grave hit, knocked up
        0.75 s (no swings meanwhile).
      * E next: lands 1 s later on the whole camp (root: creatures still
        swing, so no effect on them).
      * W: creatures swing 15-35% slower for 2 s.
      * Basic attacks in between.
      * R (Deathfog) on shapers only (knob desecrator_r_camp_types for
        camps): first cloud at once, the next as each cloud ends, up to 3
        in 14 s. R is a damage-over-time ult, so opener and finisher are
        the same play here: cast as soon as it is ready (r_policy None =
        no R, as for the others).
    Gank chase: no dash. Q from 985 (knock-up 0.75 s: it can't run), E from
    760 (root 1 s, lands 1 s later: assumed it still hits), W from 450
    (35% slow), R from 1700; he walks the rest.
    """
    HAS_UNDERDOG = False
    BASE_STATS = ds.BS

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        self.e_pending = []           # [land time, rank]
        self.r_clouds = []            # [lands, ends]
        self.r_casts_left = 0
        self.r_window_until = -1.0
        self.r_next_tick = 1e9
        self.r_last_cast = -1e9
        self.r_rank = 0
        self.camp_type = None
        self.mindrot_dealt = 0.0      # bookkeeping: passive damage dealt
        super().__init__(setup, level=level, t=t, xp=xp)

    # ------------------------------------------------------------ helpers
    def used_ability(self, slot, st):
        super().used_ability(slot, st)
        self.cast_lock = self.t + KNOBS["desecrator_cast_time_s"].get(slot, KNOBS["cast_time_s"])

    def in_reach(self, e, reach):
        """In the jungle and the duel the fight is in melee (gap None)."""
        return self.gap is None or not e.is_shaper or self.gap <= reach

    def area_ok(self, foes):
        return self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)

    def vanquish(self, enemies, camp_type=None):
        self.camp_type = camp_type                 # R may be allowed on this camp
        return super().vanquish(enemies, camp_type)

    # ------------------------------------------------------------ passive
    def basic_attack(self, tgt, st):
        super().basic_attack(tgt, st)              # damage + every on-hit item
        t = self.t
        if tgt.alive and not tgt.stacks("mindrot_cd", t):
            # Mindrot: magic, once per 5 s per target, x2 vs non-shapers (a
            # shaper is also silenced 0.75 s: not modelled, the sim's enemy
            # shaper casts nothing). Part of the basic: no second round of procs.
            tgt.debuff["mindrot_cd"] = (1, t + ds.P_TARGET_CD)
            raw = ds.passive_damage(self.level, st.power, tgt.is_shaper)
            self.mindrot_dealt += self.hit(tgt, raw, "magic", "basic", st=st, procs=False)

    # ------------------------------------------------------------ abilities
    def cast_Q(self, st, aoe_ok=True):
        r = self.ranks["Q"]
        self.used_ability("Q", st)
        self.ready["Q"] = self.t + ds.CD_PAID_AT + bk.ability_cooldown(ds.cd_value(ds.Q_CD, r), st)
        hits = [e for e in self.alive_enemies() if self.in_reach(e, ds.Q_RANGE)]
        # angry first, then lowest Health; one_by_one keeps only that one (review 2026-12-22:
        # cutting before sorting hit and woke a calm creature)
        hits.sort(key=lambda e: (not e.aggro, e.hp))
        if not aoe_ok:
            hits = hits[:1]
        n_big = KNOBS["desecrator_q_big_hits"]
        for i, e in enumerate(hits):
            big = (n_big is None or i < n_big) and (self.gap is None or not e.is_shaper or self.gap <= ds.Q_BIG_REACH)
            self.ability_hit(e, ds.q_damage(r, st.power, big), "magic", st, aoe=True)
            # knocked up 0.75 s: no swings, no running
            e.next_swing = max(e.next_swing, self.t + ds.Q_KNOCKUP)
            e.stunned_until = max(e.stunned_until, self.t + ds.Q_KNOCKUP)

    def cast_W(self, st):
        r = self.ranks["W"]
        self.used_ability("W", st)
        self.ready["W"] = self.t + bk.ability_cooldown(ds.cd_value(ds.W_CD, r), st)
        p = ds.W_SLOW[r - 1]
        t = self.t
        for e in self.alive_enemies():
            if not self.in_reach(e, ds.W_RADIUS):
                continue
            # attack speed -p for 2 s: a swing already under way comes later too
            if e.next_swing > t:
                # an attack-speed slow, not crowd control: the Parasite's immunity
                # doesn't block it (TargetSlow has no IsSlow descriptor; review sim2d2-review)
                e._own_swing = True
                e.next_swing = t + (e.next_swing - t) / (1 - p)
            e.debuff["atk_slow"] = (p, t + ds.W_SLOW_S)
            e.slow_pct, e.slow_until = p, t + ds.W_SLOW_S     # move speed (gank chase)

    def cast_E(self, st):
        r = self.ranks["E"]
        self.used_ability("E", st)
        self.ready["E"] = self.t + ds.CD_PAID_AT + bk.ability_cooldown(ds.cd_value(ds.E_CD, r), st)
        self.e_pending.append([self.t + KNOBS["desecrator_e_delay_s"], r])

    def e_land(self, st):
        t = self.t
        due = [p for p in self.e_pending if t >= p[0] - 1e-9]
        if not due:
            return
        self.e_pending = [p for p in self.e_pending if t < p[0] - 1e-9]
        for _, r in due:
            for e in self.alive_enemies():
                # the circle was aimed where the enemy stood; a gank target
                # in range at the cast is assumed still in it (UNSURE: it has
                # 1 s to walk out)
                self.ability_hit(e, ds.e_damage(r, st.power), "magic", st, aoe=True)
                # root 1 s (can't run; creatures still swing), then the 30% zone
                e.rooted_until = max(e.rooted_until, t + ds.E_ROOT)
                e.slow_pct, e.slow_until = ds.E_ZONE_SLOW, t + ds.E_ROOT + ds.E_ZONE_S

    def r_open(self):
        """A Deathfog recast is open: casts left, inside the 14 s window, and
        either the last cloud is about to end (clouds don't stack) or waiting
        that long would leave no room for the casts still left. The casts left
        share the rest of the window evenly, so all 3 land: about 0 / 7 / 13.9 s
        (review 2026-12-22: waiting for each cloud to end lost the 3rd cast)."""
        if self.r_casts_left <= 0 or self.t > self.r_window_until:
            return False
        land_s = KNOBS["desecrator_r_land_s"]
        wait = ds.R_CLOUD_S - land_s                           # next cloud lands as the last one ends
        share = (self.r_window_until - 0.1 - self.r_last_cast) / self.r_casts_left
        return self.t >= self.r_last_cast + min(wait, share) - 1e-9

    def cast_R(self, tgt, st):
        t = self.t
        first = not self.r_open()
        self.used_ability("R", st)
        r = self.ranks["R"]
        cd = bk.ability_cooldown(ds.cd_value(ds.R_CD, r), st)
        if first:
            self.r_rank = r
            self.r_casts_left = ds.R_CASTS - 1
            self.r_window_until = t + ds.R_WINDOW
            # game files: the cooldown is paid after the 3rd cast or when the
            # 14 s window ends (exact start in the engine: UNSURE)
            self.ready["R"] = self.r_window_until + cd
        else:
            self.r_casts_left -= 1
            if self.r_casts_left <= 0:
                self.ready["R"] = t + cd
        self.r_last_cast = t
        land = t + KNOBS["desecrator_r_land_s"]
        self.r_clouds.append([land, land + ds.R_CLOUD_S])
        if self.r_next_tick >= 1e9:               # no ticks running: start at the landing
            self.r_next_tick = land

    def r_ticks(self, st):
        """One Deathfog tick a second while a cloud is down (0.98 s marker:
        two clouds never tick twice in the same second)."""
        t = self.t
        self.r_clouds = [c for c in self.r_clouds if c[1] > t]
        if t < self.r_next_tick - 1e-9:
            return
        if not any(c[0] <= t + 1e-9 for c in self.r_clouds):
            nxt = [c[0] for c in self.r_clouds]
            self.r_next_tick = min(nxt) if nxt else 1e9
            return
        for e in self.alive_enemies():
            if not self.in_reach(e, ds.R_RANGE):
                continue
            raw = ds.r_tick(self.r_rank, st.power, e.max_hp, e.is_shaper)
            self.ability_hit(e, raw, "magic", st, aoe=True, dot=True)
        self.r_next_tick = t + 1.0

    def escape_boost(self, st):
        """Gank escape: no speed-up in his kit (W slows chasers: not modelled)."""
        return None

    # ------------------------------------------------------------ choices
    def choose_and_act(self, st, r_policy=None, window_end=None):
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        angry = [e for e in foes if e.aggro]
        pool = angry or foes
        # Mindrot: a creature whose 5 s timer is free first, smallest first
        fresh = [e for e in pool if not e.stacks("mindrot_cd", t)]
        tgt = min(fresh or pool, key=lambda e: e.hp)
        aoe_ok = self.area_ok(foes)
        rk = self.ranks
        # R vs a shaper only when the caller asks for R (r_policy set, as for
        # the others: None = a fight without the ultimate); opener and
        # finisher are the same play for a damage-over-time ult
        r_target_ok = ((tgt.is_shaper and r_policy is not None)
                       or (not tgt.is_shaper and self.camp_type in (KNOBS["desecrator_r_camp_types"] or ())))
        can = {
            "Q": rk["Q"] > 0 and t >= self.ready["Q"],
            "W": rk["W"] > 0 and t >= self.ready["W"] and aoe_ok,
            "E": rk["E"] > 0 and t >= self.ready["E"] and aoe_ok,
            "R": rk["R"] > 0 and r_target_ok and (self.r_open() or t >= self.ready["R"]),
        }
        can_attack = True
        if self.gap is not None:
            g = self.gap
            reach = {"Q": ds.Q_RANGE, "W": ds.W_RADIUS, "E": ds.E_RANGE, "R": ds.R_RANGE}
            can = {k: v and g <= reach[k] for k, v in can.items()}
            can_attack = g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Out of reach (no dash): knock it up, root it, slow it.
                for k in ("Q", "E", "W"):
                    if can[k]:
                        {"Q": lambda: self.cast_Q(st, aoe_ok), "E": lambda: self.cast_E(st),
                         "W": lambda: self.cast_W(st)}[k]()
                        return True
                if can["R"] and r_policy == "opener":
                    self.cast_R(tgt, st)
                    return True
                return False
        if can["R"]:
            self.cast_R(tgt, st)
            return True
        if can["Q"]:
            self.cast_Q(st, aoe_ok)
            return True
        if can["E"]:
            self.cast_E(st)
            return True
        if can["W"]:
            self.cast_W(st)
            return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    # ------------------------------------------------------------ one slice
    def step(self, dt, r_policy=None, window_end=None):
        # E's delayed hit and R's ticks land before this slice's choices
        if self.e_pending or self.r_clouds:
            st = self.stats()
            self._last_max_hp = st.max_hp
            if self.e_pending:
                self.e_land(st)
            if self.r_clouds:
                self.r_ticks(st)
        super().step(dt, r_policy, window_end)

    def fight(self, enemies, max_s=180.0, no_death=False):
        out = super().fight(enemies, max_s=max_s, no_death=no_death)
        self.e_pending = []                        # a late E has nothing left to hit
        self.r_clouds, self.r_next_tick = [], 1e9  # nor a cloud still up (review: it ticked on the next fight)
        return out


# ------------------------------------------------------------------ Viridian
class ViridianEngine(Engine):
    """Viridian's kit on top of the shared engine (numbers in viridian.py,
    spec notes/sim2/kits.md section 4; internal name DeepOne).

    What changes from Basko: his own base stats (BASE_STATS), no Underdog,
    Rage (0 at spawn; +10 per basic and knife hit; out of combat -4/s, each
    point drained heals him), knives (2 held, a new one every 6 s cut by
    Haste), the knife's damage amp on its target, and his own choices.

    Choices in the jungle (no "is it worth it" cut-offs except E's Rage):
      * Q knife whenever one is held and the 0.75 s lockout is over, at
        the nearest knife-free enemy: his basic target first (2 s after a
        basic), then shapers, then the smallest creature (GUESS for
        "nearest": the creatures stand together).
      * W first cast when ready: dash, +move speed, the next basic is
        empowered and unlocks the recast; W recast as soon as it unlocks.
      * E on the creature with the most Health once Rage is full (knob
        viridian_e_min_rage), or when E would kill its target.
      * Basic attacks in between, smallest creature first.
      * R on shapers only, as opener or finisher (both tried, like Salous).
    Gank chase: knife from 625, W dashes 500 (twice), R charges 1000 and
    drags the target with him (gap closed).
    """
    HAS_UNDERDOG = False
    BASE_STATS = vr.BS

    def __init__(self, setup, level=1, t=0.0, xp=0.0):
        # Rage: 0 at spawn (modifier_DeepOne_Passive.Activate); any later
        # engine (gank, duel) starts at 0 too: out of combat it drains away.
        self.rage = 0.0
        self.knives = int(KNOBS["viridian_knives_start"])
        self.knife_next = None        # time the next knife arrives (None = full)
        self.q_lock_until = 0.0
        self.w_window_until = -1.0    # first cast's 4 s window (recast possible)
        self.w_recast_ok = False      # the empowered basic landed: recast unlocked
        self.w_cd_s = 0.0
        self.w_emp_until = -1.0       # next basic empowered until
        self.w_speed_until = -1.0
        self.w_speed_pct = 0.0
        self.rage_healed = 0.0        # bookkeeping: Health from Rage
        super().__init__(setup, level=level, t=t, xp=xp)

    # ------------------------------------------------------------ stats
    def temp(self):
        tmp = super().temp()
        if self.w_speed_until > self.t:
            tmp["move_pct"] = tmp.get("move_pct", 0) + self.w_speed_pct
        return tmp

    def used_ability(self, slot, st):
        super().used_ability(slot, st)
        if slot == "W":
            self.cast_lock = self.t + KNOBS["viridian_w_cast_s"]
        else:
            self.cast_lock = self.t + KNOBS["viridian_cast_time_s"].get(slot, KNOBS["cast_time_s"])

    def in_reach(self, e, reach):
        return self.gap is None or not e.is_shaper or self.gap <= reach

    # ------------------------------------------------------------ passive
    def hit(self, tgt, raw, kind, tag, aoe=False, st=None, procs=True):
        # Knife Toss amp: the target takes more damage from Viridian, per
        # knife stack (game files: ModifyDamageFinal when the attacker is him)
        n = tgt.stacks("knife_amp", self.t)
        if n:
            raw *= 1 + n * getattr(tgt, "knife_amp_pct", 0.0)
        return super().hit(tgt, raw, kind, tag, aoe=aoe, st=st, procs=procs)

    def add_rage(self, amount):
        self.rage = min(vr.RAGE_MAX, self.rage + amount)

    def rage_heal(self, points, st):
        """Rage drained or spent -> Health (only while hurt)."""
        if points <= 0:
            return
        before = self.hp
        self.heal(points * vr.heal_per_rage(self.level, st.power))
        self.rage_healed += self.hp - before

    def tick(self, dt, st):
        super().tick(dt, st)
        # out of combat: -1 Rage every 0.25 s, each point heals
        if not self.in_combat and self.rage > 0:
            d = min(self.rage, vr.RAGE_DRAIN_PER_S * dt)
            self.rage -= d
            self.rage_heal(d, st)
        self.knife_regen(st)

    def knife_regen(self, st):
        """A new knife every 6 s x (1 - cooldown cut) while he holds < 2."""
        t = self.t
        while self.knives < vr.Q_KNIVES:
            if self.knife_next is None:
                self.knife_next = t + bk.ability_cooldown(vr.Q_KNIFE_S, st)
            if t < self.knife_next - 1e-9:
                return
            self.knives += 1
            self.knife_next = (self.knife_next + bk.ability_cooldown(vr.Q_KNIFE_S, st)
                               if self.knives < vr.Q_KNIVES else None)
        self.knife_next = None

    def basic_attack(self, tgt, st):
        t = self.t
        emp = self.w_emp_until >= t
        if emp and tgt.alive:
            # Surge: the next basic's bonus (part of the basic: no second
            # round of procs). It crits with the basic (his match of 2026-12-25,
            # tools/viridian_log_check.py): the average crit, like basic_attack.
            self.w_emp_until = -1.0
            raw = vr.w_bonus(self.ranks["W"], st.power)
            if KNOBS["viridian_w_crits"]:
                raw *= 1 + min(1.0, st.mastery / 100.0) * (1.0 + self.fx.get("obliterate", 0))
            self.hit(tgt, raw, "phys", "basic", st=st, procs=False)
            if self.w_window_until >= t:
                self.w_recast_ok = True             # that hit unlocks the recast
        landed = tgt.alive
        super().basic_attack(tgt, st)
        if landed:
            self.add_rage(vr.RAGE_PER_HIT)
            tgt.debuff["knife_priority"] = (1, t + vr.Q_PRIORITY_S)

    # ------------------------------------------------------------ abilities
    def knife_target(self, pool):
        """Nearest knife-free enemy in range: his basic target first, then
        shapers, then the smallest (GUESS for 'nearest' in a camp)."""
        t = self.t
        ok = [e for e in pool if not e.stacks("knife", t) and self.in_reach(e, vr.Q_RANGE)]
        if not ok:
            return None
        return min(ok, key=lambda e: (not e.stacks("knife_priority", t), not e.is_shaper, not e.aggro, e.hp))

    def cast_Q(self, tgt, st):
        r = self.ranks["Q"]
        t = self.t
        self.used_ability("Q", st)
        self.knives -= 1
        self.knife_regen(st)                       # the generator starts now
        self.q_lock_until = t + vr.Q_LOCKOUT       # static: Haste doesn't cut it
        self.attack_ready = max(self.attack_ready, t + vr.Q_BASIC_DELAY)
        landed = tgt.alive
        self.ability_hit(tgt, vr.knife_damage(r, st.power), "phys", st, single=True)
        if landed:
            self.add_rage(vr.RAGE_PER_HIT)
            tgt.debuff["knife"] = (1, t + vr.Q_MARK_S)
            tgt.add_stack("knife_amp", t, vr.Q_AMP_S, vr.Q_AMP_MAX)
            tgt.knife_amp_pct = vr.Q_AMP[r - 1]

    def dash(self):
        """W's dash: 500 toward the target (gank chase only)."""
        if self.gap is not None and self.can_move():
            self.gap = max(bk.ATTACK_RANGE, self.gap - vr.W_DASH)

    def cast_W1(self, st):
        r = self.ranks["W"]
        t = self.t
        self.used_ability("W", st)
        self.dash()
        self.w_cd_s = bk.ability_cooldown(vr.cd_value(vr.W_CD, r), st)
        # game files: the cooldown is paid in Deactivate = at the recast, or
        # when the 4 s window ends unused (cast_W2 moves it)
        self.w_window_until = t + vr.W_WINDOW
        self.ready["W"] = self.w_window_until + self.w_cd_s
        self.w_recast_ok = False
        self.w_emp_until = t + vr.W_WINDOW
        self.w_speed_until, self.w_speed_pct = t + vr.W_WINDOW, vr.W_MOVE[r - 1]

    def cast_W2(self, st):
        r = self.ranks["W"]
        t = self.t
        self.used_ability("W", st)
        self.dash()
        self.w_window_until = -1.0
        self.w_recast_ok = False
        self.ready["W"] = t + self.w_cd_s
        self.w_emp_until = t + vr.W_WINDOW
        self.w_speed_until, self.w_speed_pct = t + vr.W_WINDOW, vr.W_MOVE[r - 1]

    def e_raw(self, st):
        return vr.e_damage(self.ranks["E"], st.power, self.rage if KNOBS["viridian_e_rage_linear"] else
                           (vr.RAGE_MAX if self.rage >= vr.RAGE_MAX else 0.0))

    def cast_E(self, tgt, st):
        r = self.ranks["E"]
        t = self.t
        raw = self.e_raw(st)
        self.used_ability("E", st)
        self.ready["E"] = t + bk.ability_cooldown(vr.cd_value(vr.E_CD, r), st)
        spent, self.rage = self.rage, 0.0
        if KNOBS["viridian_e_spend_heals"]:
            self.rage_heal(spent, st)
        self.ability_hit(tgt, raw, "phys", st, single=True)
        # pulls the knife out: back to his supply, the target can be knifed again
        if tgt.stacks("knife", t):
            tgt.debuff.pop("knife", None)
            self.knives = min(vr.Q_KNIVES, self.knives + 1)
            if self.knives >= vr.Q_KNIVES:
                self.knife_next = None

    def r_raw(self, st):
        r = self.ranks["R"]
        return vr.R_DMG[r - 1] + vr.R_RATIO * st.power

    def cast_R(self, tgt, st):
        r = self.ranks["R"]
        self.used_ability("R", st)
        self.ready["R"] = self.t + bk.ability_cooldown(vr.cd_value(vr.R_CD, r), st)
        self.close_gap()                           # the whale drags it along with him
        self.ability_hit(tgt, self.r_raw(st), "phys", st, single=True)
        tgt.stunned_until = max(tgt.stunned_until, self.t + vr.R_STUN)
        tgt.next_swing = max(tgt.next_swing, self.t + vr.R_STUN)

    def escape_boost(self, st):
        """Gank escape: Surge for its speed (+10-20% 4 s) if ready."""
        if self.ranks["W"] > 0 and self.t >= self.ready["W"] and self.w_window_until < self.t:
            r = self.ranks["W"]
            self.used_ability("W", st)
            self.w_cd_s = bk.ability_cooldown(vr.cd_value(vr.W_CD, r), st)
            self.ready["W"] = self.t + vr.W_WINDOW + self.w_cd_s
            self.w_speed_until, self.w_speed_pct = self.t + vr.W_WINDOW, vr.W_MOVE[r - 1]

    # ------------------------------------------------------------ choices
    def choose_and_act(self, st, r_policy=None, window_end=None):
        t = self.t
        if t < self.cast_lock:
            return False
        foes = self.alive_enemies()
        if not foes:
            return False
        angry = [e for e in foes if e.aggro]
        tgt = min(angry or foes, key=lambda e: e.hp)          # smallest first
        big = tgt if tgt.is_shaper else max(angry or foes, key=lambda e: (e.hp, e.max_hp))
        rk = self.ranks
        aoe_ok = self.tactic == "all_in" or len(foes) == 1 or all(e.aggro for e in foes)
        # tactic one_by_one: no knife into a calm creature (it would wake up)
        k_tgt = self.knife_target(foes if aoe_ok else (angry or [tgt])) if rk["Q"] > 0 else None
        canQ = k_tgt is not None and self.knives > 0 and t >= self.q_lock_until
        canW2 = self.w_recast_ok and t <= self.w_window_until
        canW1 = rk["W"] > 0 and t >= self.ready["W"] and self.w_window_until < t
        canE = rk["E"] > 0 and t >= self.ready["E"]
        if canE:
            kill = self.est_dmg(self.e_raw(st), big, st) >= big.hp
            canE = self.rage >= KNOBS["viridian_e_min_rage"] or kill
        canR = rk["R"] > 0 and t >= self.ready["R"] and tgt.is_shaper
        if not self.can_move():          # rooted: W dashes, R charges
            canW1 = canW2 = canR = False
        can_attack = True
        if self.gap is not None:
            g = self.gap
            canQ = canQ and g <= vr.Q_RANGE
            canE = canE and g <= vr.E_RANGE
            canR = canR and g <= vr.R_RANGE
            can_attack = g <= bk.ATTACK_RANGE
            if g > bk.ATTACK_RANGE:
                # Out of reach: knife from 625, dash in (W, then W again once
                # a basic lands), R charges 1000 as an opener.
                if canQ:
                    self.cast_Q(k_tgt, st)
                    return True
                if canW1:
                    self.cast_W1(st)
                    return True
                if canW2:
                    self.cast_W2(st)
                    return True
                if canR and r_policy == "opener":
                    self.cast_R(tgt, st)
                    return True
                return False
        if canR and r_policy == "opener":
            self.cast_R(tgt, st)
            return True
        if canR and r_policy == "finisher":
            est = self.est_dmg(self.r_raw(st), tgt, st)
            low = tgt.hp <= est or tgt.hp / tgt.max_hp <= 0.25
            late = window_end is not None and t + KNOBS["cast_time_s"] + 0.1 >= window_end
            if low or late:
                self.cast_R(tgt, st)
                return True
        if canQ:
            self.cast_Q(k_tgt, st)
            return True
        if canW2:
            self.cast_W2(st)
            return True
        if canW1:
            self.cast_W1(st)
            return True
        if canE:
            self.cast_E(big, st)
            return True
        if can_attack and t >= self.attack_ready:
            self.basic_attack(tgt, st)
            return True
        return False

    def est_dmg(self, raw, e, st):
        """Rough physical damage after Armor (+ Hunter bonus, + knife amp).
        Only for choices, not for the real hit."""
        d = raw * 100.0 / (100.0 + max(0.0, e.armor - st.pen_flat))
        d *= 1 + e.stacks("knife_amp", self.t) * getattr(e, "knife_amp_pct", 0.0)
        return d * HUNTER_DMG if hunter_on(e) else d

    def fight(self, enemies, max_s=180.0, no_death=False):
        out = super().fight(enemies, max_s=max_s, no_death=no_death)
        self.w_emp_until = min(self.w_emp_until, self.t)   # nothing left to hit
        return out


SHAPER_ENGINES = {"basko": Engine, "petrus": PetrusEngine, "salous": SalousEngine,
                  "freia": FreiaEngine, "desecrator": DesecratorEngine, "viridian": ViridianEngine}


def make_engine(setup, level=1, t=0.0, xp=0.0):
    """The fight engine for setup["shaper"] (default "basko")."""
    name = setup.get("shaper", "basko")
    if name not in SHAPER_ENGINES:
        raise ValueError(f"no kit model for shaper {name!r}; known: {sorted(SHAPER_ENGINES)}")
    return SHAPER_ENGINES[name](setup, level=level, t=t, xp=xp)


# ---------------------------------------------------------------- the clear
FOUNTAIN = (-250.0, -250.0)
SPIRIT_FOUNTAIN = (250.0, 250.0)


def side_camps():
    """The camps on the Mortal (south-west) half: closer to the Mortal
    fountain than to the Spirit one."""
    out = []
    for camp in JUNGLE["camps"]:
        if camp["id"] == "boar" and not KNOBS["include_money_pigs"]:
            continue
        for loc in camp["locations"]:
            p = (loc["x"], loc["y"])
            if math.dist(p, FOUNTAIN) < math.dist(p, SPIRIT_FOUNTAIN):
                out.append({"camp": camp, "place": loc["place_id"], "pos": p,
                            "spawn_s": _mmss(camp["first_spawn"])})
    return out


def _mmss(s):
    m, sec = s.split(":")
    return int(m) * 60 + int(sec)


FOUNTAIN_ID = "fountain-mortal"


def walk_m(a, b):
    """Metres walked between two named places (camp place ids,
    'fountain-mortal', 'lane-top', 'lane-bottom'): around the walls if
    KNOBS["use_terrain_paths"], else in a straight line."""
    import terrain
    key = "terrain" if KNOBS["use_terrain_paths"] else "straight"
    return terrain.table()[key][a][b]


def nearest_lane(place):
    """(lane id, metres) of the lane middle closest to walk to."""
    import terrain
    return min(((ln, walk_m(place, ln)) for ln in terrain.lane_middles()), key=lambda x: x[1])


def shortest_route(camps, start=FOUNTAIN_ID):
    """Exact shortest walk from `start` through every camp once (Held-Karp),
    and on to the nearest lane if the clear ends there."""
    n = len(camps)
    ids = [c["place"] for c in camps]
    INF = float("inf")
    best = {}
    for i in range(n):
        best[(1 << i, i)] = (walk_m(start, ids[i]), None)
    for size in range(2, n + 1):
        for mask in range(1 << n):
            if bin(mask).count("1") != size:
                continue
            for j in range(n):
                if not mask & (1 << j):
                    continue
                prev = mask ^ (1 << j)
                cand = (INF, None)
                for i in range(n):
                    if prev & (1 << i) and (prev, i) in best:
                        d = best[(prev, i)][0] + walk_m(ids[i], ids[j])
                        if d < cand[0]:
                            cand = (d, i)
                best[(mask, j)] = cand
    full = (1 << n) - 1
    tail = (lambda j: nearest_lane(ids[j])[1]) if KNOBS["clear_ends_at_lane"] else (lambda j: 0.0)
    end = min(range(n), key=lambda j: best[(full, j)][0] + tail(j))
    route, mask, j = [], full, end
    while j is not None:
        route.append(j)
        _, i = best[(mask, j)]
        mask ^= 1 << j
        j = i
    route.reverse()
    return [camps[i] for i in route], best[(full, end)][0]


_ROUTE = None


def route():
    global _ROUTE
    if _ROUTE is None:
        _ROUTE = shortest_route(side_camps())
    return _ROUTE


def route_starting_at(place_id):
    """Walk to `place_id` first, then the shortest way through the rest."""
    camps = side_camps()
    first = next(c for c in camps if c["place"] == place_id)
    rest = [c for c in camps if c is not first]
    tail, d = shortest_route(rest, start=first["place"])
    return [first] + tail, d + walk_m(FOUNTAIN_ID, first["place"])


def set_route(r):
    global _ROUTE
    _ROUTE = r


_BY_PLACES = {}


def camps_for(setup):
    """The camps in walking order: setup["route"] (list of place ids) if
    given, else the shortest route from the fountain."""
    places = setup.get("route")
    if not places:
        return route()[0]
    key = tuple(places)
    if key not in _BY_PLACES:
        by_id = {c["place"]: c for c in side_camps()}
        _BY_PLACES[key] = [by_id[p] for p in places]
    return _BY_PLACES[key]


def own_pigs_after(place):
    """His own side's Money Pigs (nearest his fountain; the nearer by walk
    from `place` if there were two), as a route camp."""
    camp = next(c for c in JUNGLE["camps"] if c["id"] == "boar")
    own = [l for l in camp["locations"]
           if math.dist((l["x"], l["y"]), FOUNTAIN) < math.dist((l["x"], l["y"]), SPIRIT_FOUNTAIN)]
    loc = min(own, key=lambda l: walk_m(place, l["place_id"]))
    return {"camp": camp, "place": loc["place_id"], "pos": (loc["x"], loc["y"]),
            "spawn_s": _mmss(camp["first_spawn"])}


def run_clear(setup, start_level=1, start_time=0.0, start_xp=0.0, recall=False, keep_engine=False):
    """Full clear of one side. Returns a dict of results.

    recall=False (used for scoring): Basko never recalls and cannot die;
      Health left may end below 0, which says how much he was short.
    recall=True (the realistic run): before each camp the sim checks on a
      copy whether he would die there; if so he recalls first."""
    eng = make_engine(setup, level=start_level, t=start_time, xp=start_xp)
    camps = camps_for(setup)
    if KNOBS["pigs_after_clear"] and camps and all(c["camp"]["id"] != "boar" for c in camps):
        camps = camps + [own_pigs_after(camps[-1]["place"])]   # Sim 2.0: his own pigs, then back
    pos = FOUNTAIN_ID
    first_engage = None
    log = []
    recalls = 0
    min_hp = eng.hp

    def go_and_fight(e, here, camp):
        t_walk = e.t
        e.walk(walk_m(here, camp["place"]))
        e.leg_walk_s = e.t - t_walk
        if e.t < camp["spawn_s"]:
            e.wait(camp["spawn_s"] - e.t)
        # seconds since he last took damage (Warden needs 10)
        e.quiet_s = e.t - e.last_taken
        enemies = []
        for cr in camp["camp"]["creatures"]:
            for _ in range(cr["count"]):
                enemies.append(make_creature(cr["creature_id"], e.t))
        t0 = e.t
        e.vanq_used = e.vanquish(enemies, camp["camp"].get("type")) > 0
        e.fight_camp_type = camp["camp"].get("type")
        try:
            return t0, e.fight(enemies, no_death=not recall)
        finally:
            e.fight_camp_type = None

    for c in camps:
        if not recall:
            t0, _ = go_and_fight(eng, pos, c)
            pos = c["place"]
            first_engage = t0 if first_engage is None else first_engage
            min_hp = min(min_hp, eng.hp)
            log.append({"camp": c["place"], "start": t0, "end": eng.t, "hp": eng.hp,
                        "level": eng.level, "walk_s": eng.leg_walk_s,
                        "quiet_s": eng.quiet_s, "vanquish": eng.vanq_used})
            continue
        # Would he survive this camp? Try it on a copy first. If not, recall
        # (channel, back at the fountain, heal) and walk out again.
        trial = copy.deepcopy(eng)
        _, ok = go_and_fight(trial, pos, c)
        if not ok and pos != FOUNTAIN_ID:
            eng.wait(KNOBS["recall_channel_s"])
            pos = FOUNTAIN_ID
            eng.wait(KNOBS["fountain_heal_s"])
            eng.hp = eng.stats().max_hp
            recalls += 1
        t0, alive = go_and_fight(eng, pos, c)
        pos = c["place"]
        if first_engage is None:
            first_engage = t0
        log.append({"camp": c["place"], "start": t0, "end": eng.t, "hp": eng.hp,
                    "level": eng.level, "recalls": recalls})
        if not alive:
            return {"died": True, "clear_time": eng.t - first_engage, "hp_left": 0.0,
                    "max_hp": eng._last_max_hp, "level": eng.level, "vim": eng.vim,
                    "end_time": eng.t, "log": log, "kills": eng.kills, "xp": eng.xp,
                    "camps_done": len(log) - 1, "recalls": recalls}
    # Walk on to the nearest lane, ready to gank.
    camps_end = eng.t
    lane, lane_m = nearest_lane(pos)
    if KNOBS["clear_ends_at_lane"]:
        eng.walk(lane_m)
    st = eng.stats()
    return {"died": False, "clear_time": eng.t - first_engage,
            "camps_time": camps_end - first_engage, "to_lane_s": eng.t - camps_end,
            "lane": lane, "lane_m": lane_m,
            "hp_left": eng.hp if not recall else max(0.0, eng.hp),
            "lowest_hp": min_hp, "max_hp": st.max_hp, "level": eng.level, "vim": eng.vim,
            "end_time": eng.t, "log": log, "kills": eng.kills, "xp": eng.xp,
            "camps_done": len(log), "potions_left": eng.potions, "recalls": recalls,
            "buffs": dict(eng.buffs), "rank_end": dict(eng.ranks),
            "ld_healed": eng.ld_healed, "dmg_taken": eng.dmg_taken,
            "dealt_by": dict(eng.dealt_by), "casts": dict(eng.casts),
            **({"engine": eng} if keep_engine else {})}


def realistic_clear(setup, **kw):
    """The clear with recalls allowed, both tactics; keep the one that
    loses least: no death first, then fewer recalls, then faster."""
    out = []
    for tac in ("all_in", "one_by_one"):
        r = run_clear(dict(setup, tactic=tac), recall=True, **kw)
        r["tactic"] = tac
        out.append(r)
    return min(out, key=lambda r: (r["died"], r["recalls"], r["clear_time"]))


# ---------------------------------------------------------------- the gank
def run_melee_burst(setup, level, r_policy="finisher"):
    """The plain combo: Basko already in melee range, the target stands
    still and does not hit back. Only used to show "burst once in range"
    next to the real gank."""
    eng = make_engine(setup, level=level)
    eng.flasks_pending = []        # flasks are for the clear
    tgt = make_target(level)
    eng.enemies = [tgt]
    eng.in_combat = True
    end = eng.t + KNOBS["gank_window_s"]
    # The target never dies, so burst keeps counting past 0 Health and
    # two strong pages can still be told apart.
    tgt.immortal = True
    while eng.t < end - 1e-9:
        eng.step(KNOBS["dt"], r_policy=r_policy, window_end=end)
    return {"damage": eng.dmg_dealt, "target_hp": tgt.max_hp,
            "pct": eng.dmg_dealt / tgt.max_hp, "killed": eng.dmg_dealt >= tgt.max_hp}


def best_melee_burst(setup, level):
    res = [run_melee_burst(setup, level, p) for p in (("finisher", "opener") if level >= 6 else (None,))]
    return max(res, key=lambda r: r["damage"])


def partner_attack(level):
    """The target's lane partner: the roster's average basic attack at
    this level (damage and time between attacks)."""
    rows = gamedata.roster_combat()
    dmg = sum(r["ad"][0] + r["ad"][1] * (level - 1) for r in rows) / len(rows)
    interval = sum(r["interval"] / (1 + r["as_growth_pct"] / 100.0 * (level - 1)) for r in rows) / len(rows)
    return dmg, interval


def target_speeds():
    """The other 34 shapers' movement speeds, as (speed, share of roster)."""
    rows = gamedata.roster_combat()
    counts = {}
    for r in rows:
        counts[r["move"]] = counts.get(r["move"], 0) + 1
    return [(v, n / len(rows)) for v, n in sorted(counts.items())]


def run_gank_classic(setup, level, target_move, r_policy=None):
    """The OLD gank model (KNOBS gank_model = "classic"), kept only to show
    old scores next to new ones. A lane gank, as a chase and then a trade.

    Basko comes out of the grass `gank_reveal_gap_units` from the target,
    walks in at his own speed, and uses each ability once the target is in
    its range (Q/E/R close the gap; W slows). The target runs straight away
    after `gank_reaction_s`. The target's lane partner hits Basko for the
    whole window. Returns damage dealt (share of target Health), Health
    lost (share of Basko's max), and when he first reached the target."""
    eng = make_engine(setup, level=level)
    eng.flasks_pending = []
    tgt = make_target(level)
    tgt.immortal = True            # damage keeps counting past 0 Health
    tgt.move = target_move
    eng.enemies = [tgt]
    start = eng.t
    end = start + KNOBS["gank_window_s"]
    reaction = KNOBS["gank_reaction_s"]
    dt = KNOBS["dt"]
    # He walked here: out of combat for a long time (Outrider on, Warden
    # shield up, Rogue's Sneak Attack ready), no grass in the lane.
    eng.in_combat = False
    eng.out_of_combat_since = start - 60
    eng.last_taken = start - 60
    eng.grass_share = 0.0
    eng.gap = float(KNOBS["gank_reveal_gap_units"])
    near = KNOBS["gank_enemies_near"]
    eng.enemy_shapers_near = near
    p_dmg, p_int = partner_attack(level)
    phys_k, magic_k = enemy_damage_split()     # Sim 2.0: enemy damage mix (knobs)
    partner = Enemy("Lane partner", 1e9, 0, 0, attack=p_dmg * phys_k, interval=p_int, is_shaper=True)
    partner.next_swing = start + reaction
    magic_dps = magic_k * p_dmg / p_int
    eng.tick(0.0, eng.stats())     # Warden's shield appears
    hp0 = eng.hp
    contact = None
    while eng.t < end - 1e-9:
        eng.step(dt, r_policy=r_policy, window_end=end)
        t = eng.t
        if contact is None and eng.gap <= bk.ATTACK_RANGE:     # reached him (walk or dash)
            contact = t - start
        if not eng.in_combat and (eng.last_dealt >= start or eng.last_taken >= start):
            eng.in_combat = True   # Outrider's bonus ends here
        st = eng.stats()
        # the target runs (not while stunned); W's chain slows it 25%
        if t - start >= reaction and max(tgt.stunned_until, tgt.rooted_until) <= t:
            chained = eng.w_until >= t and tgt in eng.w_links
            speed = tgt.move * (1 - (bk.W_SLOW if chained else 0.0))
            if tgt.slow_until > t:         # another slow (Salous's R)
                speed *= 1 - tgt.slow_pct
            speed = max(0.0, speed - eng.relentless(t))
            eng.gap += speed * dt
        # Basko walks after it when he is not casting
        if eng.gap > bk.ATTACK_RANGE and t >= eng.cast_lock:
            eng.gap = max(bk.ATTACK_RANGE, eng.gap - (st.move + eng.relentless(t)) * dt)
        if eng.gap > bk.W_BREAK and eng.w_links:
            eng.w_links = []       # the chain breaks
        if contact is None and eng.gap <= bk.ATTACK_RANGE:
            contact = t - start
        # the lane partner hits back (when more than one enemy is near)
        if near >= 2 and t - start >= reaction:
            if t >= partner.next_swing:
                eng.take_hit(partner, st)
                partner.next_swing = t + p_int
            eng.take_magic(magic_dps * dt * (near - 1), st)
    mx = eng.stats().max_hp
    lost = max(0.0, hp0 - eng.hp)
    pct = eng.dmg_dealt / tgt.max_hp
    return {"damage": eng.dmg_dealt, "target_hp": tgt.max_hp, "pct": pct,
            "lost": lost, "lost_pct": lost / mx,
            "net": pct - KNOBS["gank_hp_weight"] * lost / mx,
            "contact_s": contact if contact is not None else KNOBS["gank_window_s"],
            "killed": eng.shaper_kills > 0}


def best_gank_classic(setup, level):
    """OLD model: the gank against every target speed in the roster (weighted by how
    many shapers have it). At level 6+ R is tried as opener and finisher
    for each, keeping the better trade. Returns the roster averages."""
    out = {"pct": 0.0, "lost_pct": 0.0, "net": 0.0, "contact_s": 0.0, "kill_share": 0.0,
           "by_speed": []}
    policies = ("finisher", "opener") if level >= 6 else (None,)
    for v, share in target_speeds():
        r = max((run_gank_classic(setup, level, v, p) for p in policies), key=lambda r: r["net"])
        out["by_speed"].append({"speed": v, "share": share, "pct": r["pct"], "lost_pct": r["lost_pct"],
                                "net": r["net"], "contact_s": r["contact_s"], "killed": r["killed"]})
        out["pct"] += share * r["pct"]
        out["lost_pct"] += share * r["lost_pct"]
        out["net"] += share * r["net"]
        out["contact_s"] += share * r["contact_s"]
        out["kill_share"] += share * (1.0 if r["killed"] else 0.0)
    return out


# ------------------------------------------------- the gank, approach model
# KNOBS["gank_model"] = "approach" (the default since 2026-12-19). A gank is:
#   1. APPROACH - walk from the route's last camp to the nearest lane's
#      brush (terrain path), wait there a moment. Move speed counts here
#      (Outrider after 5 s out of combat, Adventurer in the grass share).
#   2. SPOTTED? - the last stretch of the walk can be seen from the lane.
#      Longer in sight = more likely the laner backs off. Kept as an
#      expected value (a share of ganks), so results never depend on dice.
#   3. CHASE - out of the brush, the target runs for its tower; it is safe
#      once inside the tower's range (no dives). Damage dealt by then
#      counts; a kill ends the chase early and is worth a bonus.
#   4. ESCAPE - back into the brush while the lane partner chases and hits.
#   5. TEMPO - a faster jungler fits more gank trips into the same minutes.
# Knobs: gank_* / partner_range_units in knobs.py.

UNITS_PER_M = 34.0


def lane_and_tower(setup):
    """Where the gank happens: the lane nearest the route's last camp, the
    walk there (metres), and how far the target runs to be safe (units):
    lane middle -> enemy (Spirit) outer Binding of that lane, minus the
    tower's range, minus how far toward it the laner already stands."""
    import terrain
    last = camps_for(setup)[-1]["place"]
    lane, metres = nearest_lane(last)
    mid = terrain.table()["points"][lane]
    side = lane.split("-", 1)[1]                      # "top" or "bottom"
    tower = next(b for b in gamedata.map_data()["map"]["bindings_positions"]
                 if b["team"] == "Spirit" and b["lane"] == side and b["tier"] == "outer")
    to_tower = math.dist(mid, (tower["x"], tower["y"])) * UNITS_PER_M
    flee = (to_tower - KNOBS["gank_laner_from_middle_m"] * UNITS_PER_M
            - KNOBS["gank_tower_range_units"])
    return {"lane": lane, "walk_m": metres, "last_camp": last, "flee_units": max(0.0, flee)}


def gank_approach(setup, level):
    """Step 1 + 2: the walk from the last camp to the lane brush.

    He has just finished the camp, so Outrider is off for the first 5 s
    (knob outrider_refresh_s) and his last hit taken was at the start of
    the walk (Warden counts from there). Returns the walk time, the seconds
    he was in sight (the last `gank_exposed_m` metres, minus the grass
    share: in tall grass he is hidden) and the chance he was seen."""
    geo = lane_and_tower(setup)
    eng = make_engine(setup, level=level)
    eng.flasks_pending = []
    eng.in_combat = False
    eng.out_of_combat_since = eng.t
    eng.last_taken = eng.t
    near_m = min(geo["walk_m"], KNOBS["gank_exposed_m"])
    eng.walk(geo["walk_m"] - near_m)
    t_near = eng.t
    eng.walk(near_m)
    exposed_s = (eng.t - t_near) * (1 - eng.grass_share)
    p_seen = 1 - math.exp(-KNOBS["gank_spot_rate_per_s"] * exposed_s)
    return dict(geo, walk_s=eng.t, exposed_s=exposed_s, p_seen=p_seen)


def partner_move():
    """The lane partner's speed: the roster average."""
    return sum(v * share for v, share in target_speeds())


def start_hp(start_health, max_hp):
    """Health at the start of a gank: start_health None = full; a number =
    that share of his max Health (0.4 = 40%), capped at full."""
    if start_health is None:
        return None
    if start_health <= 0:
        raise ValueError("start_health must be above 0 (a share of max Health, 0.4 = 40%)")
    return min(1.0, start_health) * max_hp


def run_gank(setup, level, target_move, r_policy=None, approach=None, enemy=None, start_health=None):
    """One gank against a target of speed `target_move`.

    enemy (Sim 2.0 e1): a name from enemy_kits.KITS (e.g. "Vex") = a gank
    against that shaper's real kit (enemy_kits.run_kit_gank; target_move is
    then its own speed). None = the old "Average shaper" below, unchanged.

    gank_model "classic": the old 5 s window (run_gank_classic).
    gank_model "approach": steps 3 + 4 above (the walk, step 1, comes in
    as `approach`; best_gank does it once per level).
    Returns damage dealt (share of the target's Health, capped at 100%),
    Health lost in chase + escape (share of his max), whether the target
    died, and the value of this gank if it was not spotted (`net`).
    start_health: None = full Health (as always); 0.4 = he starts at 40%."""
    if enemy is not None:
        import enemy_kits
        return enemy_kits.run_kit_gank(setup, level, enemy, r_policy, approach=approach,
                                       start_health=start_health)
    if KNOBS["gank_model"] == "classic":
        return run_gank_classic(setup, level, target_move, r_policy)
    ap = approach or gank_approach(setup, level)
    eng = make_engine(setup, level=level)
    eng.flasks_pending = []
    tgt = make_target(level)
    tgt.immortal = True            # we watch its Health ourselves (kill = Health <= 0)
    tgt.move = target_move
    eng.enemies = [tgt]
    start = eng.t
    reaction = KNOBS["gank_reaction_s"]
    dt = KNOBS["dt"]
    # Walked here, then waited in the brush: this many quiet seconds decide
    # whether Outrider (5 s) and Warden's shield (10 s) are on. No grass in
    # the lane itself.
    quiet = ap["walk_s"] + KNOBS["gank_brush_wait_s"]
    eng.in_combat = False
    eng.out_of_combat_since = start - quiet
    eng.last_taken = start - quiet
    eng.grass_share = 0.0
    reveal = float(KNOBS["gank_reveal_gap_units"])
    eng.gap = reveal
    near = KNOBS["gank_enemies_near"]
    eng.enemy_shapers_near = near
    p_dmg, p_int = partner_attack(level)
    phys_k, magic_k = enemy_damage_split()     # Sim 2.0: enemy damage mix (knobs)
    partner = Enemy("Lane partner", 1e9, 0, 0, attack=p_dmg * phys_k, interval=p_int, is_shaper=True)
    partner.next_swing = start + reaction
    magic_dps = magic_k * p_dmg / p_int
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.tick(0.0, st)              # Warden's shield appears (if 10 s quiet)
    if start_health is not None:
        eng.hp = start_hp(start_health, st.max_hp)
    hp0 = eng.hp
    flee = ap["flee_units"]
    run = 0.0                      # how far the target has run toward its tower
    end = start + KNOBS["gank_max_s"]
    contact = None
    outcome = "time"
    # ---- 3. CHASE: until the target is dead, safe at its tower, or time is up
    while eng.t < end - 1e-9:
        t = eng.t
        # When will it reach the tower at its current pace? R's "finisher"
        # rule fires just before that (it used to fire at the fixed 5 s).
        pace = max(1.0, tgt.move)
        safe_at = min(end, t + max(0.0, flee - run) / pace + max(0.0, start + reaction - t))
        eng.step(dt, r_policy=r_policy, window_end=safe_at)
        t = eng.t
        if contact is None and eng.gap <= bk.ATTACK_RANGE:     # reached him (walk or dash)
            contact = t - start
        if not eng.in_combat and (eng.last_dealt >= start or eng.last_taken >= start):
            eng.in_combat = True   # Outrider's bonus ends here
        st = eng.stats()
        # the target runs (not while stunned); W's chain slows it 25%
        if t - start >= reaction and max(tgt.stunned_until, tgt.rooted_until) <= t:
            chained = eng.w_until >= t and tgt in eng.w_links
            speed = tgt.move * (1 - (bk.W_SLOW if chained else 0.0))
            if tgt.slow_until > t:         # another slow (Salous's R)
                speed *= 1 - tgt.slow_pct
            speed = max(0.0, speed - eng.relentless(t))
            eng.gap += speed * dt
            run += speed * dt
        # he runs after it when he is not casting (his speed: Outrider,
        # Salous's passive, Petrus's spin, Scavenger all count here)
        if eng.gap > bk.ATTACK_RANGE and t >= eng.cast_lock:
            eng.gap = max(bk.ATTACK_RANGE, eng.gap - (st.move + eng.relentless(t)) * dt)
        if eng.gap > bk.W_BREAK and eng.w_links:
            eng.w_links = []       # the chain breaks
        if contact is None and eng.gap <= bk.ATTACK_RANGE:
            contact = t - start
        # the lane partner hits back (when more than one enemy is near)
        if near >= 2 and t - start >= reaction:
            if t >= partner.next_swing:
                eng.take_hit(partner, st)
                partner.next_swing = t + p_int
            eng.take_magic(magic_dps * dt * (near - 1), st)
        if tgt.hp <= 0:
            outcome = "kill"
            break
        if run >= flee:
            outcome = "safe"
            break
    chase_s = eng.t - start
    dealt = min(1.0, eng.dmg_dealt / tgt.max_hp)
    killed = outcome == "kill"
    hp_after_chase = eng.hp
    # 4. ESCAPE: sideways off the lane to the jungle edge, then into the brush
    esc = escape(eng, KNOBS["gank_escape_to_fog_units"] + KNOBS["gank_brush_depth_units"],
                 partner, p_int, magic_dps, near - 1)
    mx = eng.stats().max_hp
    lost = max(0.0, hp0 - eng.hp)
    lost_pct = lost / mx
    value = dealt + KNOBS["gank_kill_bonus"] * (1.0 if killed else 0.0) - KNOBS["gank_hp_weight"] * lost_pct
    return {"damage": eng.dmg_dealt, "target_hp": tgt.max_hp, "pct": dealt,
            "lost": lost, "lost_pct": lost_pct,
            "chase_lost_pct": max(0.0, hp0 - hp_after_chase) / mx,
            "escape_lost_pct": max(0.0, hp_after_chase - eng.hp) / mx,
            "net": value, "killed": killed, "outcome": outcome,
            "contact_s": contact if contact is not None else chase_s,
            "chase_s": chase_s, "escape_s": esc["escape_s"], "escaped": esc["escaped"],
            "run_units": run}


def escape(eng, distance, partner, p_int, magic_dps, partners):
    """Step 4: walk `distance` units back into the brush while the lane
    partner chases at the roster's average speed and hits him whenever it
    is within `partner_range_units`. He starts next to it (it was hitting
    him in the chase). Kit speed-ups are used first (Petrus's spin,
    Salous's W: Engine.escape_boost). The last `gank_brush_depth_units`
    are tall grass (Adventurer +8%); in there he is out of sight and safe.
    Outrider comes back after 5 s without dealing or taking damage."""
    dt = KNOBS["dt"]
    rng = KNOBS["partner_range_units"]
    brush = KNOBS["gank_brush_depth_units"]
    v_p = partner_move()
    eng.enemies = []               # the target is dead or under its tower
    eng.gap = None
    eng.enemy_shapers_near = max(0, partners)   # Brawler: only the partner now
    eng.in_combat = True
    st = eng.stats()
    eng._last_max_hp = st.max_hp
    eng.escape_boost(st)
    t0 = eng.t
    left = distance
    p_gap = 0.0                    # how far the partner is behind him
    p_still_until = -1.0           # the partner stands still while it swings
    while left > 1e-9 and eng.t - t0 < KNOBS["gank_escape_max_s"] - 1e-9:
        t = eng.t
        eng.grass_share = 1.0 if left <= brush else 0.0
        quiet_since = max(eng.last_dealt, eng.last_taken)
        eng.in_combat = t - quiet_since < KNOBS["outrider_refresh_s"]
        eng.out_of_combat_since = quiet_since
        st = eng.stats()
        eng._last_max_hp = st.max_hp
        eng.tick(dt, st)
        moved = (st.move + eng.relentless(t)) * dt if t >= eng.cast_lock else 0.0
        left -= moved
        # the partner keeps up if it is as fast (except while it swings);
        # it never gets ahead of him
        p_moved = v_p * dt if t >= p_still_until else 0.0
        p_gap = max(0.0, p_gap + moved - p_moved)
        if partners >= 1 and p_gap <= rng:
            if t >= partner.next_swing:
                eng.take_hit(partner, st)
                partner.next_swing = t + p_int
                p_still_until = t + KNOBS["partner_attack_windup_s"]
            eng.take_magic(magic_dps * dt * partners, st)
        eng.t += dt
    return {"escape_s": eng.t - t0, "escaped": left <= 1e-9}


def best_gank(setup, level, enemy=None):
    """The gank against every target speed in the roster (weighted by how
    many shapers have it); at level 6+ R as opener and as finisher, the
    better kept. Approach model: adds the walk (once per level), the chance
    of being seen, the expected value per gank (`ev`), and the length of a
    whole gank trip (`cycle_s`, for tempo).

    enemy (Sim 2.0 e1): a name from enemy_kits.KITS = the same numbers
    against that shaper's real kit at its own speed (enemy_kits.best_gank_vs).
    None = the old roster-average target, unchanged."""
    if enemy is not None:
        import enemy_kits
        return enemy_kits.best_gank_vs(setup, level, enemy)
    if KNOBS["gank_model"] == "classic":
        return best_gank_classic(setup, level)
    ap = gank_approach(setup, level)
    keys = ("pct", "lost_pct", "chase_lost_pct", "escape_lost_pct", "net", "contact_s",
            "chase_s", "escape_s")
    out = {k: 0.0 for k in keys}
    out.update(kill_share=0.0, escaped_share=0.0, by_speed=[])
    policies = ("finisher", "opener") if level >= 6 else (None,)
    for v, share in target_speeds():
        r = max((run_gank(setup, level, v, p, approach=ap) for p in policies), key=lambda r: r["net"])
        out["by_speed"].append(dict({k: r[k] for k in keys}, speed=v, share=share,
                                    killed=r["killed"], outcome=r["outcome"]))
        for k in keys:
            out[k] += share * r[k]
        out["kill_share"] += share * (1.0 if r["killed"] else 0.0)
        out["escaped_share"] += share * (1.0 if r["escaped"] else 0.0)
    p = ap["p_seen"]
    # Expected value of one gank: seen -> the laner backs off (gank_seen_value);
    # not seen -> the fight above.
    out["p_seen"] = p
    out["ev"] = (1 - p) * out["net"] + p * KNOBS["gank_seen_value"]
    out["ev_dealt"] = (1 - p) * out["pct"]
    out["approach_s"] = ap["walk_s"]
    out["exposed_s"] = ap["exposed_s"]
    # One trip: walk there, wait, chase, escape, walk back (taken as long as
    # the walk there), plus the farming between ganks.
    out["cycle_s"] = (2 * ap["walk_s"] + KNOBS["gank_brush_wait_s"] + out["chase_s"]
                      + out["escape_s"] + KNOBS["gank_cycle_farm_s"])
    return out
