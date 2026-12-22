import pygame
from settings import *


class Bean:
    def __init__(self, x, y, screen):
        self.score = 0
        self.screen = screen

        self.img = self.load_bean('../IMG/coffee/coffee bean.png')
        self.gold_bean = self.load_bean('../IMG/coffee/gold.png')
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

    def load_bean(self, path, size=(50, 50)):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size)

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
        text_surface = self.FONT.render(f"BEAN SCORE: {self.score}", False, (255, 255, 255))
        self.screen.blit(text_surface, self.text_pos)