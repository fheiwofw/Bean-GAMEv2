import json
import os


REBIRTH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rebirth.json')
REBIRTH_FACTOR = 4
MAX_REBIRTHS = 5
REBIRTH_BASE_COST = 200


def load_rebirths():
    try:
        with open(REBIRTH_FILE) as handle:
            return int(json.load(handle).get("rebirths", 0))
    except (OSError, ValueError, AttributeError):
        return 0


def save_rebirths(count):
    with open(REBIRTH_FILE, 'w') as handle:
        json.dump({"rebirths": count}, handle)


def add_rebirth():
    count = load_rebirths() + 1
    save_rebirths(count)
    return count


def clear_rebirths():
    save_rebirths(0)


def rebirth_bonus(count):
    return REBIRTH_FACTOR ** count


def rebirth_cost(count):
    return REBIRTH_BASE_COST * (count + 1)


def maxed_out(count):
    return count >= MAX_REBIRTHS