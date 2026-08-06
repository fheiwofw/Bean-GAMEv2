import json
from settings import *
SAVE_FILE = "savegame.json"

def load_data():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance):
    data = {
        "score": bean.score,
        "speed_level": speed_level,
        "auto_collect_owned": auto_collect_owned,
        "trap_reduction": trap_reduction,
        "trap_chance": trap_chance
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)

def reset_save():
    if os.path.exists(SAVE_FILE):
        os.remove(SAVE_FILE)