import json
import os


WEAPONS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weapons.json')
DEFAULT_WEAPON = "pistol"
SAVE_EVERY = 25
ART_FOLDER = "Guns"

WEAPONS = [
    {
        "key": "pistol",
        "name": "PISTOL",
        "art": "default.png",
        "shot": "pistol",
        "perk": "NOTHING SPECIAL",
        "blurb": "NEVER WEARS OUT",
        "damage": 1.0,
        "cooldown": 1.0,
        "cost": 0,
        "shots": None,
    },
    {
        "key": "ak47",
        "name": "AK-47",
        "art": "Rifle.png",
        "shot": "rifle",
        "perk": "ONE SHOT KILLS",
        "blurb": "SIX TIMES THE DAMAGE",
        "damage": 6.0,
        "cooldown": 1.8,
        "cost": 1500,
        "shots": 300,
    },
    {
        "key": "minigun",
        "name": "MINIGUN",
        "art": "Mini gun.png",
        "shot": "blaster",
        "perk": "SUPER SUPER FAST",
        "blurb": "FIVE TIMES THE RATE",
        "damage": 0.5,
        "cooldown": 0.2,
        "cost": 2500,
        "shots": 3000,
    },
]


def weapon_by_key(key):
    for weapon in WEAPONS:
        if weapon["key"] == key:
            return weapon

    return WEAPONS[0]


def full_shots(key):
    return weapon_by_key(key)["shots"]


def load_state():
    state = {"weapon": DEFAULT_WEAPON, "owned": [DEFAULT_WEAPON], "ammo": {}}

    try:
        with open(WEAPONS_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return state

    owned = [key for key in stored.get("owned", []) if weapon_by_key(key)["key"] == key]

    if DEFAULT_WEAPON not in owned:
        owned.append(DEFAULT_WEAPON)

    stored_ammo = stored.get("ammo", {})
    ammo = {}

    for key in owned:
        cap = full_shots(key)

        if cap is None:
            continue

        try:
            ammo[key] = min(int(stored_ammo.get(key, cap)), cap)
        except (TypeError, ValueError):
            ammo[key] = cap

    for key, left in list(ammo.items()):
        if left <= 0:
            ammo.pop(key)
            owned.remove(key)

    state["owned"] = owned
    state["ammo"] = ammo
    state["weapon"] = stored.get("weapon", DEFAULT_WEAPON)

    if state["weapon"] not in owned:
        state["weapon"] = DEFAULT_WEAPON

    return state


def save_state(state):
    with open(WEAPONS_FILE, 'w') as handle:
        json.dump(state, handle)


def clear_state():
    state = {"weapon": DEFAULT_WEAPON, "owned": [DEFAULT_WEAPON], "ammo": {}}
    save_state(state)
    return state


def equipped(state):
    return weapon_by_key(state["weapon"])


def owns(state, key):
    return key in state["owned"]


def equip(state, key):
    state["weapon"] = key
    save_state(state)


def buy(state, key):
    item = weapon_by_key(key)
    state["owned"].append(key)
    state["weapon"] = key

    if item["shots"] is not None:
        state.setdefault("ammo", {})[key] = item["shots"]

    save_state(state)


def damage_mult(state):
    return weapon_by_key(state["weapon"])["damage"]


def cooldown_mult(state):
    return weapon_by_key(state["weapon"])["cooldown"]


def weapon_name(state):
    return weapon_by_key(state["weapon"])["name"]


def max_shots(state):
    return weapon_by_key(state["weapon"])["shots"]


def shots_left(state, key=None):
    return state.get("ammo", {}).get(key or state["weapon"])


def hud_label(state):
    left = shots_left(state)

    if left is None:
        return weapon_name(state)

    return f"{weapon_name(state)}  {left}"


def register_shot(state):
    key = state["weapon"]
    cap = weapon_by_key(key)["shots"]

    if cap is None:
        return None

    ammo = state.setdefault("ammo", {})
    remaining = ammo.get(key, cap) - 1
    ammo[key] = remaining

    if remaining > 0:
        if remaining % SAVE_EVERY == 0:
            save_state(state)

        return None

    ammo.pop(key, None)

    if key in state["owned"]:
        state["owned"].remove(key)

    state["weapon"] = DEFAULT_WEAPON
    save_state(state)

    return weapon_by_key(key)["name"]
