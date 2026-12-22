import json
import math
import os


UPGRADES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'upgrades.json')

BASE_GRENADES = 5
BASE_HEARTS = 5
BASE_MAGNET = 2
BASE_COOLDOWN = 18
BASE_DAMAGE = 1
BASE_GUNS = 1

MIN_COOLDOWN = 2
COOLDOWN_STEP = 1.6
SPREAD_PER_GUN = 20

# None means the level has no ceiling -- keep buying forever.
MAX_LEVELS = {
    "grenade_level": 3,
    "heart_level": 3,
    "magnet_level": 3,
    "fire_level": 10,
    "damage_level": 5,
    "gun_level": None,
    "autoshoot_level": 1,
    "ability_level": 1,
}

DEFAULTS = {key: 0 for key in MAX_LEVELS}


def load_upgrades():
    levels = dict(DEFAULTS)

    try:
        with open(UPGRADES_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return levels

    for key, cap in MAX_LEVELS.items():
        level = max(0, int(stored.get(key, 0)))
        levels[key] = level if cap is None else min(level, cap)

    return levels


def save_upgrades(levels):
    with open(UPGRADES_FILE, 'w') as handle:
        json.dump(levels, handle)


def clear_upgrades():
    levels = dict(DEFAULTS)
    save_upgrades(levels)
    return levels


def can_upgrade(levels, key):
    cap = MAX_LEVELS[key]
    return cap is None or levels[key] < cap


def max_grenades(levels):
    return BASE_GRENADES + levels["grenade_level"]


def max_hearts(levels):
    return BASE_HEARTS + levels["heart_level"]


def magnet_speed(levels):
    return BASE_MAGNET + levels["magnet_level"]


def fire_cooldown(levels):
    return max(MIN_COOLDOWN, round(BASE_COOLDOWN - levels["fire_level"] * COOLDOWN_STEP))


def bullet_damage(levels):
    return BASE_DAMAGE + levels["damage_level"]


def gun_count(levels):
    return BASE_GUNS + levels["gun_level"]


def auto_shoot_owned(levels):
    return levels["autoshoot_level"] > 0


def abilities_owned(levels):
    return levels["ability_level"] > 0


def spread_angles(base, guns, full_circle=False):
    """Fan `guns` directions around `base`, widening as guns are added."""
    if guns <= 1 and not full_circle:
        return [base]

    arc = 360 if full_circle else min(360, SPREAD_PER_GUN * (guns - 1))

    if arc >= 360:
        step = math.tau / guns
        return [base + index * step for index in range(guns)]

    spread = math.radians(arc)
    return [base - spread / 2 + spread * index / (guns - 1) for index in range(guns)]