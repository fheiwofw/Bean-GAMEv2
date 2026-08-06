import pygame
from settings import *


class Bean():
    def __init__(self, x, y, screen):
        self.score = 0

        self.screen = screen
        self.is_rainbow = False
        self.rainbow_bean = pygame.image.load('../IMG/coffee/rainbow.png').convert_alpha()
        self.rainbow_bean = pygame.transform.smoothscale(self.rainbow_bean, (50,50))
        self.rainbow_chance = 0.2
        self.trap_checked = False

        self.legendary_bean = pygame.image.load('../IMG/coffee/legendary.png').convert_alpha()
        self.legendary_bean = pygame.transform.smoothscale(self.legendary_bean, (50, 50))
        self.is_legendary = False
        self.legendary_chance = 0.01  # 1%

        self.gold_bean = pygame.image.load('../IMG/coffee/gold.png').convert_alpha()
        self.gold_bean = pygame.transform.smoothscale(self.gold_bean, (50, 50))
        self.is_gold = False
        self.gold_chance = 0.1

        self.FONT = pygame.font.SysFont("slkscr", 40)
        self.img = pygame.image.load('../IMG/coffee/coffee bean.png')
        self.img = pygame.transform.smoothscale(self.img, (50, 50))
        self.rect = self.img.get_rect(topleft=(x, y))
        self.text_pos = (10, 10)

        self.is_trap = False
        self.triggered = False

    def draw(self):
        self.screen.blit(self.img, self.rect.topleft)

    def draw_score(self):
        text_surface = self.FONT.render(f"BEAN SCORE: {self.score}", False, (255, 255, 255))
        self.screen.blit(text_surface, (10, 10))