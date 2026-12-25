import pygame
import polish

from settings import *


GOLD_RAMP = ((54, 32, 4), (140, 100, 20), (228, 180, 54), (255, 236, 160))


def ramp_color(ramp, level):
    spot = level / 255 * (len(ramp) - 1)
    low = min(int(spot), len(ramp) - 2)
    share = spot - low
    dark, light = ramp[low], ramp[low + 1]

    return tuple(int(dark[i] + (light[i] - dark[i]) * share) for i in range(3))


class Bean:
    def __init__(self, x, y, screen):
        self.score = 0
        self.screen = screen

        self.img = self.load_bean('../IMG/coffee/coffee bean.png')
        self.gold_bean = self.recolor(self.img, GOLD_RAMP)
        self.rainbow_bean = self.load_bean('../IMG/coffee/rainbow.png')
        self.legendary_bean = self.load_bean('../IMG/coffee/legendary.png')
        self.crate_bean = self.load_bean('../IMG/Crates/bean_crate.png', (64, 64))
        self.heart_crate = self.build_heart_crate()

        self.is_gold = False
        self.is_rainbow = False
        self.is_legendary = False
        self.is_crate_bean = False
        self.is_heart_crate = False

        self.gold_chance = 0.1
        self.rainbow_chance = 0.2
        self.legendary_chance = 0.01
        self.crate_bean_chance = 0.125
        self.heart_crate_chance = 0.05

        self.is_trap = False
        self.triggered = False
        self.trap_checked = False

        self.FONT = pygame.font.SysFont("slkscr", 40)
        self.rect = self.img.get_rect(topleft=(x, y))
        self.text_pos = (10, 10)
        self.shown = 0.0
        self.pop = 0.0
        self.last_score = 0

    def load_bean(self, path, size=(50, 50)):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size)

    def recolor(self, source, ramp):
        """The same bean in another colour, pixel for pixel.

        gold.png was drawn at a different size and shape, so it landed at
        38x45 against the normal bean's 42x48 and read as a pale brown rather
        than gold. Mapping the normal bean's own shading through a ramp keeps
        the silhouette and the outline weight identical.
        """
        tinted = source.copy()
        shades = {}
        darkest, lightest = 255, 0

        for x in range(tinted.get_width()):
            for y in range(tinted.get_height()):
                red, green, blue, alpha = tinted.get_at((x, y))

                if alpha == 0:
                    continue

                level = (red * 299 + green * 587 + blue * 114) // 1000
                shades[(x, y)] = (level, alpha)
                darkest = min(darkest, level)
                lightest = max(lightest, level)

        span = max(1, lightest - darkest)

        for (x, y), (level, alpha) in shades.items():
            spread = (level - darkest) * 255 // span
            tinted.set_at((x, y), (*ramp_color(ramp, spread), alpha))

        return tinted

    def build_heart_crate(self):
        crate = self.crate_bean.copy()
        self.draw_heart(crate, (90, 20, 32), 13)
        self.draw_heart(crate, (235, 60, 80), 11)
        return crate

    def draw_heart(self, surface, color, radius):
        width, height = surface.get_size()
        x = width // 2 - int(radius * 0.8)
        y = height // 2 - int(radius * 0.7)
        span = int(radius * 1.6)

        pygame.draw.circle(surface, color, (x, y), radius)
        pygame.draw.circle(surface, color, (x + span, y), radius)
        pygame.draw.polygon(surface, color, [
            (x - radius, y + int(radius * 0.4)),
            (x + span + radius, y + int(radius * 0.4)),
            (x + span // 2, y + int(radius * 2.4))
        ])

    def become(self, kind, img):
        self.is_gold = kind == "gold"
        self.is_rainbow = kind == "rainbow"
        self.is_legendary = kind == "legendary"
        self.is_trap = kind == "trap"
        self.is_crate_bean = kind == "crate"
        self.is_heart_crate = kind == "heart"
        self.img = img

    def draw(self):
        self.screen.blit(self.img, self.rect.topleft)

    def draw_score(self):
        if self.score != self.last_score:
            self.pop = 1.0
            self.last_score = self.score

        self.shown = polish.approach(self.shown, float(self.score), 0.2)
        self.pop = polish.approach(self.pop, 0.0, 0.12)

        label = self.FONT.render(f"BEAN SCORE: {int(round(self.shown))}", False,
                                 polish.mix((255, 255, 255), (255, 236, 150), self.pop))

        plate = pygame.Rect(self.text_pos[0] - 10, self.text_pos[1] - 6,
                            label.get_width() + 24, label.get_height() + 12)

        polish.drop(self.screen, plate, (16, 26, 16), 4, 9)
        polish.plate(self.screen, plate, (32, 46, 31),
                     polish.mix((126, 176, 120), (255, 226, 130), self.pop),
                     radius=9, width=2)

        lift = int(self.pop * 3)
        self.screen.blit(label, (self.text_pos[0] + 2, self.text_pos[1] - lift))