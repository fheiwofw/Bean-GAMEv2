import json
import math
import os

import pygame


_HERE = os.path.dirname(os.path.abspath(__file__))
ART_ROOT = os.path.join(_HERE, '..', 'IMG')
GEAR_FILE = os.path.join(_HERE, 'gear.json')

SAVE_EVERY = 25
SWING_FRAMES = 14
WORLD_SCALE = 3
FIGHT_SCALE = 2
TURN_STEP = 5
FACE_STEPS = 10
SHIELD_SCALE = 2
SHIELD_ACROSS = 0.16
SHIELD_DOWN = 0.20
SHIELD_STANDOFF = 8
SHIELD_EDGE_ON = 0.3

DEFAULT_MELEE = "short"
DEFAULT_SHIELD = "buckler"

MELEE = [
    {"key": "short", "name": "SHORT SWORD", "art": "Default.png",
     "perk": "NOTHING FANCY", "blurb": "NEVER WEARS OUT",
     "damage": 2, "cooldown": 30, "reach": 95, "arc": 120,
     "uses": None, "cost": 0},
    {"key": "quick", "name": "QUICK BLADE", "art": "fastweak.png",
     "perk": "FAST BUT WEAK", "blurb": "FIVE SWINGS A SECOND",
     "damage": 1, "cooldown": 12, "reach": 90, "arc": 100,
     "uses": 400, "cost": 900},
    {"key": "scythe", "name": "SCYTHE", "art": "long.png",
     "perk": "LONG REACH", "blurb": "HITS FROM FURTHER OUT",
     "damage": 2, "cooldown": 36, "reach": 155, "arc": 150,
     "uses": 220, "cost": 1400},
    {"key": "great", "name": "GREAT BLADE", "art": "powerful slow.png",
     "perk": "HUGE DAMAGE, SLOW", "blurb": "SIX DAMAGE A SWING",
     "damage": 6, "cooldown": 70, "reach": 110, "arc": 130,
     "uses": 150, "cost": 2200},
]

SHIELDS = [
    {"key": "buckler", "name": "BUCKLER", "art": "default.png",
     "perk": "BLOCKS THE FRONT", "blurb": "NEVER WEARS OUT",
     "arc": 180, "recover": 40, "uses": None, "cost": 0},
    {"key": "swift", "name": "SWIFT GUARD", "art": "fast.png",
     "perk": "QUICK RECOVERY", "blurb": "BACK UP ALMOST AT ONCE",
     "arc": 160, "recover": 15, "uses": 60, "cost": 1100},
    {"key": "bulwark", "name": "BULWARK", "art": "slow.png",
     "perk": "TAKES A BEATING", "blurb": "WIDE, BUT SLOW TO RESET",
     "arc": 220, "recover": 75, "uses": 140, "cost": 1600},
    {"key": "aegis", "name": "AEGIS", "art": "around.png",
     "perk": "BLOCKS ALL ROUND", "blurb": "NO NEED TO FACE THEM",
     "arc": 360, "recover": 45, "uses": 90, "cost": 2600},
]

SLOTS = {
    "melee": {"table": MELEE, "folder": "Melee", "default": DEFAULT_MELEE},
    "shield": {"table": SHIELDS, "folder": "Shield", "default": DEFAULT_SHIELD},
}

_raw = {}
_sprites = {}
_turned = {}
_flashed = {}
_faced = {}


def sprite_path(folder, filename):
    return os.path.join(ART_ROOT, folder, filename)


def raw_sprite(folder, filename):
    if (folder, filename) not in _raw:
        _raw[(folder, filename)] = pygame.image.load(
            sprite_path(folder, filename)).convert_alpha()

    return _raw[(folder, filename)]


def load_sprite(folder, filename, scale):
    if (folder, filename, scale) not in _sprites:
        image = raw_sprite(folder, filename)
        _sprites[(folder, filename, scale)] = pygame.transform.scale(
            image, (image.get_width() * scale, image.get_height() * scale))

    return _sprites[(folder, filename, scale)]


def fit_sprite(folder, filename, box_w, box_h):
    image = raw_sprite(folder, filename)
    scale = max(1, min(box_w // image.get_width(), box_h // image.get_height()))
    return load_sprite(folder, filename, scale)


def flash_sprite(folder, filename, scale, amount=150):
    if (folder, filename, scale, amount) not in _flashed:
        glow = load_sprite(folder, filename, scale).copy()
        glow.fill((amount, amount, amount), special_flags=pygame.BLEND_RGB_ADD)
        _flashed[(folder, filename, scale, amount)] = glow

    return _flashed[(folder, filename, scale, amount)]


def faced_sprite(folder, filename, scale, share):
    step = max(1, min(FACE_STEPS, int(round(share * FACE_STEPS))))

    if (folder, filename, scale, step) not in _faced:
        art = load_sprite(folder, filename, scale)
        width = max(2, round(art.get_width() * step / FACE_STEPS))
        _faced[(folder, filename, scale, step)] = pygame.transform.scale(
            art, (width, art.get_height()))

    return _faced[(folder, filename, scale, step)]


def turned_sprite(folder, filename, scale, degrees, step=TURN_STEP):
    snap = int(round(degrees / step)) * step % 360

    if (folder, filename, scale, snap) not in _turned:
        _turned[(folder, filename, scale, snap)] = pygame.transform.rotate(
            load_sprite(folder, filename, scale), snap)

    return _turned[(folder, filename, scale, snap)]


def slot_art(slot, key, scale=WORLD_SCALE):
    return load_sprite(SLOTS[slot]["folder"], entry(slot, key)["art"], scale)


def entry(slot, key):
    table = SLOTS[slot]["table"]

    for item in table:
        if item["key"] == key:
            return item

    return table[0]


def full_uses(slot, key):
    return entry(slot, key)["uses"]


def fresh_state():
    return {
        "equipped": {name: SLOTS[name]["default"] for name in SLOTS},
        "owned": {name: [SLOTS[name]["default"]] for name in SLOTS},
        "left": {name: {} for name in SLOTS},
    }


def load_state():
    state = fresh_state()

    try:
        with open(GEAR_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return state

    for slot, meta in SLOTS.items():
        keys = [item["key"] for item in meta["table"]]
        owned = [key for key in stored.get("owned", {}).get(slot, []) if key in keys]

        if meta["default"] not in owned:
            owned.append(meta["default"])

        stored_left = stored.get("left", {}).get(slot, {})
        left = {}

        for key in owned:
            cap = full_uses(slot, key)

            if cap is None:
                continue

            try:
                left[key] = min(int(stored_left.get(key, cap)), cap)
            except (TypeError, ValueError):
                left[key] = cap

        for key, remaining in list(left.items()):
            if remaining <= 0:
                left.pop(key)
                owned.remove(key)

        state["owned"][slot] = owned
        state["left"][slot] = left

        choice = stored.get("equipped", {}).get(slot, meta["default"])
        state["equipped"][slot] = choice if choice in owned else meta["default"]

    return state


def save_state(state):
    with open(GEAR_FILE, 'w') as handle:
        json.dump(state, handle)


def clear_state():
    state = fresh_state()
    save_state(state)
    return state


def equipped(state, slot):
    return entry(slot, state["equipped"][slot])


def owns(state, slot, key):
    return key in state["owned"][slot]


def uses_left(state, slot, key=None):
    return state["left"][slot].get(key or state["equipped"][slot])


def buy(state, slot, key):
    item = entry(slot, key)
    state["owned"][slot].append(key)
    state["equipped"][slot] = key

    if item["uses"] is not None:
        state["left"][slot][key] = item["uses"]

    save_state(state)


def equip(state, slot, key):
    state["equipped"][slot] = key
    save_state(state)


def register_use(state, slot):
    key = state["equipped"][slot]
    cap = full_uses(slot, key)

    if cap is None:
        return None

    left = state["left"][slot]
    remaining = left.get(key, cap) - 1
    left[key] = remaining

    if remaining > 0:
        if remaining % SAVE_EVERY == 0:
            save_state(state)

        return None

    left.pop(key, None)

    if key in state["owned"][slot]:
        state["owned"][slot].remove(key)

    state["equipped"][slot] = SLOTS[slot]["default"]
    save_state(state)

    return entry(slot, key)["name"]


def hud_label(state, slot):
    item = equipped(state, slot)
    left = uses_left(state, slot)

    if left is None:
        return item["name"]

    return f"{item['name']}  {left}"


def bearing(origin, target):
    return math.degrees(math.atan2(target[1] - origin[1], target[0] - origin[0]))


def within_arc(facing, towards, arc):
    if arc >= 360:
        return True

    return abs((towards - facing + 180) % 360 - 180) <= arc / 2


class Swing:
    def __init__(self):
        self.timer = 0
        self.anim = 0
        self.angle = 0.0

    def reset(self):
        self.timer = 0
        self.anim = 0

    def tick(self):
        if self.timer > 0:
            self.timer -= 1

        if self.anim > 0:
            self.anim -= 1

    def ready(self):
        return self.timer <= 0

    def in_reach(self, player_rect, foes, weapon):
        px, py = player_rect.center
        reach = weapon["reach"]
        close = []

        for foe in foes:
            pad = max(foe.rect.width, foe.rect.height) / 2
            gap = math.hypot(foe.rect.centerx - px, foe.rect.centery - py)

            if gap <= reach + pad:
                close.append((gap, foe))

        return sorted(close, key=lambda pair: pair[0])

    def strike(self, player_rect, foes, weapon):
        if not self.ready() or not foes:
            return []

        close = self.in_reach(player_rect, foes, weapon)

        if not close:
            return []

        centre = player_rect.center
        facing = bearing(centre, close[0][1].rect.center)
        hits = [foe for _, foe in close
                if within_arc(facing, bearing(centre, foe.rect.center), weapon["arc"])]

        self.timer = weapon["cooldown"]
        self.anim = min(SWING_FRAMES, weapon["cooldown"])
        self.angle = math.radians(facing)

        return hits

    def draw(self, screen, player_rect, state, scale=WORLD_SCALE):
        if self.anim <= 0 or state is None:
            return

        weapon = equipped(state, "melee")
        span = min(SWING_FRAMES, weapon["cooldown"])
        progress = 1 - self.anim / span
        sweep = math.radians(-weapon["arc"] / 2 + weapon["arc"] * progress)
        angle = self.angle + sweep

        px, py = player_rect.center
        hold = weapon["reach"] * 0.45
        spot = (int(px + math.cos(angle) * hold), int(py + math.sin(angle) * hold))

        art = turned_sprite(SLOTS["melee"]["folder"], weapon["art"], scale,
                            -math.degrees(angle) - 90)
        screen.blit(art, art.get_rect(center=spot))


class Block:
    def __init__(self):
        self.recover = 0
        self.up = False
        self.angle = 0.0

    def reset(self):
        self.recover = 0
        self.up = False

    def tick(self, held, angle):
        if self.recover > 0:
            self.recover -= 1

        self.up = held and self.recover <= 0

        if angle is not None:
            self.angle = angle

    def covers(self, player_rect, foe_rect, shield):
        return within_arc(math.degrees(self.angle),
                          bearing(player_rect.center, foe_rect.center),
                          shield["arc"])

    def absorb(self, shield):
        self.recover = shield["recover"]
        self.up = False

    def facing_away(self):
        return math.sin(self.angle) < 0

    def draw_under(self, screen, player_rect, state, scale=WORLD_SCALE):
        if self.up and self.facing_away():
            self.draw(screen, player_rect, state, scale)

    def draw_over(self, screen, player_rect, state, scale=WORLD_SCALE):
        if self.up and not self.facing_away():
            self.draw(screen, player_rect, state, scale)

    def facing(self):
        return SHIELD_EDGE_ON + (1 - SHIELD_EDGE_ON) * abs(math.sin(self.angle))

    def draw(self, screen, player_rect, state, scale=WORLD_SCALE):
        if not self.up or state is None:
            return

        shield = equipped(state, "shield")
        folder = SLOTS["shield"]["folder"]
        art = faced_sprite(folder, shield["art"], min(scale, SHIELD_SCALE), self.facing())

        if shield["arc"] >= 360:
            self.draw_ring(screen, player_rect)

        screen.blit(art, art.get_rect(center=self.hold_point(player_rect)))

    def hold_point(self, player_rect):
        across = player_rect.width * SHIELD_ACROSS
        down = player_rect.height * SHIELD_DOWN
        reach = (abs(math.cos(self.angle)) * across
                 + abs(math.sin(self.angle)) * down
                 + SHIELD_STANDOFF)
        px, py = player_rect.center

        return (int(px + math.cos(self.angle) * reach),
                int(py + math.sin(self.angle) * reach))

    def draw_ring(self, screen, player_rect):
        span = max(player_rect.width, player_rect.height) + 46
        ring = pygame.Surface((span, span), pygame.SRCALPHA)
        pygame.draw.circle(ring, (150, 225, 215, 70), (span // 2, span // 2), span // 2 - 3, 5)
        screen.blit(ring, ring.get_rect(center=player_rect.center))
