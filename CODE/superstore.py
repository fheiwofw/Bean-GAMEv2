import json
import os


STORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'superstore.json')
UNLOCK_AT = 5000

VALUE_STEP = 0.25
LUCK_STEP = 0.15
COMBO_STEP = 30
BOUNTY_STEP = 0.5

PERKS = [
    {"key": "value", "name": "RICHER BEANS", "desc": "+25% bean value per level",
     "cost": 4000, "cap": 5},
    {"key": "lucky", "name": "LUCKY CROP", "desc": "Rare beans spawn more often",
     "cost": 6000, "cap": 4},
    {"key": "combo", "name": "LONG COMBO", "desc": "Half a second more to chain",
     "cost": 5000, "cap": 3},
    {"key": "bounty", "name": "GOOBER BOUNTY", "desc": "+50% beans from every kill",
     "cost": 7000, "cap": 4},
]

CAPS = {perk["key"]: perk["cap"] for perk in PERKS}
DEFAULTS = {perk["key"]: 0 for perk in PERKS}


def perk_by_key(key):
    for perk in PERKS:
        if perk["key"] == key:
            return perk

    return PERKS[0]


def load_store():
    levels = dict(DEFAULTS)

    try:
        with open(STORE_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return levels

    for key, cap in CAPS.items():
        try:
            levels[key] = max(0, min(int(stored.get(key, 0)), cap))
        except (TypeError, ValueError):
            levels[key] = 0

    return levels


def save_store(levels):
    with open(STORE_FILE, 'w') as handle:
        json.dump(levels, handle)


def clear_store():
    levels = dict(DEFAULTS)
    save_store(levels)

    return levels


def can_buy(levels, key):
    return levels[key] < CAPS[key]


def price(levels, key):
    return perk_by_key(key)["cost"] * (levels[key] + 1)


def unlocked(peak):
    return peak >= UNLOCK_AT


def value_bonus(levels):
    return 1 + VALUE_STEP * levels["value"]


def luck_bonus(levels):
    return 1 + LUCK_STEP * levels["lucky"]


def combo_bonus(levels):
    return COMBO_STEP * levels["combo"]


def bounty_bonus(levels):
    return 1 + BOUNTY_STEP * levels["bounty"]


def owned_count(levels):
    return sum(levels.values())


def total_levels():
    return sum(CAPS.values())
