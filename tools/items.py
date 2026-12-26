"""
Items: their stats, and which passives the fight sim understands.

`profile(names, kills=0, game_time_s=0)` turns a list of item names into
  {"flat": {stat: value}, "fx": {effect: value}, "names": [...]}
The fight engine (sim.py) reads `fx` to apply passives.

Unique passives with the same name count once (data/stats_and_economy.json).
Passives that only help allies, change vision, slow, or touch spells are
not modelled: they score 0 here (listed in IGNORED).
"""
import gamedata
from knobs import KNOBS

# Passive name -> how the sim reads it. Values come straight from the text.
FX = {
    "Consume I": ("consume", (0.33, 3)),
    "Consume II": ("consume", (0.66, 7)),
    "Consume III": ("consume", (1.0, 12)),
    "Toughness I": ("toughness_flat", 3),
    "Toughness II": ("basic_dr", 0.10),
    "Toughness III": ("basic_dr2", 0.20),
    "Life Leech": ("life_leech", 5),
    "Vanguard": ("vanguard", 0.10),
    "Surge": ("surge", 0.10),
    "Power Overwhelming": ("power_overwhelming", True),
    "Enlightenment": ("enlightenment", 0.20),
    "Juggernaut": ("juggernaut", 0.015),
    "Soul Collector": ("soul_collector", True),
    "Soul Master": ("soul_master", True),
    "Blaze": ("blaze", 30),
    "Hellfire": ("hellfire", 30),
    "Precision": ("precision", 20),
    "Aftermath": ("aftermath", True),
    "Giant Killer": ("giant_killer", True),
    "Exploit Weakness": ("exploit_weakness", True),
    "Contempt": ("contempt", 40),
    "Shock": ("shock", True),
    "Stormcall": ("stormcall", True),
    "Chain Lightning": ("chain_lightning", True),
    "Static Discharge": ("static_discharge", True),
    "Windstrike Aura": ("windstrike", True),
    "Fast Forward": ("fast_forward", 0.5),
    "Collateral Damage": ("collateral", 0.40),
    "Puncture": ("puncture", 0.10),
    "Spirit Burn": ("spirit_burn", True),
    "Blood Fever": ("blood_fever", 15),
    "Desperate Thirst": ("desperate_thirst", True),
    "Rising Hunger": ("rising_hunger", True),
    "Obliterate": ("obliterate", 0.5),
    "Prodigy": ("prodigy", 0.075),
    "Violence Aura": ("violence_aura", True),
    "Ablative Armor": ("ablative", 25),
    "Last Stand": ("last_stand", True),
    "Cornered Beast": ("cornered_beast", True),
    "Ashborn": ("ashborn", True),
    "Avatar": ("avatar", True),
    "Shield Wall": ("shield_wall", True),
    "Wellspring": ("wellspring", True),
    "Vital Blessing": ("vital_blessing", 0.30),
    "Endless Bounty": ("endless_bounty", True),
    "Blazing Aura": ("blazing_aura", True),
    "Guard Break": ("guard_break", 30),
    "Sundering Strikes": ("sundering", True),
    "Will Thief": ("will_thief", True),
    "Arcane Aegis": ("arcane_aegis", True),
    "Void": ("void", True),
    "Despair Aura": ("despair_aura", 15),
    "Inner Peace": ("target_power_down", 10),
    "Subdue": ("subdue", True),
    "Power Lock": ("power_lock", True),
    "Lockdown": ("lockdown", True),
    "Furious Assault": ("furious_assault", True),
    "Relentless": ("relentless", True),
}

IGNORED = [
    "Transfusion", "Devotion Aura", "Symbiosis", "Plague Host", "Commanding Presence",
    "Zephyr Aura", "Brilliance", "Tenacity", "Swift Recovery", "Unshakable",
    "Frost I", "Frost II", "Mortal Strike", "Spirit Walk",
    "Zealous Charge", "Eagle Eye", "Netherbind", "Life Link",
    "Undying Storm", "Fervor", "Mage Slayer", "Unstoppable",
]
# Why Furious Assault (Rage) is ignored: it pierces 50% of the target's
# BONUS defences. Creatures and our item-less gank target have none.

CONSUMABLES = {"Vitality Potion", "Flask of Moxie", "Flask of Prowess", "Flask of Foresight"}


def item(name):
    return gamedata.items()[name]


def full_cost(name):
    return item(name)["cost_total"]


def components(name):
    """All items under `name` in its build tree (not counting itself)."""
    out = []
    for c in item(name)["builds_from"]:
        out.append(c)
        out += components(c)
    return out


def profile(names, game_time_s=0, bought_at=None):
    """bought_at: {item name: game time (s) it was bought}. Only Endless
    Bounty reads it (one stack a minute since Prosperity was bought).
    Without it every item counts as owned since 0:00 (the old behaviour)."""
    flat = {}
    fx = {}
    seen_passives = set()
    tough_copies = 0
    for n in names:
        it = item(n)
        for k, v in it["stats"].items():
            key = gamedata.ITEM_STAT.get(k)
            if key:
                flat[key] = flat.get(key, 0) + v
        for p in it["passives"]:
            pname = p["name"]
            if pname == "Vanguard":
                # game files: each Vanguard item adds another 10% of Armor
                fx["vanguard"] = fx.get("vanguard", 0) + 0.10
                continue
            if pname == "Toughness I":
                # stacks, each extra copy 50% as strong: 3, 1.5, 0.75 ...
                fx["toughness_flat"] = fx.get("toughness_flat", 0) + 3 * 0.5 ** tough_copies
                tough_copies += 1
                continue
            if pname in seen_passives:
                continue
            seen_passives.add(pname)
            if pname in FX:
                key, val = FX[pname]
                if key == "consume":
                    old = fx.get("consume", (0, 0))
                    if val[0] * val[1] > old[0] * old[1]:
                        fx["consume"] = val
                else:
                    fx[key] = val

    # Kill-stacking items (Soul Collector, Soul Master) are counted live by
    # the fight engine, from setup["kills0"] plus kills during the sim.
    if fx.get("endless_bounty"):
        since = (bought_at or {}).get("Prosperity", 0)
        st = max(0, min(10, int((game_time_s - since) // 60)))
        flat["Health"] = flat.get("Health", 0) + 25 * st
        flat["Armor"] = flat.get("Armor", 0) + 3 * st
        flat["MagicResist"] = flat.get("MagicResist", 0) + 2 * st
    if fx.get("violence_aura"):
        flat["Power"] = flat.get("Power", 0) + 15
        flat["Mastery"] = flat.get("Mastery", 0) + 10
    if fx.get("guard_break"):
        flat["Penetration"] = flat.get("Penetration", 0) + 30
    if fx.get("ablative"):
        flat["Power"] = flat.get("Power", 0) + 25   # creatures never strip stacks
    return {"flat": flat, "fx": fx, "names": list(names)}


# Vim a point of each stat costs in the shop (basic items), used to guess
# which stat Underdog boosts ("whichever stat he has invested most vim in").
VIM_PER_POINT = {
    "Power": 380 / 10,          # Power: 10 Power for 380
    "Armor": 380 / 18,          # Resilience
    "MagicResist": 340 / 20,    # Will
    "Haste": 420 / 15,          # Time
    "Health": 380 / 100,        # Life (ignoring its regen)
    "Lifedrain": (1500 - 35 * 38) / 10,  # Consumption minus its Power
}


def vim_invested(names):
    """Vim spent per Underdog stat, from item stat lines."""
    out = {k: 0.0 for k in VIM_PER_POINT}
    for n in names:
        for k, v in item(n)["stats"].items():
            key = gamedata.ITEM_STAT.get(k)
            if key == "Lifedrain_pct":
                key = "Lifedrain"
            if key in out:
                out[key] += v * VIM_PER_POINT[key]
    return out


def underdog_stat(item_names, page):
    """Which stat Underdog boosts. With no vim spent the shaper page says
    Power. In 'with_loadout' mode the page's stats count as vim too."""
    vim = vim_invested(item_names)
    if KNOBS["underdog_mode"] == "with_loadout":
        for k in ("Power", "Armor", "MagicResist", "Haste", "Health"):
            vim[k] += page.get(k, 0) * VIM_PER_POINT[k]
        vim["Lifedrain"] += page.get("Lifedrain_pct", 0) * VIM_PER_POINT["Lifedrain"]
    best = max(vim, key=lambda k: vim[k])
    return best if vim[best] > 0 else "Power"
