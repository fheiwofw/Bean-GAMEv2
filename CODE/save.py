import json
import os

SAVE_FILE = "savegame.json"


def load_data():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)

    except FileNotFoundError:
        return {}


def save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
              used_codes, current_world, water_unlocked, fire_unlocked,
              collected_beans, moon_unlocked=False):

    data = {
        "score": bean.score,

        "speed_level": speed_level,
        "auto_collect_owned": auto_collect_owned,
        "trap_reduction": trap_reduction,
        "trap_chance": trap_chance,

        "used_codes": used_codes,

        "current_world": current_world,
        "water_unlocked": water_unlocked,
        "fire_unlocked": fire_unlocked,
        "moon_unlocked": moon_unlocked,

        "collected_beans": collected_beans
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)


def reset_save():

    data = {
        "score": 0,

        "speed_level": 0,
        "auto_collect_owned": False,
        "trap_reduction": 0,
        "trap_chance": 0.15,

        "used_codes": [],

        "current_world": "earth",
        "water_unlocked": False,
        "fire_unlocked": False,
        "moon_unlocked": False,

        "collected_beans": {
            "normal": False,
            "gold": False,
            "rainbow": False,
            "legendary": False
        }
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)