import pygame
from settings import *


FIELD_SIZE = 10
TRAP_REVEAL = 90
JITTER_CHANCE = 0.004
BOB_SPEED = 0.07
BOB_HEIGHT = 2

SPAWN_X = (0, 1200)
SPAWN_Y = (0, 650)

VALUES = {
    "normal": 1,
    "gold": 3,
    "rainbow": 5,
    "legendary": 10,
    "trap": -1,
    "crate": 0,
    "heart": 0,
}


class Pickup:
    def __init__(self, kind, image, pos, trap_image=None):
        self.kind = kind
        self.value = VALUES[kind]
        self.disguise = image
        self.trap_image = trap_image
        self.image = image
        self.rect = image.get_rect(topleft=pos)
        self.revealed = False
        self.bob = random.uniform(0, math.tau)

    def reveal(self, close):
        if self.trap_image is None or self.revealed == close:
            return

        self.revealed = close
        self.image = self.trap_image if close else self.disguise

    def draw(self, screen):
        self.bob += BOB_SPEED
        float_y = self.rect.y + int(math.sin(self.bob) * BOB_HEIGHT)
        screen.blit(self.image, (self.rect.x, float_y))


class Field:
    def __init__(self, screen, bean, size=FIELD_SIZE):
        self.screen = screen
        self.bean = bean
        self.size = size
        self.pickups = []

    def random_pos(self):
        return random.randint(*SPAWN_X), random.randint(*SPAWN_Y)

    def make(self, trap_chance, trap_images, want_heart):
        bean = self.bean
        roll = random.random()

        gold_edge = bean.gold_chance
        rainbow_edge = gold_edge + bean.rainbow_chance
        trap_edge = rainbow_edge + trap_chance
        crate_edge = trap_edge + bean.crate_bean_chance
        heart_edge = crate_edge + bean.heart_crate_chance

        pos = self.random_pos()

        if roll < bean.legendary_chance:
            return Pickup("legendary", bean.legendary_bean, pos)

        if roll < gold_edge:
            return Pickup("gold", bean.gold_bean, pos)

        if roll < rainbow_edge:
            return Pickup("rainbow", bean.rainbow_bean, pos)

        if roll < trap_edge:
            return Pickup("trap", bean.img, pos, random.choice(trap_images))

        if roll < crate_edge:
            return Pickup("crate", bean.crate_bean, pos)

        if roll < heart_edge and want_heart:
            return Pickup("heart", bean.heart_crate, pos)

        return Pickup("normal", bean.img, pos)

    def refill(self, trap_chance, trap_images, want_heart, size=None):
        target = self.size if size is None else size

        while len(self.pickups) < target:
            self.pickups.append(self.make(trap_chance, trap_images, want_heart))

    def clear(self):
        self.pickups = []

    def drift(self, pickup, player_rect, speed):
        dx = player_rect.centerx - pickup.rect.centerx
        dy = player_rect.centery - pickup.rect.centery
        dist = math.hypot(dx, dy)

        if dist < 1:
            return

        pickup.rect.x += int(round(dx / dist * speed))
        pickup.rect.y += int(round(dy / dist * speed))

    def update(self, player_rect, magnet=0, jitter=False, pull=None):
        for pickup in self.pickups:
            pickup.reveal(player_rect.colliderect(
                pickup.rect.inflate(TRAP_REVEAL, TRAP_REVEAL)))

            if magnet:
                self.drift(pickup, player_rect, magnet)

            if jitter and random.random() < JITTER_CHANCE:
                pickup.rect.topleft = self.random_pos()

            if pull:
                pull(pickup.rect, 3)

    def collect(self, player_rect):
        taken = [p for p in self.pickups if player_rect.colliderect(p.rect)]

        if taken:
            self.pickups = [p for p in self.pickups if p not in taken]

        return taken

    def draw(self):
        for pickup in self.pickups:
            pickup.draw(self.screen)