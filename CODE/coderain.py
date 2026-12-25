import random

import pygame


GLYPHS = "0101010101ABCDEF01<>/\\|[]{}*+=#%&01"

CELL = 18
SPACING = 17
GLYPH_SIZE = 16

TIERS = (
    (0.55, (36, 118, 52)),
    (0.80, (62, 182, 84)),
    (1.00, (128, 255, 150)),
)

BASE_SPEED = 620
SPEED_SPREAD = 520
BRIGHT_RUN = (3, 7)
BRIGHT = (205, 255, 210)
REFRESH_EVERY = 7


class CodeRain:
    """Green machine code falling forever. Each column is a pre-rendered strip
    that tiles against itself, so the stream can never show a gap or a seam."""

    def __init__(self, size, spacing=SPACING, alpha=None, hurry=1.0):
        self.width, self.height = size
        self.alpha = alpha
        self.hurry = hurry

        self.font = pygame.font.SysFont("slkscr", GLYPH_SIZE)

        # Cells must be at least as tall as a rendered glyph and the strip an
        # exact multiple of them, or the tile joint cuts a glyph in half.
        self.cell = max(CELL, self.font.get_height())
        self.rows = self.height // self.cell + 6
        self.strip_height = self.rows * self.cell

        self.glyphs = self.render_glyphs()
        self.spacing = max(spacing, self.font.size("0")[0] + 1)
        self.count = max(1, self.width // self.spacing + 1)
        self.columns = [self.build_column(index) for index in range(self.count)]
        self.next_refresh = 0
        self.ticks = 0

    def render_glyphs(self):
        shades = [shade for _, shade in TIERS] + [BRIGHT]
        cache = {}

        for shade in shades:
            for glyph in set(GLYPHS):
                cache[(glyph, shade)] = self.font.render(glyph, False, shade)

        return cache

    def build_strip(self, shade):
        flags = pygame.SRCALPHA if self.alpha is not None else 0
        strip = pygame.Surface((self.spacing, self.strip_height), flags)

        if self.alpha is None:
            strip.fill((0, 0, 0))

        bright_left = 0

        for row in range(self.rows):
            if bright_left > 0:
                tone = BRIGHT
                bright_left -= 1
            elif random.random() < 0.06:
                tone = BRIGHT
                bright_left = random.randint(*BRIGHT_RUN)
            else:
                tone = shade

            art = self.glyphs[(random.choice(GLYPHS), tone)]
            strip.blit(art, (1, row * self.cell))

        if self.alpha is not None:
            strip.set_alpha(self.alpha)

        return strip

    def build_column(self, index):
        depth, shade = random.choice(TIERS)

        return {
            "x": index * self.spacing,
            "y": random.uniform(0, self.strip_height),
            "speed": (BASE_SPEED + random.uniform(0, SPEED_SPREAD)) * depth * self.hurry,
            "shade": shade,
            "strip": self.build_strip(shade),
        }

    def update(self, dt):
        for column in self.columns:
            column["y"] = (column["y"] + column["speed"] * dt) % self.strip_height

        self.ticks += 1

        if self.ticks >= self.next_refresh:
            self.next_refresh = self.ticks + REFRESH_EVERY
            column = self.columns[random.randrange(self.count)]
            column["strip"] = self.build_strip(column["shade"])

    def draw(self, screen):
        for column in self.columns:
            top = int(column["y"])
            screen.blit(column["strip"], (column["x"], top - self.strip_height))
            screen.blit(column["strip"], (column["x"], top))
