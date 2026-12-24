"""
Sim 2.0 step (e1b): kits for the shapers the enemy pools add
(data/enemy_pools.json; notes/sim2/STEP_E1B.md).

Each kit is a table (SPEC) read by one class, GenericKit: per ability its
range, cooldown, damage, crowd control, dash or sprint, shield. A few
passives that matter in a gank have their own small hooks. Numbers come
from data/shapers_*.json and the game scripts (.scratch/dg_scripts/
data.json); the script name and value sit next to each number. Where the
two disagree the script wins and the comment says so. Script distances are
metres; units = metres x 34.

Only what matters in a lane gank (1 enemy + its lane partner vs our
jungler) is modelled; the rest is listed in NOT_MODELLED.

Ability roles (how the behaviour rules use them):
  CC        cast on our jungler when in range (slows, stuns, roots ...)
  DAMAGE    cast on our jungler when in range (and, for presets, when
            the enemy has decided to fight)
  ESCAPE    a dash / blink / sprint / flight used to get away
  SHIELD    used on itself when low
  ALLY      a shield or heal it puts on its lane partner (the partner
            uses it on the gank target: "peel")
"""
import enemy_kits as ek
from enemy_kits import U, cd_at
from knobs import KNOBS


def _r(v, rank):
    """Value at `rank` from a per-rank list (or one number)."""
    if isinstance(v, (list, tuple)):
        return v[min(max(rank, 1), len(v)) - 1]
    return v


class _Dot:
    """A scheduled tick of damage (marked so a preset run can see it)."""
    is_dot = True

    def __init__(self, fn):
        self.fn = fn

    def __call__(self):
        self.fn()


class GenericKit(ek.KitEnemy):
    """A kit read from SPEC. SPEC[slot] keys (all optional):
      role       "cc" | "damage" | "escape" | "shield" | "ally"
      range      cast range (units)
      cd         cooldown (per rank list or one number)
      skillshot  True = may miss (enemy_skillshots_land / preset accuracy)
      lock       seconds it stands still casting (default enemy_cast_time_s)
      hits       [{"at": s, "mult": x, "slow": [pct per rank], "slow_s": s,
                   "decays": bool}]  damage hits on him (dmg x mult)
      dmg, ratio, type ("phys" | "magic")
      dot        {"per_tick": [..], "ratio": r, "ticks": n, "every": s, "at": s0}
      zone       {"r": units, "s": seconds, "slow": [..]}  ground zone on him;
                 with "per_tick": damage while he stands in it
      aura       {"r": units, "per_tick": [..], "ratio": r, "ticks": n, "every": s}
                 centred on the caster (damage while he is within r)
      stun / kind, root, silence (seconds), slow / slow_s / decays
      escape     {"kind": "dash"|"blink"|"sprint"|"fly"|"hop", "dist", "speed",
                  "windup" (s standing still before it moves), "pct", "s",
                  "decays", "cleanse"}
      channel    True = its hits / ticks stop when the caster dies
      shield     {"hp": [..], "ratio": r, "s": s}   on itself
      ally       {"shield": [..], "ratio": r, "s": s, "heal": [..]}  on the partner
      hp_cost    Health it pays to cast (Fenmore, Viyana)
    """
    SPEC = {}
    NOT_MODELLED = ()
    SOURCES = ()

    def __init__(self, level, items=None):
        super().__init__(level, items)
        self.gone = False                 # Mina in her host: out of reach
        self.bonus_power_until, self.bonus_power = -1.0, 0.0
        self.as_bonus = 0.0               # attack speed share (Faris Q, Nissa W passive)
        self.base_interval = self.interval
        self.ally = None                  # the gank target, when this kit is the partner
        self.slots_by_role = {}
        for s, sp in self.SPEC.items():
            self.slots_by_role.setdefault(sp.get("role"), []).append(s)
        self.after_kit()

    # class-level role lists (the e1 rule reads CC / DAMAGE / HAS_DASH)
    @classmethod
    def roles(cls, role):
        return tuple(s for s in ("Q", "W", "E", "R") if cls.SPEC.get(s, {}).get("role") == role)

    def after_kit(self):
        """Kit changes at creation (passives that are always on)."""

    def set_attack_speed(self, share):
        self.as_bonus = share
        self.interval = self.base_interval / (1 + share)

    def range_of(self, slot):
        return float(self.SPEC.get(slot, {}).get("range", 0.0))

    def power_now(self, t):
        p = super().power_now(t)
        if self.bonus_power_until > t:
            p += self.bonus_power
        return p

    # ---- escape
    def escape_slot(self):
        for s in ("Q", "W", "E", "R"):
            if self.SPEC.get(s, {}).get("role") == "escape":
                return s
        return None

    def dash_ready(self, t):
        s = self.escape_slot()
        if s is None or not self.has(s, t):
            return False
        kind = self.SPEC[s]["escape"]["kind"]
        if kind == "hop":       # needs a lane partner close by to hop onto
            return self.ally_near
        return True

    ally_near = False

    def dash(self, f):
        t = f.t
        s = self.escape_slot()
        sp = self.SPEC[s]
        e = sp["escape"]
        r = self.rank(s)
        self.ready[s] = t + cd_at(sp["cd"], r)
        self.dash_used_at = t
        self.casts.append((round(t, 3), f"{s} {e['kind']}"))
        if sp.get("hp_cost"):
            self.hp = max(1.0, self.hp - _r(sp["hp_cost"], r))
        if e.get("cleanse"):            # Fenmore W: our slows and roots on it end
            self.slow_until = min(self.slow_until, t)
            self.rooted_until = min(self.rooted_until, t)
        if e.get("power"):
            self.bonus_power, self.bonus_power_until = _r(e["power"], r), t + e["s"]
        kind = e["kind"]
        if kind in ("dash", "blink", "fly"):
            dist = float(e["dist"])
            speed = float(e.get("speed") or dist / 0.1)     # a blink lands in 0.1 s
            wind = float(e.get("windup", 0.0))
            self.dash_speed = speed
            self.dash_start = t + wind
            self.dash_until = t + wind + dist / speed
            self.lock_until = self.dash_until
        elif kind == "sprint":
            self.sprint_pct = _r(e["pct"], r)
            self.sprint_until = t + e["s"]
            self.sprint_len = e["s"] if e.get("decays") else None
            self.lock_until = t + KNOBS["enemy_cast_time_s"]
        elif kind == "hop":
            self.gone = True             # rides its partner: we can't reach it any more
            self.lock_until = t + KNOBS["enemy_cast_time_s"]
        self.on_cast(f, s)

    # ---- self-shield
    def shield(self, f):
        t = f.t
        for s in self.slots_by_role.get("shield", []):
            if not self.has(s, t):
                continue
            sp = self.SPEC[s]
            r = self.rank(s)
            self.cast(s, cd_at(sp["cd"], r), t)
            self.add_shield(f, sp["shield"], r)
            self.on_cast(f, s)
            return True
        return False

    def add_shield(self, f, sh, r, who=None):
        """Bonus Health for sh["s"] seconds (as Zeri's R): damage takes it
        first; what is left when it ends goes away."""
        who = who or self
        amt = 0.0
        if "hp" in sh:
            amt += _r(sh["hp"], r) + sh.get("ratio", 0.0) * self.power_now(f.t)
        if amt > 0:
            who.hp += amt
            who.max_hp += amt

            def expire():
                who.max_hp -= amt
                who.hp = min(who.hp, who.max_hp)
            f.at(sh["s"], expire)
        if sh.get("armor"):
            a = _r(sh["armor"], r)
            who.armor += a
            mr = _r(sh.get("mr", 0), r)
            who.mr += mr

            def unarmor():
                who.armor -= a
                who.mr -= mr
            f.at(sh.get("armor_s", sh["s"]), unarmor)
        return amt

    # ---- peel: shields / heals on the lane partner (the gank target)
    def help_ally(self, f, ally):
        t = f.t
        for s in self.slots_by_role.get("ally", []):
            if not self.has(s, t):
                continue
            sp = self.SPEC[s]
            if f.ally_gap() > self.range_of(s):
                continue
            r = self.rank(s)
            self.cast(s, cd_at(sp["cd"], r), t)
            a = sp["ally"]
            if a.get("shield"):
                self.add_shield(f, {"hp": a["shield"], "ratio": a.get("ratio", 0.0), "s": a["s"],
                                    "armor": a.get("armor"), "mr": a.get("mr", 0)}, r, who=ally)
            if a.get("heal"):
                ally.hp = min(ally.max_hp, ally.hp + _r(a["heal"], r) + a.get("heal_ratio", 0.0) * self.power_now(t))
            self.casts.append((round(t, 3), f"{s} on ally"))
            return s
        return None

    # ---- casting on our jungler
    def use(self, slot, f):
        sp = self.SPEC.get(slot)
        if not sp or sp.get("role") not in ("cc", "damage"):
            return False
        t, r, P = f.t, self.rank(slot), self.power_now(f.t)
        self.cast(slot, cd_at(sp["cd"], r), t)
        if sp.get("lock"):
            self.lock_until = t + sp["lock"]
        if sp.get("hp_cost"):
            self.hp = max(1.0, self.hp - _r(sp["hp_cost"], r))
        self.on_cast(f, slot)
        if sp.get("skillshot") and not self.landed(f):
            return True
        self.apply(f, slot, sp, r, P)
        return True

    def apply(self, f, slot, sp, r, P):
        kind = sp.get("type", "phys")
        base = _r(sp.get("dmg", 0), r) + sp.get("ratio", 0.0) * P if sp.get("dmg") is not None else 0.0
        delay = sp.get("delay", 0.0)

        def land():
            hits = sp["hits"] if "hits" in sp else ([{"at": 0.0, "mult": 1.0}] if base else [])
            for h in hits:
                def hit(h=h):
                    if sp.get("channel") and not self.up():
                        return            # a channel ends when the caster dies
                    self.deal(f, base * h.get("mult", 1.0), kind)
                    if h.get("slow"):
                        f.slow(_r(h["slow"], r), h["slow_s"], decays=h.get("decays", False))
                    self.on_hit(f, slot)
                if h.get("at", 0.0) > 0:
                    f.at(h["at"], hit)
                else:
                    hit()
            if sp.get("slow"):
                f.slow(_r(sp["slow"], r), sp["slow_s"], decays=sp.get("decays", False))
            if sp.get("stun"):
                f.stun(self.stun_s(sp, r, P), sp.get("kind", "stun"))
            if sp.get("root"):
                f.root(sp["root"])
            if sp.get("silence"):
                f.silence(sp["silence"])
            if sp.get("dot"):
                d = sp["dot"]
                per = _r(d["per_tick"], r) + d.get("ratio", 0.0) * P
                for k in range(d["ticks"]):
                    def tick(per=per):
                        if sp.get("channel") and not self.up():
                            return            # a channel ends when the caster dies
                        self.deal(f, per, kind)
                    f.at(d.get("at", 0.0) + d["every"] * (k + 1), _Dot(tick))
            if sp.get("zone"):
                z = sp["zone"]
                slow = _r(z.get("slow", 0.0), r) if z.get("slow") else 0.0
                f.zone(z["r"], z["s"], slow=slow, src=f"{self.NAME} {slot}")
                zd = f.zones[-1]
                if z.get("per_tick"):
                    per = _r(z["per_tick"], r) + z.get("ratio", 0.0) * P
                    for k in range(z["ticks"]):
                        def tick(per=per, zd=zd):
                            if f._in_zone(zd):
                                self.deal(f, per, kind)
                        f.at(z["every"] * (k + 1), _Dot(tick))
            if sp.get("aura"):
                a = sp["aura"]
                per = _r(a["per_tick"], r) + a.get("ratio", 0.0) * P
                for k in range(a["ticks"]):
                    def tick(per=per):
                        if self.alive and self.hp > 0 and f.gap() <= a["r"]:
                            self.deal(f, per, kind)
                    f.at(a["every"] * (k + 1), _Dot(tick))
            self.after_land(f, slot, sp, r, P)

        if delay > 0:
            f.at(delay, land)
        else:
            land()

    def stun_s(self, sp, r, P):
        return _r(sp["stun"], r)

    def up(self):
        """Alive (a channel or a heal on itself stops when it is not)."""
        return self.alive and self.hp > 0

    def after_land(self, f, slot, sp, r, P):
        """Extra effects of a hit (custom kits)."""

    def on_cast(self, f, slot):
        """Every cast (Varion's E passive counts these)."""

    def on_hit(self, f, slot):
        """Every damage hit of an ability (Mikella's passive counts these)."""


# ====================================================================== carries
class Nissa(GenericKit):
    """Ranged carry, physical (PC_HighHuntress). Q targeted, E slow zone,
    W sprint (escape), R out-and-back boomerang."""
    NAME = "Nissa"
    HAS_DASH = True
    DASH_SLOT = "W"
    SPEC = {
        # ability_HighHuntress_Q_DoubleBlade: range 16.18 m = 550, damage 60..200, damageCoefficient 0.6,
        # cooldown 10..6, timeToHit 0.15; targeted projectile (lands). The split hits others behind him:
        # none in a 1v1.
        "Q": {"role": "damage", "range": 16.18 * U, "cd": [10, 9, 8, 7, 6],
              "dmg": [60, 95, 130, 165, 200], "ratio": 0.6, "type": "phys", "delay": 0.15},
        # ability_HighHuntress_E_AoEBlade: range 19.86 m = 675, radius 4 m = 136, 8 ticks every 0.5 s of
        # damagePerTick 10..40 (= 80..320 total, shaper file) + damageCoefficient 0.15 a tick (= 120%);
        # modifier_HighHuntress_E_Slow speedAdjustment 0.30..0.50 while he is in it; 4 s; cd 14..10;
        # timeToHit 0.1.
        "E": {"role": "cc", "range": 19.86 * U, "cd": [14, 13, 12, 11, 10], "skillshot": True, "type": "phys",
              "delay": 0.1,
              "zone": {"r": 4.0 * U, "s": 4.0, "slow": [0.30, 0.35, 0.40, 0.45, 0.50],
                       "per_tick": [10, 17.5, 25, 32.5, 40], "ratio": 0.15, "ticks": 8, "every": 0.5}},
        # ability_HighHuntress_W_Steroid: moveSpeedIncrease 0.6, "decaying quickly over 3 seconds"
        # (shaper file); cooldown 12.
        "W": {"role": "escape", "cd": 12, "escape": {"kind": "sprint", "pct": 0.6, "s": 3.0, "decays": True}},
        # ability_HighHuntress_R_GiantBoomerang: length 55.89 m = 1900, damage 125/225/325 out and
        # returnDamage 125/225/325 back, damageCoefficient 0.65, cooldown 100/90/80, timeToHit 0.2.
        # Return hit taken 1.0 s later (speed 38 m/s; UNSURE: he must still be on its line).
        "R": {"role": "damage", "range": 1900.0, "cd": [100, 90, 80], "skillshot": True, "type": "phys",
              "dmg": [125, 225, 325], "ratio": 0.65, "delay": 0.2,
              "hits": [{"at": 0.0, "mult": 1.0}, {"at": 1.0, "mult": 1.0}]},
    }
    NOT_MODELLED = ("W's 35% slow resistance", "Tal'ah the pet's bush vision (counted as lane vision in the presets)",
                    "Focus (Q 40 + W 20 + E 30 = 90 of her 100: never short in one gank)")

    def after_kit(self):
        # W passive: script attackSpeedIncrease 15..35 (the shaper file calls it bonus Haste; script wins)
        r = self.ranks["W"]
        if r > 0:
            self.set_attack_speed([0.15, 0.20, 0.25, 0.30, 0.35][r - 1])


Nissa.CC, Nissa.DAMAGE = Nissa.roles("cc"), Nissa.roles("damage")


class Mikella(GenericKit):
    """Ranged carry, physical (PC_MerchantPrincess). Q coin out and back
    (slows twice), W empowers 3 basics, E dash + coins, R channelled
    barrage. Passive: every 4th hit adds damage."""
    NAME = "Mikella"
    HAS_DASH = True
    DASH_SLOT = "E"
    SPEC = {
        # ability_MerchantPrincess_Q_Return: length 24.27 m = 825, damage 50..170, damageCoefficient 0.4,
        # cd 10..8. Out and back, full damage each way on one target (drop resets on the return).
        # modifier_MerchantPrincess_Q_Slow 0.15..0.25 then _Q_Slow_RankTwo 0.30..0.50, 2 s each.
        # timeToHit 0.2. Return hit 0.8 s later (projectileSpeed 15, accel 50: UNSURE).
        "Q": {"role": "cc", "range": 24.27 * U, "cd": [10, 9.5, 9, 8.5, 8], "skillshot": True, "type": "phys",
              "dmg": [50, 80, 110, 140, 170], "ratio": 0.4, "delay": 0.2,
              "hits": [{"at": 0.0, "mult": 1.0, "slow": [0.15, 0.175, 0.20, 0.225, 0.25], "slow_s": 2.0},
                       {"at": 0.8, "mult": 1.0, "slow": [0.30, 0.35, 0.40, 0.45, 0.50], "slow_s": 2.0}]},
        # ability_MerchantPrincess_E_Spin: length 11.77 m = 400 at chargeSpeed 50 m/s (dash), 3 coins of
        # 40..140 + 0.25 Power, the 2nd and 3rd at modReduction 0.5 (= 2x one coin on him) if he is within
        # shotRadius 16 m = 544 after the dash. cd 14..10.
        "E": {"role": "escape", "cd": [14, 13, 12, 11, 10],
              "escape": {"kind": "dash", "dist": 11.77 * U, "speed": 50.0 * U}},
        # ability_MerchantPrincess_R_Barrage: range 55.89 m = 1900, timeToCast 1 s, 6 shots 0.15 s apart of
        # damage 45/80/115 + damageCoefficient 0.1833 (= 270/480/690 + 110%, shaper file). Targeted.
        # timetorelease 2: she stands 2 s; a channel (no shots once she is dead).
        "R": {"role": "damage", "range": 1900.0, "cd": [140, 120, 100], "type": "phys", "lock": 2.0,
              "channel": True,
              "dmg": [45, 80, 115], "ratio": 0.183333,
              "hits": [{"at": 1.0 + 0.15 * k, "mult": 1.0} for k in range(6)]},
    }
    NOT_MODELLED = ("Q's damage drop on other targets", "R blocked by other shapers")
    W_MULT = (1.2, 1.4, 1.6)          # ability_MerchantPrincess_Basic copper/silver/gold coefficients
    W_CD = [16, 14.5, 13, 11.5, 10]   # ability_MerchantPrincess_W_TriShot cooldown; duration 5

    def after_kit(self):
        self.w_left, self.w_until = 0, -1.0
        self.marks, self.last_mark = 0, -9.0

    def dash(self, f):
        super().dash(f)
        r = self.rank("E")
        P = self.power_now(f.t)
        per = [40, 65, 90, 115, 140][r - 1] + 0.25 * P

        def coins():
            if f.gap() <= 16.0 * U:
                self.deal(f, 2.0 * per, "phys")
                self.on_hit(f, "E")
        f.at(0.25, coins)                 # timetorelease 0.25

    def fight_back(self, f):
        t = f.t
        r = self.rank("W")
        if r > 0 and self.has("W", t):
            self.ready["W"] = t + cd_at(self.W_CD, r)
            self.w_left, self.w_until = 3, t + 5.0
            self.next_swing = t            # "basic attack becomes immediately usable"
            self.casts.append((round(t, 3), "W"))

    def basic_damage(self, t):
        if self.w_left > 0 and self.w_until > t:
            return self.basic_ad * self.W_MULT[3 - self.w_left]
        return self.basic_ad

    def basic_bonus(self, f):
        if self.w_left > 0:
            self.w_left -= 1
        self.on_hit(f, "basic")

    def on_hit(self, f, slot):
        # Compound Interest: 4th hit within 2 s of the last -> "20 (+4 per level)" + 30% Power physical.
        # 20 is the level-1 value (as Renzo's fist: armorBase = its level-1 number), so 16 + 4 x level.
        t = f.t
        if t - self.last_mark > 2.0:
            self.marks = 0
        self.marks += 1
        self.last_mark = t
        if self.marks >= 4:
            self.marks = 0
            self.deal(f, 16 + 4 * self.lvl + 0.3 * self.power_now(t), "phys")


Mikella.CC, Mikella.DAMAGE = Mikella.roles("cc"), Mikella.roles("damage")


class Varion(GenericKit):
    """Ranged carry, physical (PC_Gunman). Q line shot, W gate teleport
    (escape), E passive (each ability: next 2 basics hit harder, attack
    speed up), R damage over 5 s."""
    NAME = "Varion"
    HAS_DASH = True
    DASH_SLOT = "W"
    ORDER = ("QWEQQ", "QEW")
    SPEC = {
        # ability_Gunman_Q_Line: length 27.95 m = 950, damage 55..235, damageCoefficient 0.7, timeToHit 0.35,
        # cd 11..7. Skillshot.
        "Q": {"role": "damage", "range": 27.95 * U, "cd": [11, 10, 9, 8, 7], "skillshot": True, "type": "phys",
              "dmg": [55, 100, 145, 190, 235], "ratio": 0.7, "delay": 0.35},
        # ability_Gunman_W_Warp: range 16.18 m = 550; toss the gate, recast to teleport to it (a blink).
        # cd 24..14.
        "W": {"role": "escape", "cd": [24, 21.5, 19, 16.5, 14], "escape": {"kind": "blink", "dist": 16.18 * U}},
        # ability_Gunman_R_ChaosShell: length 31.62 m = 1075, timeToHit 0.28; modifier_Gunman_R_ChaosShell:
        # 10 shots every 0.5 s of 24/38/52 + damageCoefficient 0.1 (= 240/380/520 + 100% over 5 s). cd 120..90.
        "R": {"role": "damage", "range": 31.62 * U, "cd": [120, 105, 90], "skillshot": True, "type": "phys",
              "dot": {"per_tick": [24, 38, 52], "ratio": 0.1, "ticks": 10, "every": 0.5, "at": 0.28}},
    }
    NOT_MODELLED = ("E active (flare: vision only)", "R's splash on others", "Q's drop on later targets")
    # ability_Gunman_Basic eDamageStacks 8..40, eCoefficient 0.1; modifier_Gunman_E_Stacks attackSpeedBonus
    # 20..60 a stack (shaper file: Haste), max 6 stacks, 5 s.
    E_BONUS = [8, 16, 24, 32, 40]
    E_AS = [20, 30, 40, 50, 60]

    def after_kit(self):
        self.e_basics, self.e_stacks, self.e_until = 0, 0, -1.0

    def on_cast(self, f, slot):
        r = self.ranks["E"]
        if r <= 0:
            return
        t = f.t
        if self.e_until <= t:
            self.e_stacks = 0
        self.e_stacks = min(6, self.e_stacks + 1)
        self.e_until = t + 5.0
        self.e_basics = 2
        self.set_attack_speed(self.E_AS[r - 1] / 100.0 * self.e_stacks)

    def basic_bonus(self, f):
        t = f.t
        r = self.ranks["E"]
        if self.e_until <= t and self.e_stacks:
            self.e_stacks = 0
            self.set_attack_speed(0.0)
        if r > 0 and self.e_basics > 0 and self.e_until > t:
            self.e_basics -= 1
            self.deal(f, self.E_BONUS[r - 1] + 0.1 * self.power_now(t), "phys")


Varion.CC, Varion.DAMAGE = Varion.roles("cc"), Varion.roles("damage")


# ====================================================================== tanks / melee supports
class Raina(GenericKit):
    """Tank, physical, melee (PC_Guardian). Q charge + knock-back, E
    targeted slow, R hammer stun 1.5 s. W passive Armor/MR. Passive: a
    basic on a shaper heals her (6 s cooldown)."""
    NAME = "Raina"
    SPEC = {
        # ability_Guardian_Q_BunnyHop: range 8.09 m = 275 (jumps at him), damage 65..205, damageCoefficient 0.5,
        # cd 9..5. Knock-back (modifier_Guardian_Q_KnockAway is not in the dump): 0.25 s, UNSURE.
        "Q": {"role": "damage", "range": 8.09 * U, "cd": [9, 8, 7, 6, 5], "type": "phys",
              "dmg": [65, 100, 135, 170, 205], "ratio": 0.5, "stun": 0.25, "kind": "knock-back"},
        # ability_Guardian_E_ChainLightning: range 14.27 m = 485, damage 50..190, damageCoefficient 0.4,
        # timeToHit 0.18, cd 12..8; modifier_Guardian_E_Slow 0.30..0.50 for 3 s. Targeted (lands).
        "E": {"role": "cc", "range": 14.27 * U, "cd": [12, 11, 10, 9, 8], "type": "phys", "delay": 0.18,
              "dmg": [50, 85, 120, 155, 190], "ratio": 0.4, "slow": [0.30, 0.35, 0.40, 0.45, 0.50], "slow_s": 3.0},
        # ability_Guardian_R_StunHammer: length 25 m = 850, damage 150/225/300, damageCoefficient 0.7,
        # modifier_Guardian_R_Stun 1.5 s, cd 130..110, timeToHit 0.16. Skillshot.
        "R": {"role": "cc", "range": 25.0 * U, "cd": [130, 120, 110], "skillshot": True, "type": "phys", "delay": 0.16,
              "dmg": [150, 225, 300], "ratio": 0.7, "stun": 1.5},
    }
    NOT_MODELLED = ("W active (frontal damage cut, damage boost on one target: needs facing)", "Discipline")

    def after_kit(self):
        # W passive: +9..25 Armor and MR (shaper file; script modifier_Guardian_W_ConstantReduction damageRed
        # 9..25 - same numbers, read as Armor/MR, UNSURE)
        r = self.ranks["W"]
        if r > 0:
            a = [9, 13, 17, 21, 25][r - 1]
            self.armor += a
            self.mr += a
        self.heal_ready = 0.0

    def basic_bonus(self, f):
        # ability_Guardian_Basic: baseHeal 10 + healPerLevel 1.5, shaperBonus 2, cooldown 6 s
        t = f.t
        if t >= self.heal_ready:
            self.heal_ready = t + 6.0
            self.hp = min(self.max_hp, self.hp + 2 * (10 + 1.5 * self.lvl))


Raina.CC, Raina.DAMAGE = Raina.roles("cc"), Raina.roles("damage")


class Renzo(GenericKit):
    """Support / tank, physical, melee (PC_Sculptor). Q hammer, E stun
    1.25 s, W shield (self or ally), R mud: slow then knock-up 1 s.
    Basics give him Armor for 2.5 s."""
    NAME = "Renzo"
    SPEC = {
        # ability_Sculptor_Q_EarthStrike: range 5.15 m = 175, damage 80..280, damageCoefficient 0.7,
        # timeToHit 0.42, cd 8..4.
        "Q": {"role": "damage", "range": 5.15 * U, "cd": [8, 7, 6, 5, 4], "type": "phys",
              "dmg": [80, 130, 180, 230, 280], "ratio": 0.7, "delay": 0.42},
        # ability_Sculptor_E_Stun: range 15.45 m = 525, damage 50..190, damageCoefficient 0.5, timeToHit 0.3,
        # cd 13..9; modifier_Sculptor_E_Stun baseDuration 1.25 + durationCoefficient 0.0035 a point of Power
        # (shaper file: +0.4% Power; script wins). Targeted projectile.
        "E": {"role": "cc", "range": 15.45 * U, "cd": [13, 12, 11, 10, 9], "type": "phys",
              "dmg": [50, 85, 120, 155, 190], "ratio": 0.5, "delay": 0.3, "stun": 1.25},
        # ability_Sculptor_W_Shield + modifier_Sculptor_W_Shield: shieldStrength 65..265 + shieldCoefficient 0.35,
        # armorIncrease 10..30, 5 s; range 20 m = 680 (shaper file 660); targetType AllyPlayers|Self; cd 11..7.
        "W": {"role": "shield", "cd": [11, 10, 9, 8, 7], "range": 20.0 * U,
              "shield": {"hp": [65, 115, 165, 215, 265], "ratio": 0.35, "s": 5.0, "armor": [10, 15, 20, 25, 30]}},
        # ability_Sculptor_R_DelayedStatue: range 19.86 m = 675, radius 9 m (innerRadius 4 m = 136 knocks up),
        # timeToHit 0.7, damage 175/275/375, damageCoefficient 0.65, cd 120..100; modifier_Sculptor_R_Slow
        # 0.20/0.30/0.40 while in the mud. Knock-up 1 s (shaper file). Aimed at him: skillshot.
        "R": {"role": "cc", "range": 19.86 * U, "cd": [120, 110, 100], "skillshot": True, "type": "phys",
              "dmg": [175, 275, 375], "ratio": 0.65, "delay": 0.7, "stun": 1.0, "kind": "knock-up",
              "zone": {"r": 9.0 * U, "s": 0.7, "slow": [0.20, 0.30, 0.40]}},
    }
    NOT_MODELLED = ("Inspiration (fully inspired E Armor shred, W heal): needs 5 stacks",
                    "R knock-back outside the centre (counted as the knock-up)")

    def stun_s(self, sp, r, P):
        if sp is self.SPEC["E"]:
            return 1.25 + 0.0035 * P
        return super().stun_s(sp, r, P)

    def basic_bonus(self, f):
        # modifier_Sculptor_Basic_Effect: armorBase 10 + armorPerLevel 2, 2.5 s (refreshes)
        t = f.t
        a = 10 + 2 * self.lvl
        if getattr(self, "fist_until", -1.0) <= t:
            self.armor += a

            def off():
                if self.fist_until <= f.t + 1e-9:
                    self.armor -= a
            self.fist_off = off
        self.fist_until = t + 2.5
        f.at(2.5, lambda: self.fist_off())

    # W is also his peel on the lane partner
    def help_ally(self, f, ally):
        t = f.t
        if not self.has("W", t) or f.ally_gap() > self.range_of("W"):
            return None
        r = self.rank("W")
        self.cast("W", cd_at(self.SPEC["W"]["cd"], r), t)
        self.add_shield(f, self.SPEC["W"]["shield"], r, who=ally)
        self.casts.append((round(t, 3), "W on ally"))
        return "W"


Renzo.CC, Renzo.DAMAGE = Renzo.roles("cc"), Renzo.roles("damage")


class Cerulean(GenericKit):
    """Bruiser, physical, melee (PC_Warden). Q spin (blade: +35% and a
    slow), E flip (stun 0.5 s then root 0.3 s), W Armor/MR, R leap
    execute + heal."""
    NAME = "Cerulean"
    SPEC = {
        # ability_Warden_Q_Spin: radius 11.19 m = 380 around him, damage 60..220, damageCoefficient 0.55,
        # cd 9..5; sweetSpotBonus 1.35 and modifier_Warden_Q_Slow 0.16..0.32 for 3 s within sweetSpotDistance
        # 7 m = 238 (applied in after_land). timeToHit 0.1.
        "Q": {"role": "damage", "range": 11.19 * U, "cd": [9, 8, 7, 6, 5], "type": "phys", "delay": 0.1,
              "dmg": [60, 100, 140, 180, 220], "ratio": 0.55, "hits": []},
        # ability_Warden_E_Flip: range 5.89 m = 200, damage 70..250, damageCoefficient 0.6, timeToFlip 0.25,
        # cd 12; modifier_Warden_E_Flip_MovementMod 0.5 s (IsStun) then _Flip_Stun 0.3 s (IsRoot).
        "E": {"role": "cc", "range": 5.89 * U, "cd": 12, "type": "phys", "delay": 0.25,
              "dmg": [70, 115, 160, 205, 250], "ratio": 0.6, "stun": 0.5, "kind": "flip"},
        # ability_Warden_W_Harden: +20..60 Armor and MR 4 s (shaper file; script modifier_Warden_W_Harden
        # damageReduction 20..60, read as Armor/MR, UNSURE), cd 15. The extra fading 2 s is left out.
        "W": {"role": "shield", "cd": 15, "shield": {"s": 4.0, "armor": [20, 30, 40, 50, 60],
                                                    "mr": [20, 30, 40, 50, 60]}},
        # ability_Warden_R_Execute: range 17.21 m = 585 (leap, chargeSpeed 50, jumpDuration 0.55), damage
        # 240/360/480, damageCoefficient 0.8, cd 110..90; heal minHeal..maxHeal (+% of his max Health) by
        # how much Health the target is missing (max at 80% missing).
        "R": {"role": "damage", "range": 17.21 * U, "cd": [110, 100, 90], "type": "phys", "delay": 0.55,
              "dmg": [240, 360, 480], "ratio": 0.8},
    }
    NOT_MODELLED = ("E's flip throws him 8 m behind Cerulean (the gap is left as is)", "W's fading extra")

    def after_land(self, f, slot, sp, r, P):
        if slot == "Q":
            base = _r(sp["dmg"], r) + sp["ratio"] * P
            if f.gap() <= 7.0 * U:
                self.deal(f, base * 1.35, "phys")
                f.slow([0.16, 0.20, 0.24, 0.28, 0.32][r - 1], 3.0)
            else:
                self.deal(f, base, "phys")
        elif slot == "E":
            f.at(0.5, lambda: f.root(0.3))
        elif slot == "R":
            mx = f.eng.stats().max_hp
            missing = max(0.0, 1 - f.eng.hp / mx)
            k = min(1.0, missing / 0.8)
            lo = [90, 150, 210][r - 1] + [0.015, 0.03, 0.045][r - 1] * self.base_max_hp
            hi = [240, 400, 560][r - 1] + [0.04, 0.08, 0.12][r - 1] * self.base_max_hp
            self.hp = min(self.max_hp, self.hp + lo + (hi - lo) * k)


Cerulean.CC, Cerulean.DAMAGE = Cerulean.roles("cc"), Cerulean.roles("damage")


# ====================================================================== mages
class Faris(GenericKit):
    """Assassin / mage, magic (PC_Golem), ranged mode. Q passive attack
    speed + on-hit % current Health, W cone volley, E dash (escape), R
    5-shot salvo after 2.45 s."""
    NAME = "Faris"
    HAS_DASH = True
    DASH_SLOT = "E"
    ORDER = ("WEQWW", "WEQ")
    SPEC = {
        # ability_Golem_W_Ranged_Sentinel: length 25 m = 850, 10 shots every tickTime 0.2 of shotDamage
        # 12..32 + damageCoefficient 0.07 (= 120..320 + 70%), timeToHit 0.3, cd 14..10. A cone: skillshot.
        "W": {"role": "damage", "range": 25.0 * U, "cd": [14, 13, 12, 11, 10], "skillshot": True, "type": "magic",
              "dot": {"per_tick": [12, 17, 22, 27, 32], "ratio": 0.07, "ticks": 10, "every": 0.2, "at": 0.1}},
        # ability_Golem_E_RecallDash: range 16.92 m = 575 (castBeyond), chargeSpeed 75 m/s = 2550,
        # timeToRelease 0.25 (he stands, then dashes), cd 14..8. Escape dash (no damage on him when he dashes
        # away).
        "E": {"role": "escape", "cd": [14, 12.5, 11, 9.5, 8],
              "escape": {"kind": "dash", "dist": 16.92 * U, "speed": 75.0 * U, "windup": 0.25}},
        # ability_Golem_R_Barrage: range 17.65 m = 600, timeBeforeFiring 2.45, 5 shots of 75/120/165 +
        # damageCoefficient 0.25, consecutiveHitDR 0.5 (1 + 4 x 0.5 = 3x on one target: the shaper text says
        # all 5 on one target = 225/360/495 + 75%, so 3x). Targeted.
        "R": {"role": "damage", "range": 17.65 * U, "cd": [130, 115, 100], "type": "magic",
              "dmg": [75, 120, 165], "ratio": 0.25, "hits": [{"at": 2.45 + 0.25, "mult": 3.0}]},
    }
    NOT_MODELLED = ("melee mode (Q switch)", "E's arrival damage and slow (only when he dashes onto him)",
                    "R's split onto other shapers near him")

    def after_kit(self):
        # ability_Golem_Q_BasicSwitch attackSpeedIncrease 0.15..0.35 (passive)
        r = self.ranks["Q"]
        if r > 0:
            self.set_attack_speed([0.15, 0.20, 0.25, 0.30, 0.35][r - 1])

    def basic_bonus(self, f):
        # ranged on-hit: baseMagicalDamage 10..30 + percentCurrentHealth 0.02 (+ 0.0002 a point of Power)
        # of his current Health, magic (the 30..170 cap is for minions and creatures only)
        r = self.ranks["Q"]
        if r > 0:
            P = self.power_now(f.t)
            self.deal(f, [10, 15, 20, 25, 30][r - 1] + (0.02 + 0.0002 * P) * max(0.0, f.eng.hp), "magic")


Faris.CC, Faris.DAMAGE = Faris.roles("cc"), Faris.roles("damage")


class Fenmore(GenericKit):
    """Sustain mage, magic (PC_Alpha). Pays Health for W/E. Q targeted,
    W sprint + cleanse + Power (escape), E wolf out and back (heals him),
    R wolves around him 5 s. Passive: more Power as his Health drops."""
    NAME = "Fenmore"
    HAS_DASH = True
    DASH_SLOT = "W"
    SPEC = {
        # ability_Alpha_Q_SoulTear: range 16.18 m = 550, damage 65..265, damageCoefficient 0.65, cd 11..5.
        # Targeted. (Its shield needs him to walk onto the soul fragment: left out.)
        "Q": {"role": "damage", "range": 16.18 * U, "cd": [11, 9.5, 8, 6.5, 5], "type": "magic",
              "dmg": [65, 115, 165, 215, 265], "ratio": 0.65, "delay": 0.15},
        # ability_Alpha_W_Stim: cd 18..10, resourcePointCost (Health) 25..85; shaper file: cleanses slows and
        # roots, +15..35% speed and +10..50 Power for 4 s.
        "W": {"role": "escape", "cd": [18, 16, 14, 12, 10], "hp_cost": [25, 40, 55, 70, 85],
              "escape": {"kind": "sprint", "pct": [0.15, 0.20, 0.25, 0.30, 0.35], "s": 4.0, "cleanse": True,
                         "power": [10, 20, 30, 40, 50]}},
        # ability_Alpha_E_HealWolf: length 29.42 m = 1000, damage 40..160, damageCoefficient 0.5, out and back
        # (2 hits on him; return 1.0 s later, UNSURE), playerHeal 0.5 of the damage when he catches it,
        # resourcePointCost (Health) 30..110, cd 14..8. Skillshot.
        "E": {"role": "damage", "range": 29.42 * U, "cd": [14, 12.5, 11, 9.5, 8], "skillshot": True,
              "type": "magic", "hp_cost": [30, 50, 70, 90, 110], "dmg": [40, 70, 100, 130, 160], "ratio": 0.5,
              "hits": [{"at": 0.25, "mult": 1.0}, {"at": 1.0, "mult": 1.0}]},
        # ability_Alpha_R_WolfPack radius 18.39 m (the cast's area), cd 120..100. The wolves fire at enemies
        # within modifier_Alpha_R_WolfPackHandler range 17.77 m = 604: damage 45/75/105 + damageCoefficient
        # 0.6 a round. Timing: shaper file "each second for 5 s". The handler's initShots 5 / wolfGenAmount 5
        # / shotGenRate 0.5 / totalRounds 5 can't be decoded without its code (5 rounds every 0.5 s would be
        # the same damage in 2.5 s): UNSURE, kept at the shaper file's 1 s.
        "R": {"role": "damage", "range": 17.77 * U, "cd": [120, 110, 100], "type": "magic",
              "aura": {"r": 17.77 * U, "per_tick": [45, 75, 105], "ratio": 0.6, "ticks": 5, "every": 1.0}},
    }
    NOT_MODELLED = ("Q's soul-fragment shield",)

    def power_now(self, t):
        # Depravity: up to 26.4 (+6.4 per level) Power as his Health drops (shaper file; read as linear in
        # missing Health, level 1 = 26.4 - UNSURE: the passive's script is not in the dump)
        p = super().power_now(t)
        return p + (26.4 + 6.4 * (self.lvl - 1)) * max(0.0, 1 - self.hp / self.base_max_hp)

    def after_land(self, f, slot, sp, r, P):
        if slot == "E":
            heal = 0.5 * 2 * (_r(sp["dmg"], r) + sp["ratio"] * P) * 0.6   # ~ after his MR (UNSURE share)
            f.at(1.1, lambda: setattr(self, "hp", min(self.max_hp, self.hp + heal)))


Fenmore.CC, Fenmore.DAMAGE = Fenmore.roles("cc"), Fenmore.roles("damage")


# ====================================================================== ranged supports
class Dibs(GenericKit):
    """Support, magic (PC_Dreamer). Q delayed bubble + Bad Dreams (the next
    hit by his ally adds damage), W shield + speed on an ally (3 casts), E
    damage + slow, R flight across the map (escape, level 6)."""
    NAME = "Dibs"
    HAS_DASH = True
    DASH_SLOT = "R"
    SPEC = {
        # ability_Dreamer_Q_Nightmare: range 21.33 m = 725, radius 3.53 m, timeToHit 0.45, damage 60..220,
        # damageCoefficient 0.5, cd 6..4. Skillshot (a ground bubble).
        "Q": {"role": "damage", "range": 21.33 * U, "cd": [6, 5.5, 5, 4.5, 4], "skillshot": True, "type": "magic",
              "dmg": [60, 100, 140, 180, 220], "ratio": 0.5, "delay": 0.45},
        # ability_Dreamer_E_Bump: range 15.45 m = 525, damage 75..275, damageCoefficient 0.6, cd 13..9;
        # modifier_Dreamer_E_Slow 0.40..0.60 for 2.5 s, decaying (shaper file). Targeted.
        "E": {"role": "cc", "range": 15.45 * U, "cd": [13, 12, 11, 10, 9], "type": "magic", "delay": 0.15,
              "dmg": [75, 125, 175, 225, 275], "ratio": 0.6, "slow": [0.40, 0.45, 0.50, 0.55, 0.60], "slow_s": 2.5,
              "decays": True},
        # modifier_Dreamer_W_Shield: shieldStrength 35..95 + shieldCoefficient 0.35, up to 3 stacks, 3 s;
        # range 700 (shaper file); cd 14..10. Allies only: 3 casts in a row on the partner.
        "W": {"role": "ally", "range": 700.0, "cd": [14, 13, 12, 11, 10],
              "ally": {"shield": [105, 150, 195, 240, 285], "ratio": 1.05, "s": 3.0}},
        # ability_Dreamer_R_Dreamzone: recast = fly to any place on the map (IsHighMobility), flySpeed 80 m/s
        # = 2720, teleportCastTime 0.5 (he stands 0.5 s first); cd 140..120. Flies 3000 (past his tower).
        "R": {"role": "escape", "cd": [140, 130, 120],
              "escape": {"kind": "fly", "dist": 3000.0, "speed": 80.0 * U, "windup": 0.5}},
    }
    NOT_MODELLED = ("E's push-back (no duration in the dump)", "W's speed on the ally",
                    "R's Power for allies")

    def after_land(self, f, slot, sp, r, P):
        if slot == "Q":
            # modifier_Dreamer_Nightmare: the first hit by ANOTHER enemy shaper within 5 s adds
            # 60..160 + damageCoefficient 0.6 magic
            f.bad_dreams = ([60, 85, 110, 135, 160][r - 1] + 0.6 * P, f.t + 5.0, self)


Dibs.CC, Dibs.DAMAGE = Dibs.roles("cc"), Dibs.roles("damage")


class Viyana(GenericKit):
    """Support, magic (PC_BloodMage). Pays Health for Q/E. Q line bolt
    (heals allies), W blood orbs (damage, one per 0.5 s while she holds
    one), E drain over 2.5 s (each tick shields herself, or the gank target
    when she is the partner), R suppression 2 s + drain + self-heal.
    Pulse: heals on her up to 25% stronger as her Health drops."""
    NAME = "Viyana"
    SPEC = {
        # ability_BloodMage_Q_Atonement: length 23.53 m = 800, damage 70..230, damageCoefficient 0.6,
        # resourcePointCost (Health) 30..110, cd 12..8. Skillshot. Heals 2 allies 40..100 (+12% bonus Health).
        "Q": {"role": "damage", "range": 23.53 * U, "cd": [12, 11, 10, 9, 8], "skillshot": True, "type": "magic",
              "hp_cost": [30, 50, 70, 90, 110], "dmg": [70, 110, 150, 190, 230], "ratio": 0.6, "delay": 0.25},
        # ability_BloodMage_E_SoulSuck: range 16.92 m = 575, cd 14, Health cost 25..65; modifier_BloodMage_E_DoT
        # 5 ticks every 0.5 s of 15..39 + damageCoefficient 0.1 (= 75..195 + 50%). Targeted.
        "E": {"role": "damage", "range": 16.92 * U, "cd": 14, "type": "magic", "hp_cost": [25, 35, 45, 55, 65],
              "dot": {"per_tick": [15, 21, 27, 33, 39], "ratio": 0.1, "ticks": 5, "every": 0.5, "at": 0.25}},
        # ability_BloodMage_W_BloodOrb: damage 55..155 + damageCoefficient 0.5, range 22.8 m = 775, cooldown 0.5
        # (hasStaticCooldown), timeToHit 0.2, a ground circle (radius 6 m): skillshot. One orb per cast; she
        # holds up to 5 (modifier_BloodMage_W_OrbGenerator: one every 22..14 s, too slow to matter in a
        # gank). damageReduction 0.6: an enemy hit by another orb within 3 s takes 60% (shaper text).
        "W": {"role": "damage", "range": 22.8 * U, "cd": 0.5, "skillshot": True, "type": "magic",
              "dmg": [55, 80, 105, 130, 155], "ratio": 0.5, "delay": 0.2},
        # ability_BloodMage_R_ForceChoke: range 19.12 m = 650, cd 140..110; modifier_BloodMage_R_Stun 2 s
        # (IsSuppression); modifier_BloodMage_R_StunHeal 8 ticks every 0.25 s of 18.75/31.25/43.75 +
        # damageCoefficient 0.075 (= 150/250/350 + 60%), heals her 18/27/36 a tick. She channels 2 s.
        "R": {"role": "cc", "range": 19.12 * U, "cd": [140, 125, 110], "type": "magic", "lock": 2.0,
              "stun": 2.0, "kind": "suppress", "channel": True,
              "dot": {"per_tick": [18.75, 31.25, 43.75], "ratio": 0.075, "ticks": 8, "every": 0.25, "at": 0.15}},
    }
    NOT_MODELLED = ("W orbs' healing / shielding cut on him (no heal in his gank kit matters)",
                    "W orbs that heal allies below 30% (they seek allies, not him)",
                    "bonus Health parts of her heals and shields (no items: 0)")
    W_DMG = [55, 80, 105, 130, 155]
    ORBS_AT_START = 2        # UNSURE: orbs she holds when the gank starts (knob-free guess: 2 of 5)
    # modifier_BloodMage_E_Shield shieldStrength 26..74 (+2.5% bonus Health: 0), 2 s, up to 5 stacks;
    # modifier_BloodMage_E_DoT cooldownReduction -0.5 a shield. Each of the 5 ticks shields "the nearest
    # allied Shaper with the lowest Health": herself when she is the target (the text doesn't exclude her),
    # the gank target when she is the partner.
    E_SHIELD = [26, 38, 50, 62, 74]

    def after_kit(self):
        self.orbs = self.ORBS_AT_START if self.ranks["W"] > 0 else 0
        self.last_orb_hit = -9.0

    def has(self, slot, t):
        if slot == "W" and self.orbs <= 0:
            return False
        return super().has(slot, t)

    def pulse(self):
        """Pulse (passive, healIncreasePerPercent 0.0025): heals on her up
        to 25% stronger as her Health drops (+0.25% per % missing)."""
        return 1.0 + 0.25 * max(0.0, 1.0 - self.hp / self.base_max_hp)

    def use(self, slot, f):
        if slot == "W":
            self.orbs -= 1
        return super().use(slot, f)

    def apply(self, f, slot, sp, r, P):
        if slot != "W":
            return super().apply(f, slot, sp, r, P)

        def land():
            mult = 0.6 if f.t - self.last_orb_hit < 3.0 else 1.0    # another orb within 3 s: 60%
            self.last_orb_hit = f.t
            self.deal(f, (_r(sp["dmg"], r) + sp["ratio"] * P) * mult, "magic")
        f.at(sp["delay"], land)

    def after_land(self, f, slot, sp, r, P):
        if slot == "R":
            def heal(r=r):
                if self.up():                  # the channel ends when she dies
                    self.hp = min(self.max_hp, self.hp + [18, 27, 36][r - 1] * self.pulse())
            for k in range(8):
                f.at(0.15 + 0.25 * (k + 1), heal)
        elif slot == "E":
            d = sp["dot"]

            def shield(r=r):
                if not self.up():
                    return
                who = self.ally if self.ally is not None and self.ally.hp > 0 else self
                self.add_shield(f, {"hp": self.E_SHIELD, "s": 2.0}, r, who=who)
                self.ready["E"] -= 0.5
            for k in range(d["ticks"]):
                f.at(d["at"] + d["every"] * (k + 1), shield)

    # Q's heal bolts are her peel on the lane partner. Script
    # (ability_BloodMage_Q_Atonement healShots 2, aoeRadius 29 m = 986): the
    # bolts only fly when Q hits an enemy shaper, so to heal the target she
    # must hit HIM; the target must be within 986 of him. No hit, no heal.
    def help_q(self, f, ally):
        t = f.t
        if (not self.has("Q", t) or f.gap() > self.range_of("Q")
                or f.ally_to_jungler() > 29.0 * U):
            return None
        sp, r = self.SPEC["Q"], self.rank("Q")
        self.cast("Q", cd_at(sp["cd"], r), t)
        self.hp = max(1.0, self.hp - _r(sp["hp_cost"], r))
        self.on_cast(f, "Q")
        if not self.landed(f):
            return "Q"
        self.apply(f, "Q", sp, r, self.power_now(t))

        def heal():
            # heal 40..100 + healCoefficient 0.12 x bonus Health (0: no items)
            if ally.hp > 0:
                ally.hp = min(ally.max_hp, ally.hp + [40, 55, 70, 85, 100][r - 1])
        f.at(sp.get("delay", 0.0), heal)
        return "Q"

    def help_ally(self, f, ally):
        """Peel: Q's heal bolts first, else E (Leech: its ticks shield the target)."""
        s = self.help_q(f, ally)
        if s:
            return s
        t = f.t
        if self.has("E", t) and f.gap() <= self.range_of("E") and self.use("E", f):
            self.casts.append((round(t, 3), "E for its shield"))
            return "E"
        return None


Viyana.CC, Viyana.DAMAGE = Viyana.roles("cc"), Viyana.roles("damage")


class Mina(GenericKit):
    """Support, magic (PC_Doll). Q line + empowers her next basic (support:
    + damage and a slow), E targeted damage, W hops into her ally
    (untargetable; shields the ally), R area damage."""
    NAME = "Mina"
    HAS_DASH = True
    DASH_SLOT = "W"
    SPEC = {
        # ability_Doll_Q_ZoneControl: length 27.95 m = 950, damage 40..200, damageCoefficient 0.45, cd 11..7.
        # Skillshot. Empower (modifier_Doll_Q_ArchetypeBuff, Mina is a support: offDamage 20..100 +
        # offDamageCoefficient 0.2 + modifier_Doll_Q_Slow 0.25..0.45 for 2 s) on her next basic (on-hit).
        "Q": {"role": "cc", "range": 27.95 * U, "cd": [11, 10, 9, 8, 7], "skillshot": True, "type": "magic",
              "dmg": [40, 80, 120, 160, 200], "ratio": 0.45},
        # ability_Doll_E_SoulAoE: range 17.65 m = 600, damage 50..190, damageCoefficient 0.6, timeToHit 0.2,
        # cd 14..10. Targeted.
        "E": {"role": "damage", "range": 17.65 * U, "cd": [14, 13, 12, 11, 10], "type": "magic",
              "dmg": [50, 85, 120, 155, 190], "ratio": 0.6, "delay": 0.2},
        # W Key to the Heart (range 600, cd 13): she leaves her body and rides her ally, untargetable
        # (escape "hop", only with the partner near). As the partner: modifier_Doll_W_Shield maxShield 60..200
        # + shieldCoefficient 0.7, initialShieldValue 0.5 of it, +0.1 every 1.5 s (taken as 0.5 + 0.2 = 0.7 of
        # max over a 3 s gank).
        "W": {"role": "escape", "cd": 13, "range": 600.0, "escape": {"kind": "hop"},
              "ally": {"shield": [42, 66.5, 91, 115.5, 140], "ratio": 0.49, "s": 6.0}},
        # ability_Doll_R_SeverTies: range 16.17 m = 550, radius 10.3 m, damage 90/150/210, damageCoefficient
        # 0.4, cd 130..100.
        "R": {"role": "damage", "range": 16.17 * U, "cd": [130, 115, 100], "type": "magic",
              "dmg": [90, 150, 210], "ratio": 0.4, "delay": 0.2},
    }
    NOT_MODELLED = ("E's damage cut on herself", "R's +10% damage taken on him", "W recast (fear 0.5 s)",
                    "the 40% of her host's damage she takes in W", "passive move speed with her ally")

    def after_kit(self):
        self.empowered_until = -1.0

    def after_land(self, f, slot, sp, r, P):
        if slot == "Q":
            self.empowered_until = f.t + 4.0

    def basic_bonus(self, f):
        # the empower is on-hit (modifier_Doll_Q_ArchetypeBuff offDamage): her next basic
        t = f.t
        if self.empowered_until > t:
            self.empowered_until = -1.0
            r = max(1, self.ranks["Q"])
            self.deal(f, [20, 40, 60, 80, 100][r - 1] + 0.2 * self.power_now(t), "magic")
            f.slow([0.25, 0.30, 0.35, 0.40, 0.45][r - 1], 2.0)

    def help_ally(self, f, ally):
        t = f.t
        if not self.has("W", t) or f.ally_gap() > 600.0:
            return None
        r = self.rank("W")
        self.cast("W", cd_at(13, r), t)
        a = self.SPEC["W"]["ally"]
        self.add_shield(f, {"hp": a["shield"], "ratio": a["ratio"], "s": a["s"]}, r, who=ally)
        self.casts.append((round(t, 3), "W on ally"))
        self.gone = True         # she rides her ally: no more casts of her own from out here
        return "W"


Mina.CC, Mina.DAMAGE = Mina.roles("cc"), Mina.roles("damage")


KITS_MORE = {c.NAME: c for c in (Nissa, Mikella, Varion, Raina, Renzo, Cerulean, Faris, Fenmore,
                                 Dibs, Viyana, Mina)}
