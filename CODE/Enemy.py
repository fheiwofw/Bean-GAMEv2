import math
import random

import gear
import polish
import pygame


ART_FOLDER = "Enemy"
ART_PREFIX = "mini"
ART_SCALE = 1
GOOBER_SIZE = 42

SHOT_FOLDER = "Bullet"
SHOT_SCALE = 2
SHOT_FRAMES = 4
SHOT_PACE = 0.34
PUFF_LIFE = 7
DEFAULT_SHOT = "pistol"

ROW_FRAMES = {"walk": 4, "blink": 4, "attack": 4, "death": 6}
BLINK_HOLD = 11
BLINK_GAP = (110, 280)
ATTACK_HOLD = 6
DEATH_HOLD = 7
DEATH_REST = 20


def frame_name(prefix, row, index):
    return f"{prefix}_{row}_{index % ROW_FRAMES[row]}.png"


class Animated:
    def start_animation(self, speed):
        self.row = "walk"
        self.frame = random.uniform(0, ROW_FRAMES["walk"])
        self.pace = 0.10 + speed * 0.03
        self.blinking = 0
        self.blink_in = random.randint(*BLINK_GAP)
        self.death_tick = 0

    def dying(self):
        return self.row == "death"

    def begin_death(self):
        if not self.dying():
            self.row = "death"
            self.frame = 0.0
            self.death_tick = 0

    def tick_death(self):
        self.death_tick += 1
        self.frame = min(ROW_FRAMES["death"] - 1, self.death_tick / DEATH_HOLD)

    def death_done(self):
        return self.death_tick >= ROW_FRAMES["death"] * DEATH_HOLD + DEATH_REST

    def step_animation(self, punching):
        if punching:
            if self.row != "attack":
                self.row = "attack"
                self.frame = 0.0

            self.frame = (self.frame + 1 / ATTACK_HOLD) % ROW_FRAMES["attack"]
            return

        self.row = "blink" if self.blinking > 0 else "walk"
        self.frame = (self.frame + self.pace) % ROW_FRAMES["walk"]

        if self.blinking > 0:
            self.blinking -= 1
            return

        self.blink_in -= 1

        if self.blink_in <= 0:
            self.blinking = BLINK_HOLD
            self.blink_in = random.randint(*BLINK_GAP)

    def current_art(self, prefix, scale, flashing):
        name = frame_name(prefix, self.row, int(self.frame))

        if flashing:
            return gear.flash_sprite(ART_FOLDER, name, scale)

        return gear.load_sprite(ART_FOLDER, name, scale)


class Bullet:
    def __init__(self, x, y, target_x, target_y, speed=12, kind=DEFAULT_SHOT):
        self.x = float(x)
        self.y = float(y)
        self.radius = 6
        self.kind = kind
        self.frame = 0.0

        dx = target_x - x
        dy = target_y - y
        distance = math.hypot(dx, dy) or 1

        self.heading = -math.degrees(math.atan2(dy, dx))
        self.vx = dx / distance * speed
        self.vy = dy / distance * speed

    @property
    def rect(self):
        return pygame.Rect(
            int(self.x) - self.radius,
            int(self.y) - self.radius,
            self.radius * 2,
            self.radius * 2
        )

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.frame = min(SHOT_FRAMES - 1, self.frame + SHOT_PACE)

    def off_screen(self, width, height):
        return (
            self.x < -40 or self.x > width + 40
            or self.y < -40 or self.y > height + 40
        )

    def draw(self, screen):
        art = gear.turned_sprite(SHOT_FOLDER, f"{self.kind}_{int(self.frame)}.png",
                                 SHOT_SCALE, self.heading)
        screen.blit(art, art.get_rect(center=(int(self.x), int(self.y))))


class Puff:
    def __init__(self, bullet):
        self.x = bullet.x
        self.y = bullet.y
        self.kind = bullet.kind
        self.heading = bullet.heading
        self.life = PUFF_LIFE

    def tick(self):
        self.life -= 1

    def done(self):
        return self.life <= 0

    def draw(self, screen):
        art = gear.turned_sprite(SHOT_FOLDER, f"{self.kind}_{SHOT_FRAMES}.png",
                                 SHOT_SCALE, self.heading)
        screen.blit(art, art.get_rect(center=(int(self.x), int(self.y))))


class Enemy(Animated):
    def __init__(self, x, y, speed=2.2, health=3):
        self.x = float(x)
        self.y = float(y)
        self.size = GOOBER_SIZE
        self.speed = speed
        self.max_health = health
        self.health = health
        self.hit_flash = 0
        self.bar = polish.Slider(1.0, speed=0.16)
        self.start_animation(speed)

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.size, self.size)

    def punch_range(self, target_rect):
        return (self.size + max(target_rect.width, target_rect.height)) * 0.44

    def chase(self, target_rect):
        if self.dying():
            self.tick_death()
            return

        dx = target_rect.centerx - self.rect.centerx
        dy = target_rect.centery - self.rect.centery
        distance = math.hypot(dx, dy)

        if distance > 1:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed

        self.step_animation(distance <= self.punch_range(target_rect))

        if self.hit_flash > 0:
            self.hit_flash -= 1

    def take_hit(self):
        self.health -= 1
        self.hit_flash = 6

        if self.health <= 0:
            self.begin_death()

    def alive(self):
        return self.health > 0

    def draw(self, screen):
        art = self.current_art(ART_PREFIX, ART_SCALE, self.hit_flash > 0)
        screen.blit(art, art.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 4)))

        if not self.dying():
            self.draw_health(screen)

    def draw_health(self, screen):
        back = pygame.Rect(self.rect.x, self.rect.y - 14, self.size, 7)
        pygame.draw.rect(screen, (55, 30, 30), back)

        share = max(0.0, self.health) / self.max_health
        trail = self.bar.to(share)

        filled = int(self.size * share)
        lagging = int(self.size * trail)

        if lagging > filled:
            pygame.draw.rect(screen, (235, 180, 95), (back.x, back.y, lagging, back.height))

        pygame.draw.rect(screen, (95, 200, 95), (back.x, back.y, filled, back.height))