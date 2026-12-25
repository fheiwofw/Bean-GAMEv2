import pygame


# Change a hotkey here and both the overworld and the boss fights follow.
# b and m are taken by the shop and the menu, so the abilities sit on z/x/c.
ABILITIES = [
    {"key": "superkill", "name": "SUPER KILL", "hotkey": "Z", "code": pygame.K_z,
     "cooldown": 25 * 60, "duration": 0, "color": (232, 72, 72)},
    {"key": "freeze", "name": "FREEZE", "hotkey": "X", "code": pygame.K_x,
     "cooldown": 20 * 60, "duration": 6 * 60, "color": (95, 190, 240)},
    {"key": "shield", "name": "SHIELD", "hotkey": "C", "code": pygame.K_c,
     "cooldown": 30 * 60, "duration": 8 * 60, "color": (242, 208, 92)},
]

BOX_W = 150
BOX_H = 54
BOX_GAP = 10


def ability_by_key(key):
    for ability in ABILITIES:
        if ability["key"] == key:
            return ability

    return None


def ability_for_keypress(code):
    for ability in ABILITIES:
        if ability["code"] == code:
            return ability["key"]

    return None


class Abilities:
    def __init__(self, screen):
        self.screen = screen
        self.cooldowns = {ability["key"]: 0 for ability in ABILITIES}
        self.timers = {ability["key"]: 0 for ability in ABILITIES}
        self.font = pygame.font.SysFont("slkscr", 18)

        # The bar is drawn every frame in both the overworld and Shrekboger.
        # Re-rendering six text surfaces a frame for strings that barely change
        # is the same waste floating_text.py was rewritten to remove.
        self.names = {ability["key"]: self.font.render(ability["name"], False,
                                                       (255, 255, 255))
                      for ability in ABILITIES}
        self.labels = {}

    def reset(self):
        for key in self.cooldowns:
            self.cooldowns[key] = 0
            self.timers[key] = 0

    def tick(self):
        for key in self.cooldowns:
            if self.cooldowns[key] > 0:
                self.cooldowns[key] -= 1

            if self.timers[key] > 0:
                self.timers[key] -= 1

    def ready(self, key):
        return self.cooldowns[key] <= 0

    def is_active(self, key):
        return self.timers[key] > 0

    def trigger(self, key):
        if not self.ready(key):
            return False

        ability = ability_by_key(key)
        self.cooldowns[key] = ability["cooldown"]
        self.timers[key] = ability["duration"]
        return True

    def width(self):
        return len(ABILITIES) * BOX_W + (len(ABILITIES) - 1) * BOX_GAP

    def draw(self, x, y):
        for index, ability in enumerate(ABILITIES):
            self.draw_box(pygame.Rect(x + index * (BOX_W + BOX_GAP), y, BOX_W, BOX_H), ability)

    def draw_box(self, rect, ability):
        key = ability["key"]
        active = self.is_active(key)
        ready = self.ready(key)

        if active:
            base = tuple(min(c + 30, 255) for c in ability["color"])
        elif ready:
            base = tuple(c // 2 for c in ability["color"])
        else:
            base = (46, 46, 52)

        pygame.draw.rect(self.screen, base, rect, border_radius=8)
        pygame.draw.rect(self.screen, ability["color"] if ready else (90, 90, 96),
                         rect, 2, border_radius=8)

        if not ready:
            share = self.cooldowns[key] / ability["cooldown"]
            veil = pygame.Rect(rect.x, rect.y, rect.width, int(rect.height * share))
            pygame.draw.rect(self.screen, (22, 22, 26), veil, border_radius=8)
            pygame.draw.rect(self.screen, (90, 90, 96), rect, 2, border_radius=8)

        name = self.names[key]
        self.screen.blit(name, (rect.centerx - name.get_width() // 2, rect.y + 8))

        if active:
            label = f"{self.timers[key] // 60 + 1}s LEFT"
        elif ready:
            label = f"PRESS {ability['hotkey']}"
        else:
            label = f"{self.cooldowns[key] // 60 + 1}s"

        text = self.label_art(label, ready or active)
        self.screen.blit(text, (rect.centerx - text.get_width() // 2, rect.y + 30))

    def label_art(self, label, lit):
        """Only a few dozen of these ever exist -- one per countdown second."""
        if (label, lit) not in self.labels:
            color = (235, 235, 240) if lit else (170, 170, 180)
            self.labels[(label, lit)] = self.font.render(label, False, color)

        return self.labels[(label, lit)]