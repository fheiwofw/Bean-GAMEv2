import json
import os

import pygame
from settings import *


WEAPONS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weapons.json')
DEFAULT_WEAPON = "pistol"

WEAPONS = [
    {
        "key": "pistol",
        "name": "PISTOL",
        "perk": "NOTHING SPECIAL",
        "blurb": "THE ONE YOU START WITH",
        "damage": 1.0,
        "cooldown": 1.0,
        "cost": 0,
        "tint": (120, 128, 145),
    },
    {
        "key": "ak47",
        "name": "AK-47",
        "perk": "ONE SHOT KILLS",
        "blurb": "SIX TIMES THE DAMAGE, SLOWER",
        "damage": 6.0,
        "cooldown": 1.8,
        "cost": 1500,
        "tint": (165, 110, 55),
    },
    {
        "key": "minigun",
        "name": "MINIGUN",
        "perk": "SUPER SUPER FAST",
        "blurb": "FIVE TIMES THE RATE, WEAK SHOTS",
        "damage": 0.5,
        "cooldown": 0.2,
        "cost": 2500,
        "tint": (150, 155, 170),
    },
]


def weapon_by_key(key):
    for weapon in WEAPONS:
        if weapon["key"] == key:
            return weapon

    return WEAPONS[0]


def load_state():
    state = {"weapon": DEFAULT_WEAPON, "owned": [DEFAULT_WEAPON]}

    try:
        with open(WEAPONS_FILE) as handle:
            stored = json.load(handle)
    except (OSError, ValueError):
        return state

    owned = [key for key in stored.get("owned", []) if weapon_by_key(key)["key"] == key]

    if DEFAULT_WEAPON not in owned:
        owned.append(DEFAULT_WEAPON)

    state["owned"] = owned
    state["weapon"] = stored.get("weapon", DEFAULT_WEAPON)

    if state["weapon"] not in owned:
        state["weapon"] = DEFAULT_WEAPON

    return state


def save_state(state):
    with open(WEAPONS_FILE, 'w') as handle:
        json.dump(state, handle)


def clear_state():
    state = {"weapon": DEFAULT_WEAPON, "owned": [DEFAULT_WEAPON]}
    save_state(state)
    return state


def damage_mult(state):
    return weapon_by_key(state["weapon"])["damage"]


def cooldown_mult(state):
    return weapon_by_key(state["weapon"])["cooldown"]


def weapon_name(state):
    return weapon_by_key(state["weapon"])["name"]


def draw_pistol(screen, rect, tint):
    metal = tint
    dark = tuple(max(c - 55, 0) for c in tint)
    cx, cy = rect.center

    pygame.draw.rect(screen, metal, (cx - 55, cy - 14, 96, 24), border_radius=4)
    pygame.draw.rect(screen, dark, (cx - 55, cy - 14, 96, 24), 2, border_radius=4)
    pygame.draw.rect(screen, dark, (cx + 36, cy - 8, 26, 12), border_radius=3)
    pygame.draw.polygon(screen, (70, 62, 58),
                        [(cx - 44, cy + 10), (cx - 14, cy + 10),
                         (cx - 20, cy + 56), (cx - 50, cy + 52)])
    pygame.draw.arc(screen, dark, (cx - 26, cy + 4, 40, 34), 3.6, 6.1, 4)


def draw_ak(screen, rect, tint):
    wood = tint
    dark = (62, 58, 56)
    cx, cy = rect.center

    pygame.draw.polygon(screen, wood,
                        [(cx - 112, cy - 2), (cx - 62, cy - 10),
                         (cx - 62, cy + 14), (cx - 108, cy + 22)])
    pygame.draw.rect(screen, dark, (cx - 64, cy - 12, 74, 26), border_radius=3)
    pygame.draw.rect(screen, wood, (cx + 8, cy - 9, 46, 18), border_radius=3)
    pygame.draw.rect(screen, dark, (cx + 52, cy - 5, 62, 11), border_radius=3)
    pygame.draw.rect(screen, dark, (cx + 104, cy - 16, 8, 14))

    pygame.draw.polygon(screen, dark,
                        [(cx - 34, cy + 13), (cx + 2, cy + 13),
                         (cx + 12, cy + 56), (cx - 20, cy + 60)])
    pygame.draw.polygon(screen, (92, 86, 82),
                        [(cx - 28, cy + 18), (cx - 2, cy + 18),
                         (cx + 6, cy + 50), (cx - 16, cy + 52)])

    pygame.draw.arc(screen, dark, (cx - 46, cy + 8, 34, 30), 3.6, 6.1, 4)
    pygame.draw.circle(screen, (235, 200, 120), (cx - 56, cy + 1), 3)


def draw_minigun(screen, rect, tint):
    metal = tint
    dark = (64, 68, 80)
    cx, cy = rect.center

    pygame.draw.rect(screen, dark, (cx - 96, cy - 26, 56, 52), border_radius=8)
    pygame.draw.rect(screen, metal, (cx - 90, cy - 18, 20, 36), border_radius=4)

    for index in range(5):
        offset = -22 + index * 11
        shade = metal if index % 2 == 0 else tuple(max(c - 35, 0) for c in metal)
        pygame.draw.rect(screen, shade, (cx - 44, cy + offset - 3, 120, 9), border_radius=3)
        pygame.draw.rect(screen, dark, (cx - 44, cy + offset - 3, 120, 9), 1, border_radius=3)

    pygame.draw.circle(screen, dark, (cx - 44, cy), 26)
    pygame.draw.circle(screen, metal, (cx - 44, cy), 26, 3)
    pygame.draw.circle(screen, (235, 180, 70), (cx - 44, cy), 7)

    pygame.draw.rect(screen, dark, (cx - 86, cy + 24, 18, 34), border_radius=4)


DRAWERS = {"pistol": draw_pistol, "ak47": draw_ak, "minigun": draw_minigun}


class WeaponScreen:
    def __init__(self, screen, bean, state):
        self.screen = screen
        self.bean = bean
        self.state = state
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("slkscr", 50)
        self.name_font = pygame.font.SysFont("slkscr", 34)
        self.font = pygame.font.SysFont("slkscr", 22)
        self.small_font = pygame.font.SysFont("slkscr", 18)

        self.cards = []
        for index, weapon in enumerate(WEAPONS):
            self.cards.append((pygame.Rect(60 + index * 390, 170, 360, 400), weapon))

        self.back = pygame.Rect(40, 620, 160, 50)
        self.notice = 0

    def owned(self, weapon):
        return weapon["key"] in self.state["owned"]

    def equipped(self, weapon):
        return weapon["key"] == self.state["weapon"]

    def pick(self, weapon):
        if self.owned(weapon):
            click_sound.play()
            self.state["weapon"] = weapon["key"]
            save_state(self.state)
            return

        if self.bean.score < weapon["cost"]:
            self.notice = 90
            return

        click_sound.play()
        self.bean.score -= weapon["cost"]
        self.state["owned"].append(weapon["key"])
        self.state["weapon"] = weapon["key"]
        save_state(self.state)

    def run(self):
        while True:
            self.draw()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return self.state

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.back.collidepoint(event.pos):
                        click_sound.play()
                        return self.state

                    for rect, weapon in self.cards:
                        if rect.collidepoint(event.pos):
                            self.pick(weapon)

            pygame.display.flip()
            self.clock.tick(60)

    def draw(self):
        self.screen.fill((32, 34, 44))

        title = self.title_font.render("PICK YOUR GUN", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 60))

        beans = self.font.render(f"BEANS: {self.bean.score}", False, (180, 255, 180))
        self.screen.blit(beans, (self.width // 2 - beans.get_width() // 2, 125))

        mouse = pygame.mouse.get_pos()

        for rect, weapon in self.cards:
            self.draw_card(rect, weapon, mouse)

        back_color = (90, 90, 90) if self.back.collidepoint(mouse) else (60, 60, 60)
        pygame.draw.rect(self.screen, back_color, self.back, border_radius=12)
        pygame.draw.rect(self.screen, (255, 255, 255), self.back, 2, border_radius=12)

        label = self.font.render("BACK", False, (255, 255, 255))
        self.screen.blit(label, (self.back.centerx - label.get_width() // 2,
                                 self.back.centery - label.get_height() // 2))

        if self.notice > 0:
            self.notice -= 1
            warn = self.font.render("NOT ENOUGH BEANS", False, (250, 170, 170))
            self.screen.blit(warn, (self.width // 2 - warn.get_width() // 2, 596))

    def draw_card(self, rect, weapon, mouse):
        equipped = self.equipped(weapon)
        owned = self.owned(weapon)

        if equipped:
            base = (46, 88, 58)
        elif owned:
            base = (48, 52, 66)
        else:
            base = (44, 44, 52)

        if rect.collidepoint(mouse):
            base = tuple(min(c + 20, 255) for c in base)

        pygame.draw.rect(self.screen, base, rect, border_radius=18)
        pygame.draw.rect(self.screen,
                         (255, 235, 140) if equipped else (210, 215, 230),
                         rect, 4 if equipped else 2, border_radius=18)

        name = self.name_font.render(weapon["name"], False, (255, 255, 255))
        self.screen.blit(name, (rect.centerx - name.get_width() // 2, rect.y + 26))

        art = pygame.Rect(rect.x, rect.y + 110, rect.width, 120)
        DRAWERS[weapon["key"]](self.screen, art, weapon["tint"])

        perk = self.font.render(weapon["perk"], False, (255, 225, 120))
        self.screen.blit(perk, (rect.centerx - perk.get_width() // 2, rect.y + 248))

        blurb = self.small_font.render(weapon["blurb"], False, (205, 215, 235))
        self.screen.blit(blurb, (rect.centerx - blurb.get_width() // 2, rect.y + 282))

        if equipped:
            status, color = "EQUIPPED", (170, 255, 180)
        elif owned:
            status, color = "CLICK TO EQUIP", (215, 225, 245)
        else:
            status, color = f"BUY  {weapon['cost']}", (255, 215, 150)

        text = self.font.render(status, False, color)
        self.screen.blit(text, (rect.centerx - text.get_width() // 2, rect.bottom - 54))


def run_weapon_screen(screen, bean, state):
    return WeaponScreen(screen, bean, state).run()