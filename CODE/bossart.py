import math

import pygame

import gear
import polish


FOLDER = "Boss"
SCALE = 3
WADDLE = 11
HURT_HOLD = 12
DEATH_HOLD = 90

VARIANTS = {"water": "water", "fire": "fire", "moon": "moon", "end": "end"}
BAR_W = 240
BAR_H = 14
BAR_LIFT = 26


def variant_for(world):
    return VARIANTS.get(world)


class BossSkin:
    def __init__(self, variant):
        self.variant = variant
        self.tick = 0
        self.dying = 0
        self.bar = polish.Slider(1.0, speed=0.1)

    def art(self, state):
        return gear.load_sprite(FOLDER, f"{self.variant}_{state}.png", SCALE)

    def state_for(self, boss):
        if boss.hp <= 0:
            return "death"

        if getattr(boss, "hurt_timer", 0) > 0:
            return "hurt"

        if getattr(boss, "sword_swing", 0) > 0:
            return "attack"

        return "walk" if (self.tick // WADDLE) % 2 else "idle"

    def render(self, screen, boss):
        self.tick += 1
        state = self.state_for(boss)

        if state == "death":
            self.dying = min(DEATH_HOLD, self.dying + 1)

        art = self.art(state)
        lift = 0 if state in ("attack", "death") else int(math.sin(self.tick * 0.11) * 2)

        if state == "death":
            art = art.copy()
            art.set_alpha(max(0, 255 - int(255 * self.dying / DEATH_HOLD)))

        spot = art.get_rect(center=(int(boss.x), int(boss.y) + lift))
        screen.blit(art, spot)

        if state != "death":
            self.draw_sword(screen, boss)
            self.draw_bar(screen, boss)

    def draw_sword(self, screen, boss):
        swing = getattr(boss, "sword_swing", 0)

        if swing <= 0:
            return

        reach = boss.radius + getattr(boss, "sword_length", 55)
        angle = boss.angle + math.sin(swing / 18 * math.pi) * 0.8

        near = (int(boss.x + math.cos(angle) * (boss.radius + 6)),
                int(boss.y + math.sin(angle) * (boss.radius + 6)))
        far = (int(boss.x + math.cos(angle) * reach),
               int(boss.y + math.sin(angle) * reach))

        pygame.draw.line(screen, (24, 18, 22), near, far, 9)
        pygame.draw.line(screen, (236, 232, 226), near, far, 5)
        pygame.draw.circle(screen, (255, 238, 180), far, 6)

    def draw_bar(self, screen, boss):
        share = max(0.0, boss.hp) / max(1, boss.max_hp)
        trail = self.bar.to(share)

        x = int(boss.x) - BAR_W // 2
        y = int(boss.y) - boss.radius - BAR_LIFT - BAR_H

        track = pygame.Rect(x, y, BAR_W, BAR_H)
        polish.drop(screen, track, (12, 10, 16), 3, 4)
        pygame.draw.rect(screen, (30, 26, 34), track, border_radius=4)

        lagging = int(BAR_W * trail)
        filled = int(BAR_W * share)

        if lagging > filled:
            pygame.draw.rect(screen, (248, 196, 110), (x, y, lagging, BAR_H), border_radius=4)

        pygame.draw.rect(screen, (228, 72, 84), (x, y, filled, BAR_H), border_radius=4)
        pygame.draw.rect(screen, (214, 206, 226), track, 2, border_radius=4)
