import math

import polish
import pygame

from Enemy import Animated


BOSS_HEALTH = 35
BOSS_SPEED = 1.7
BOSS_SIZE = 110
BOSS_BEANS = 150
BOSS_GRENADES = 1
SHIELD_AT = (0.7, 0.4, 0.15)
SHIELD_FRAMES = 90
SHIELD_REGEN_EVERY = 20

ART_PREFIX = "big"
ART_SCALE = 3


class Boss(Animated):
    def __init__(self, x, y, health=BOSS_HEALTH, speed=BOSS_SPEED, size=BOSS_SIZE,
                 beans=BOSS_BEANS, name="MEGA GOOBER"):
        self.rect = pygame.Rect(x, y, size, size)
        self.x = float(x)
        self.y = float(y)
        self.size = size
        self.speed = speed
        self.name = name
        self.health = health
        self.max_health = health
        self.reward_beans = beans
        self.reward_grenades = BOSS_GRENADES
        self.start_animation(speed)
        self.shield_timer = 0
        self.shield_spin = 0.0
        self.regen_timer = 0
        self.phases_left = list(SHIELD_AT)
        self.flash = 0
        self.bar = polish.Slider(1.0, speed=0.12)

    def shielded(self):
        return self.shield_timer > 0

    def health_share(self):
        return self.health / self.max_health

    def chase(self, target):
        if self.dying():
            self.tick_death()
            return

        if self.flash > 0:
            self.flash -= 1

        if self.shielded():
            self.shield_timer -= 1
            self.shield_spin += 0.08
            self.regen_timer += 1

            if self.regen_timer >= SHIELD_REGEN_EVERY:
                self.regen_timer = 0
                self.health = min(self.health + 1, self.max_health)

        dx = target.centerx - self.rect.centerx
        dy = target.centery - self.rect.centery
        dist = math.hypot(dx, dy)

        if dist > 1:
            self.x += dx / dist * self.speed
            self.y += dy / dist * self.speed

        self.rect.topleft = (int(self.x), int(self.y))
        self.step_animation(dist <= self.punch_range(target))

    def punch_range(self, target_rect):
        return (self.size + max(target_rect.width, target_rect.height)) * 0.44

    def take_hit(self):
        if self.shielded():
            self.flash = 6
            return

        self.health -= 1
        self.check_phase()

        if self.health <= 0:
            self.begin_death()

    def check_phase(self):
        if self.phases_left and self.health_share() <= self.phases_left[0]:
            self.phases_left.pop(0)
            self.shield_timer = SHIELD_FRAMES
            self.regen_timer = 0

    def alive(self):
        return self.health > 0

    def skin(self, flashing):
        return self.current_art(ART_PREFIX, ART_SCALE, flashing)

    def draw(self, screen):
        art = self.skin(self.flash > 0)
        spot = art.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 6))
        screen.blit(art, spot)

        if self.shielded():
            self.draw_shield(screen, spot.center, max(spot.width, spot.height) // 2)

        if not self.dying():
            self.draw_health(screen)

    def draw_shield(self, screen, center, radius):
        ring = radius + 15

        for index in range(14):
            angle = self.shield_spin + index * math.tau / 14
            plate = (int(center[0] + math.cos(angle) * ring),
                     int(center[1] + math.sin(angle) * ring))
            pygame.draw.circle(screen, (38, 92, 135), plate, 10)
            pygame.draw.circle(screen, (120, 205, 245), plate, 7)
            pygame.draw.circle(screen, (205, 240, 255), plate, 3)

    def draw_health(self, screen):
        width = self.size + 20
        x = self.rect.centerx - width // 2
        y = self.rect.top - 24
        share = max(0.0, self.health) / self.max_health
        trail = self.bar.to(share)

        filled = int(width * share)
        lagging = int(width * trail)

        pygame.draw.rect(screen, (28, 24, 28), (x - 3, y - 3, width + 6, 18), border_radius=5)
        pygame.draw.rect(screen, (62, 52, 58), (x, y, width, 12), border_radius=3)

        if lagging > filled:
            pygame.draw.rect(screen, (248, 196, 110), (x, y, lagging, 12), border_radius=3)

        pygame.draw.rect(screen, (225, 70, 70), (x, y, filled, 12), border_radius=3)

        if self.shielded():
            pygame.draw.rect(screen, (140, 215, 250), (x - 3, y - 3, width + 6, 18), 2,
                             border_radius=5)

        for mark in self.phases_left:
            tick = x + int(width * mark)
            pygame.draw.line(screen, (150, 220, 255), (tick, y), (tick, y + 12), 2)