import json
import os

# Resolve the save file next to THIS file, not the current working directory,
# so the game finds its save no matter where you launch it from.
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "savegame.json")

MAX_LEADERBOARD_ENTRIES = 10

DEFAULT_MUSIC = "music.mp3"


def load_data():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)

    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
              used_codes, current_world, water_unlocked, fire_unlocked,
              collected_beans, moon_unlocked=False, end_unlocked=False):

    # Start from what's already on disk so keys we don't manage here
    # (leaderboard, player_name, best_score) are not wiped out.
    data = load_data()

    data.update({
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
        "end_unlocked": end_unlocked,

        "collected_beans": collected_beans
    })

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)


def reset_save(keep_leaderboard=False, keep_name=False):
    """Wipe the save.

    Clears the leaderboard and the player name unless told otherwise -- a
    reset is a fresh start, so the game asks who you are again afterwards.
    """
    old = load_data()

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
        "end_unlocked": False,

        "collected_beans": {
            "normal": False,
            "gold": False,
            "rainbow": False,
            "legendary": False
        },

        "music_choice": DEFAULT_MUSIC,

        # RESET SAVE means reset -- the board goes too.
        "leaderboard": old.get("leaderboard", []) if keep_leaderboard else [],

        # Cleared, so main.py prompts for a new name after the reset.
        "player_name": old.get("player_name", "") if keep_name else "",
        "best_score": 0
    }

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)


# ---------------------------------------------------------------- leaderboard

def load_leaderboard():
    """Return the saved score list, highest first."""
    entries = load_data().get("leaderboard", [])

    # Defend against a hand-edited or older save file.
    clean = []
    for e in entries:
        if isinstance(e, dict) and "score" in e:
            clean.append({
                "name": str(e.get("name", "???"))[:12],
                "score": int(e.get("score", 0))
            })

    clean.sort(key=lambda e: e["score"], reverse=True)
    return clean[:MAX_LEADERBOARD_ENTRIES]


def submit_score(name, score):
    """Add a score to the leaderboard. One row per name -- keeps their best.

    Returns the placing (1 = first place), or None if it didn't make the list.
    """
    score = int(score)

    if score <= 0:
        return None

    name = (str(name).strip() or "PLAYER")[:12].upper()

    entries = load_leaderboard()

    # If this player already has a row, only keep their better score.
    existing = next((e for e in entries if e["name"] == name), None)

    if existing:
        if score <= existing["score"]:
            return None
        existing["score"] = score
    else:
        entries.append({"name": name, "score": score})

    entries.sort(key=lambda e: e["score"], reverse=True)
    entries = entries[:MAX_LEADERBOARD_ENTRIES]

    data = load_data()
    data["leaderboard"] = entries

    # Only bump best_score if this was the save-file owner's own run --
    # submitting a friend's score shouldn't rename the player or claim
    # their score as this save's personal best.
    if name == str(data.get("player_name", "")).upper():
        data["best_score"] = max(int(data.get("best_score", 0)), score)

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)

    if not any(e["name"] == name and e["score"] == score for e in entries):
        return None

    return next(
        i + 1 for i, e in enumerate(entries)
        if e["name"] == name and e["score"] == score
    )


def get_player_name():
    return load_data().get("player_name", "")


def save_player_name(name):
    data = load_data()
    data["player_name"] = (str(name).strip() or "PLAYER")[:12].upper()

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)


def rename_player(new_name):
    """Change the player's name and carry their leaderboard row over with it.

    Fixes typos properly -- without this the misspelled name would sit on
    the board forever and the next run would add a second row.
    """
    new_name = (str(new_name).strip() or "PLAYER")[:12].upper()

    data = load_data()
    old_name = str(data.get("player_name", "")).upper()

    if old_name == new_name:
        data["player_name"] = new_name
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f, indent=4)
        return new_name

    entries = load_leaderboard()

    old_row = next((e for e in entries if e["name"] == old_name), None)
    clash = next((e for e in entries if e["name"] == new_name), None)

    if old_row:
        if clash and clash is not old_row:
            # Renaming onto a name already on the board -- keep the better
            # score and drop the duplicate row.
            clash["score"] = max(clash["score"], old_row["score"])
            entries.remove(old_row)
        else:
            old_row["name"] = new_name

    entries.sort(key=lambda e: e["score"], reverse=True)

    data["leaderboard"] = entries[:MAX_LEADERBOARD_ENTRIES]
    data["player_name"] = new_name

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)

    return new_name


def get_best_score():
    return int(load_data().get("best_score", 0))


def set_best_score(score):
    data = load_data()
    data["best_score"] = max(int(data.get("best_score", 0)), int(score))

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)


# --------------------------------------------------------------------- music

def get_music_choice():
    """Filename of the chosen track, or "" for no music."""
    data = load_data()

    if "music_choice" not in data:
        return DEFAULT_MUSIC

    return str(data.get("music_choice", ""))


def set_music_choice(filename):
    data = load_data()
    data["music_choice"] = str(filename) if filename else ""

    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)