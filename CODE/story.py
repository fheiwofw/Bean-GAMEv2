import json
import os


STORY_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'story.json')

GOOBER_GOAL = 1000
ENDING_KEYS = ("victory", "give_up", "goobers", "gun_stolen", "boss")

FRESH = {
    "intro_seen": False,
    "arrival_seen": False,
    "shrekboger_unlocked": False,
    "goobers": 0,
    "endings": [],
}


def fresh_state():
    state = dict(FRESH)
    state["endings"] = []
    return state


def load_state():
    state = fresh_state()

    try:
        with open(STORY_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return state

    if not isinstance(stored, dict):
        return state

    for key in ("intro_seen", "arrival_seen", "shrekboger_unlocked"):
        state[key] = bool(stored.get(key, False))

    try:
        state["goobers"] = max(0, min(GOOBER_GOAL, int(stored.get("goobers", 0))))
    except (TypeError, ValueError):
        state["goobers"] = 0

    found = stored.get("endings", [])

    if isinstance(found, list):
        state["endings"] = [key for key in ENDING_KEYS if key in found]

    return state


def save_state(state):
    with open(STORY_FILE, 'w') as handle:
        json.dump(state, handle)


def clear_state():
    state = fresh_state()
    save_state(state)
    return state


def mark_seen(state, key):
    state[key] = True
    save_state(state)


def unlock(state):
    if not state["shrekboger_unlocked"]:
        state["shrekboger_unlocked"] = True
        save_state(state)


def set_goobers(state, count):
    state["goobers"] = max(0, min(GOOBER_GOAL, int(count)))
    save_state(state)


def clear_run(state):
    state["goobers"] = 0
    save_state(state)


def discover(state, key):
    if key in ENDING_KEYS and key not in state["endings"]:
        state["endings"].append(key)

    save_state(state)


def found(state, key):
    return key in state["endings"]


def discovered_count(state):
    return len(state["endings"])
