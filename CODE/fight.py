import pygame
import math
import random
import sys
import os


MOON_NAMES = ("moon_bg.png", "moon.png")


def find_moon_png():
    """Locate the moon background anywhere in the project tree. Path or None."""
    here = os.path.dirname(os.path.abspath(__file__))

    for p in (
        os.path.join(here, "..", "IMG", "MAP", "moon_bg.png"),
        os.path.join(here, "..", "MAP", "moon_bg.png"),
        os.path.join(here, "..", "IMG", "MAP", "moon.png"),
        os.path.join(here, "..", "MAP", "moon.png"),
        os.path.join(here, "moon_bg.png"),
        os.path.join(here, "moon.png"),
    ):
        if os.path.isfile(p):
            return p

    project_root = os.path.abspath(os.path.join(here, ".."))
    for root, dirs, files in os.walk(project_root):
        for f in files:
            if f.lower() in MOON_NAMES:
                return os.path.join(root, f)
    return None


class Bullet:
    def __init__(self, x, y, dx, dy, color=(255, 255, 0)):
        self.x = x
        self.y = y
        speed = 8
        dist = math.sqrt(dx * dx + dy * dy)
        if dist == 0:
            dist = 1
        self.vx = (dx / dist) * speed
        self.vy = (dy / dist) * speed
        self.color = color
        self.alive = True
        self.radius = 6

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < 0 or self.x > 1280 or self.y < 0 or self.y > 720:
            self.alive = False

    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*self.color, 60), (self.radius * 2, self.radius * 2), self.radius * 2)
        screen.blit(glow, (int(self.x) - self.radius * 2, int(self.y) - self.radius * 2))


class MoonBullet:
    def __init__(self, x, y, dx, dy):
        self.x = x
        self.y = y
        speed = 6
        dist = math.sqrt(dx*dx + dy*dy) or 1
        self.vx = (dx/dist)*speed
        self.vy = (dy/dist)*speed
        self.alive = True
        self.radius = 7
        self.spin = 0
        self.color = (200, 198, 190)
        self.dark  = (140, 138, 130)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.spin += 0.15
        if self.x < -20 or self.x > 1300 or self.y < -20 or self.y > 740:
            self.alive = False

    def draw(self, screen):
        cx, cy = int(self.x), int(self.y)
        r = self.radius
        glow = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (220, 218, 210, 50), (r*2, r*2), r*2)
        screen.blit(glow, (cx - r*2, cy - r*2))
        pygame.draw.circle(screen, self.color, (cx, cy), r)
        pygame.draw.arc(screen, self.dark,
                        (cx-r, cy-r, r*2, r*2),
                        self.spin, self.spin + math.pi * 1.1, 3)
        dot_x = cx + int(math.cos(self.spin + 1) * (r//2))
        dot_y = cy + int(math.sin(self.spin + 1) * (r//2))
        pygame.draw.circle(screen, self.dark, (dot_x, dot_y), 2)


class MoonBoss:
    def __init__(self):
        self.x = 900.0
        self.y = 360.0
        self.radius = 40
        self.hp = 15
        self.max_hp = 15
        self.speed = 2.2
        self.angle = 0
        self.name = "LUNAR SOVEREIGN"

        self.body_color  = (210, 208, 200)
        self.core_color  = (240, 238, 232)
        self.dark_color  = (140, 138, 130)
        self.sword_color = (230, 230, 255)
        self.proj_color  = (200, 198, 190)

        self.sword_length   = 60
        self.sword_range    = 75
        self.sword_cooldown = 0
        self.sword_swing    = 0

        self.shoot_cooldown  = 0
        self.shoot_interval  = 75
        self.projectiles     = []

        self.hurt_timer  = 0
        self.burst_timer = 200

        random.seed(99)
        self.craters = [
            (random.randint(-22, 22), random.randint(-22, 22), random.randint(4, 9))
            for _ in range(6)
        ]

    def update(self, px, py):
        dx = px - self.x
        dy = py - self.y
        dist = math.sqrt(dx*dx + dy*dy) or 1
        self.angle = math.atan2(dy, dx)

        if dist > 5:
            self.x += (dx/dist) * self.speed
            self.y += (dy/dist) * self.speed

        self.x = max(self.radius, min(1280 - self.radius, self.x))
        self.y = max(self.radius, min(720  - self.radius, self.y))

        if self.sword_cooldown > 0: self.sword_cooldown -= 1
        if self.sword_swing    > 0: self.sword_swing    -= 1
        if self.hurt_timer     > 0: self.hurt_timer     -= 1

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        else:
            if dist > 120:
                self.projectiles.append(MoonBullet(self.x, self.y, dx, dy))
                self.shoot_cooldown = self.shoot_interval

        if self.hp <= self.max_hp // 2:
            self.burst_timer -= 1
            if self.burst_timer <= 0:
                self.burst_timer = 240
                for i in range(8):
                    a = (2 * math.pi / 8) * i
                    self.projectiles.append(
                        MoonBullet(self.x, self.y, math.cos(a), math.sin(a))
                    )

        for p in self.projectiles:
            p.update()
        self.projectiles = [p for p in self.projectiles if p.alive]

    def try_sword(self, px, py):
        dx = px - self.x
        dy = py - self.y
        dist = math.sqrt(dx*dx + dy*dy)
        if dist <= self.sword_range and self.sword_cooldown == 0:
            self.sword_cooldown = 90
            self.sword_swing    = 18
            return True
        return False

    def hit(self):
        self.hp -= 1
        self.hurt_timer = 12

    def draw(self, screen):
        cx, cy = int(self.x), int(self.y)
        r = self.radius
        hurt = self.hurt_timer > 0
        body_col = (255, 120, 120) if hurt else self.body_color

        glow = pygame.Surface((r*4, r*4), pygame.SRCALPHA)
        pygame.draw.circle(glow, (220, 220, 240, 35), (r*2, r*2), r*2)
        screen.blit(glow, (cx - r*2, cy - r*2))

        shadow = pygame.Surface((r*2+10, 18), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 55), shadow.get_rect())
        screen.blit(shadow, (cx - r - 5, cy + r - 7))

        pygame.draw.circle(screen, body_col, (cx, cy), r)
        pygame.draw.circle(screen, self.core_color, (cx, cy), r - 10)

        for ox, oy, cr in self.craters:
            ccx, ccy = cx + ox, cy + oy
            pygame.draw.ellipse(screen, self.dark_color,
                                (ccx - cr, ccy - cr//3, cr*2, max(1, cr//3*2)))
            pygame.draw.arc(screen, self.core_color,
                            (ccx - cr, ccy - cr//3, cr*2, max(1, cr//3*2)),
                            math.pi*1.1, math.pi*1.9, 2)

        eye_off = r // 2
        ex = cx + int(math.cos(self.angle) * eye_off)
        ey = cy + int(math.sin(self.angle) * eye_off)
        px_ = -math.sin(self.angle) * 10
        py_ =  math.cos(self.angle) * 10
        for epx, epy in [(ex+px_, ey+py_), (ex-px_, ey-py_)]:
            eg = pygame.Surface((22, 22), pygame.SRCALPHA)
            pygame.draw.circle(eg, (240, 240, 255, 100), (11, 11), 11)
            screen.blit(eg, (int(epx)-11, int(epy)-11))
            pygame.draw.circle(screen, (240, 240, 255), (int(epx), int(epy)), 6)
            pygame.draw.circle(screen, (60, 60, 80),    (int(epx), int(epy)), 3)

        swing_extra = math.sin(self.sword_swing/18*math.pi)*0.9 if self.sword_swing > 0 else 0
        sa = self.angle + swing_extra
        sx1 = cx + int(math.cos(sa) * (r + 5))
        sy1 = cy + int(math.sin(sa) * (r + 5))
        sx2 = cx + int(math.cos(sa) * (r + self.sword_length))
        sy2 = cy + int(math.sin(sa) * (r + self.sword_length))

        sg = pygame.Surface((1280, 720), pygame.SRCALPHA)
        pygame.draw.line(sg, (200, 200, 255, 55), (sx1, sy1), (sx2, sy2), 12)
        screen.blit(sg, (0, 0))
        pygame.draw.line(screen, (180, 180, 195), (sx1, sy1), (sx2, sy2), 6)
        pygame.draw.line(screen, self.sword_color, (sx1, sy1), (sx2, sy2), 3)

        perp = sa + math.pi/2
        tip_r = 10
        pygame.draw.circle(screen, self.sword_color, (sx2, sy2), tip_r, 2)
        bite_off = 6
        bite_x = sx2 + int(math.cos(perp)*bite_off)
        bite_y = sy2 + int(math.sin(perp)*bite_off)
        pygame.draw.circle(screen, body_col, (bite_x, bite_y), tip_r - 2)

        tg = pygame.Surface((28, 28), pygame.SRCALPHA)
        pygame.draw.circle(tg, (230, 230, 255, 160), (14, 14), 12)
        screen.blit(tg, (sx2 - 14, sy2 - 14))

        bar_w, bar_h = 80, 9
        bx = cx - bar_w//2
        by = cy - r - 28
        pygame.draw.rect(screen, (60, 60, 60),   (bx, by, bar_w, bar_h), border_radius=4)
        fill = int(bar_w * self.hp / self.max_hp)
        if fill > 0:
            bar_col = (180, 180, 200) if self.hp > self.max_hp//2 else (220, 180, 50)
            pygame.draw.rect(screen, bar_col, (bx, by, fill, bar_h), border_radius=4)
        pygame.draw.rect(screen, (255, 255, 255), (bx, by, bar_w, bar_h), 1, border_radius=4)


class Enemy:
    def __init__(self, world):
        self.x = 900
        self.y = 360
        self.radius = 32
        self.hp = 10
        self.max_hp = 10
        self.world = world
        self.sword_cooldown = 0
        self.sword_swing = 0
        self.hurt_timer = 0
        self.angle = 0

        self.sword_length = 55
        self.sword_range = 70

        self.shoot_cooldown = 0
        self.projectiles = []

        if world == "water":
            self.speed = 2.8
            self.body_color = (40, 120, 200)
            self.alt_color = (80, 180, 255)
            self.sword_color = (160, 220, 255)
            self.proj_color = (100, 200, 255)
            self.shoot_interval = 90
            self.name = "SEA GUARDIAN"
        else:  # fire
            self.speed = 3.4
            self.body_color = (200, 50, 20)
            self.alt_color = (255, 140, 30)
            self.sword_color = (255, 80, 0)
            self.proj_color = (255, 120, 0)
            self.shoot_interval = 65
            self.name = "FIRE DEMON"

    def update(self, px, py):
        dx = px - self.x
        dy = py - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        self.angle = math.atan2(dy, dx)

        if dist > 5:
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

        self.x = max(self.radius, min(1280 - self.radius, self.x))
        self.y = max(self.radius, min(720 - self.radius, self.y))

        if self.sword_cooldown > 0:
            self.sword_cooldown -= 1
        if self.sword_swing > 0:
            self.sword_swing -= 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        else:
            if math.sqrt(dx * dx + dy * dy) > 120:
                self.projectiles.append(Bullet(self.x, self.y, dx, dy, self.proj_color))
                self.shoot_cooldown = self.shoot_interval

        for p in self.projectiles:
            p.update()
        self.projectiles = [p for p in self.projectiles if p.alive]

    def try_sword(self, px, py):
        dx = px - self.x
        dy = py - self.y
        dist = math.sqrt(dx * dx + dy * dy)
        if dist <= self.sword_range and self.sword_cooldown == 0:
            self.sword_cooldown = 90
            self.sword_swing = 18
            if dist <= self.sword_range:
                return True
        return False

    def hit(self):
        self.hp -= 1
        self.hurt_timer = 12

    def draw(self, screen):
        cx, cy = int(self.x), int(self.y)
        color = (255, 100, 100) if self.hurt_timer > 0 else self.body_color

        shadow = pygame.Surface((self.radius * 2 + 10, 16), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 60), shadow.get_rect())
        screen.blit(shadow, (cx - self.radius - 5, cy + self.radius - 6))

        if self.world == "fire":
            glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 80, 0, 40), (self.radius * 2, self.radius * 2), self.radius * 2)
            screen.blit(glow, (cx - self.radius * 2, cy - self.radius * 2))

            pygame.draw.circle(screen, color, (cx, cy), self.radius)
            pygame.draw.circle(screen, self.alt_color, (cx, cy), self.radius - 8)

            horn_color = (140, 25, 10) if self.hurt_timer == 0 else (255, 100, 100)
            pygame.draw.polygon(screen, horn_color, [
                (cx - 18, cy - 26), (cx - 10, cy - 54), (cx - 4,  cy - 28)
            ])
            pygame.draw.polygon(screen, horn_color, [
                (cx + 18, cy - 26), (cx + 10, cy - 54), (cx + 4,  cy - 28)
            ])

            eye_offset = self.radius // 2
            ex = cx + int(math.cos(self.angle) * eye_offset)
            ey = cy + int(math.sin(self.angle) * eye_offset)
            perp_x = -math.sin(self.angle) * 9
            perp_y = math.cos(self.angle) * 9
            for epx, epy in [(ex + perp_x, ey + perp_y), (ex - perp_x, ey - perp_y)]:
                glow2 = pygame.Surface((24, 24), pygame.SRCALPHA)
                pygame.draw.circle(glow2, (255, 200, 0, 80), (12, 12), 12)
                screen.blit(glow2, (int(epx) - 12, int(epy) - 12))
            pygame.draw.circle(screen, (255, 220, 50), (int(ex + perp_x), int(ey + perp_y)), 7)
            pygame.draw.circle(screen, (255, 220, 50), (int(ex - perp_x), int(ey - perp_y)), 7)
            pygame.draw.circle(screen, (100, 0, 0), (int(ex + perp_x), int(ey + perp_y)), 3)
            pygame.draw.circle(screen, (100, 0, 0), (int(ex - perp_x), int(ey - perp_y)), 3)

            swing_extra = math.sin(self.sword_swing / 18 * math.pi) * 0.8 if self.sword_swing > 0 else 0
            sword_angle = self.angle + swing_extra
            sx1 = cx + int(math.cos(sword_angle) * (self.radius + 5))
            sy1 = cy + int(math.sin(sword_angle) * (self.radius + 5))
            sx2 = cx + int(math.cos(sword_angle) * (self.radius + self.sword_length))
            sy2 = cy + int(math.sin(sword_angle) * (self.radius + self.sword_length))
            glow3 = pygame.Surface((1280, 720), pygame.SRCALPHA)
            pygame.draw.line(glow3, (255, 80, 0, 60), (sx1, sy1), (sx2, sy2), 10)
            screen.blit(glow3, (0, 0))
            pygame.draw.line(screen, (180, 180, 180), (sx1, sy1), (sx2, sy2), 5)
            pygame.draw.line(screen, (255, 80, 0), (sx1, sy1), (sx2, sy2), 3)
            tip_glow = pygame.Surface((24, 24), pygame.SRCALPHA)
            pygame.draw.circle(tip_glow, (255, 200, 50, 180), (12, 12), 10)
            screen.blit(tip_glow, (sx2 - 12, sy2 - 12))

        else:
            glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (80, 180, 255, 35), (self.radius * 2, self.radius * 2), self.radius * 2)
            screen.blit(glow, (cx - self.radius * 2, cy - self.radius * 2))

            fin_color = (30, 90, 180) if self.hurt_timer == 0 else (255, 100, 100)
            pygame.draw.polygon(screen, fin_color, [
                (cx - 10, cy - self.radius),
                (cx,      cy - self.radius - 22),
                (cx + 10, cy - self.radius)
            ])
            perp_fin_x = int(-math.sin(self.angle) * (self.radius + 10))
            perp_fin_y = int( math.cos(self.angle) * (self.radius + 10))
            pygame.draw.polygon(screen, fin_color, [
                (cx + perp_fin_x,     cy + perp_fin_y),
                (cx + perp_fin_x * 2, cy + perp_fin_y * 2 - 8),
                (cx + perp_fin_x * 2, cy + perp_fin_y * 2 + 8),
            ])
            pygame.draw.polygon(screen, fin_color, [
                (cx - perp_fin_x,     cy - perp_fin_y),
                (cx - perp_fin_x * 2, cy - perp_fin_y * 2 - 8),
                (cx - perp_fin_x * 2, cy - perp_fin_y * 2 + 8),
            ])

            pygame.draw.circle(screen, color, (cx, cy), self.radius)
            pygame.draw.circle(screen, self.alt_color, (cx, cy), self.radius - 8)

            eye_offset = self.radius // 2
            ex = cx + int(math.cos(self.angle) * eye_offset)
            ey = cy + int(math.sin(self.angle) * eye_offset)
            perp_x = -math.sin(self.angle) * 8
            perp_y = math.cos(self.angle) * 8
            for epx, epy in [(ex + perp_x, ey + perp_y), (ex - perp_x, ey - perp_y)]:
                glow2 = pygame.Surface((20, 20), pygame.SRCALPHA)
                pygame.draw.circle(glow2, (100, 220, 255, 100), (10, 10), 10)
                screen.blit(glow2, (int(epx) - 10, int(epy) - 10))
            pygame.draw.circle(screen, (180, 240, 255), (int(ex + perp_x), int(ey + perp_y)), 6)
            pygame.draw.circle(screen, (180, 240, 255), (int(ex - perp_x), int(ey - perp_y)), 6)
            pygame.draw.circle(screen, (0, 30, 80),     (int(ex + perp_x), int(ey + perp_y)), 3)
            pygame.draw.circle(screen, (0, 30, 80),     (int(ex - perp_x), int(ey - perp_y)), 3)

            swing_extra = math.sin(self.sword_swing / 18 * math.pi) * 0.8 if self.sword_swing > 0 else 0
            sword_angle = self.angle + swing_extra
            sx1 = cx + int(math.cos(sword_angle) * (self.radius + 5))
            sy1 = cy + int(math.sin(sword_angle) * (self.radius + 5))
            sx2 = cx + int(math.cos(sword_angle) * (self.radius + self.sword_length))
            sy2 = cy + int(math.sin(sword_angle) * (self.radius + self.sword_length))
            glow3 = pygame.Surface((1280, 720), pygame.SRCALPHA)
            pygame.draw.line(glow3, (100, 200, 255, 50), (sx1, sy1), (sx2, sy2), 10)
            screen.blit(glow3, (0, 0))
            pygame.draw.line(screen, (180, 180, 200), (sx1, sy1), (sx2, sy2), 5)
            pygame.draw.line(screen, self.sword_color,  (sx1, sy1), (sx2, sy2), 3)
            tip_glow = pygame.Surface((20, 20), pygame.SRCALPHA)
            pygame.draw.circle(tip_glow, (200, 240, 255, 200), (10, 10), 8)
            screen.blit(tip_glow, (sx2 - 10, sy2 - 10))

        bar_w = 70
        bar_h = 8
        bx = cx - bar_w // 2
        by = cy - self.radius - 26
        pygame.draw.rect(screen, (80, 0, 0), (bx, by, bar_w, bar_h), border_radius=4)
        fill = int(bar_w * self.hp / self.max_hp)
        if fill > 0:
            pygame.draw.rect(screen, (220, 40, 40), (bx, by, fill, bar_h), border_radius=4)
        pygame.draw.rect(screen, (255, 255, 255), (bx, by, bar_w, bar_h), 1, border_radius=4)


class FightPlayer:
    def __init__(self):
        self.x = 300.0
        self.y = 360.0
        self.radius = 20
        self.speed = 4
        self.hp = 5
        self.max_hp = 5
        self.shoot_cooldown = 0
        self.hurt_timer = 0
        self.invincible = 0
        self.angle = 0

    def update(self, keys):
        dx, dy = 0, 0
        if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1

        if dx != 0 or dy != 0:
            dist = math.sqrt(dx * dx + dy * dy)
            self.x += (dx / dist) * self.speed
            self.y += (dy / dist) * self.speed

        self.x = max(self.radius, min(1280 - self.radius, self.x))
        self.y = max(self.radius, min(720 - self.radius, self.y))

        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.invincible > 0:
            self.invincible -= 1

        mx, my = pygame.mouse.get_pos()
        self.angle = math.atan2(my - self.y, mx - self.x)

    def take_hit(self):
        if self.invincible == 0:
            self.hp -= 1
            self.hurt_timer = 15
            self.invincible = 60
            return True
        return False

    def draw(self, screen):
        cx, cy = int(self.x), int(self.y)

        if self.invincible > 0 and (self.invincible // 5) % 2 == 0:
            return

        color = (255, 100, 100) if self.hurt_timer > 0 else (100, 200, 100)

        shadow = pygame.Surface((self.radius * 2 + 6, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 60), shadow.get_rect())
        screen.blit(shadow, (cx - self.radius - 3, cy + self.radius - 4))

        pygame.draw.circle(screen, color, (cx, cy), self.radius)
        pygame.draw.circle(screen, (180, 255, 180), (cx, cy), self.radius - 6)

        gx = cx + int(math.cos(self.angle) * (self.radius + 14))
        gy = cy + int(math.sin(self.angle) * (self.radius + 14))
        pygame.draw.line(screen, (80, 80, 80), (cx, cy), (gx, gy), 7)
        pygame.draw.line(screen, (160, 160, 160), (cx, cy), (gx, gy), 4)


def draw_hud(screen, fight_player, enemy, font, small_font):
    for i in range(fight_player.max_hp):
        filled = i < fight_player.hp
        color = (220, 50, 50) if filled else (80, 30, 30)
        hx = 20 + i * 36
        hy = 20
        pygame.draw.circle(screen, color, (hx + 7, hy + 7), 8)
        pygame.draw.circle(screen, color, (hx + 21, hy + 7), 8)
        pygame.draw.polygon(screen, color, [(hx, hy + 12), (hx + 14, hy + 28), (hx + 28, hy + 12)])

    label = small_font.render("YOU", False, (200, 200, 200))
    screen.blit(label, (20, 54))

    name_surf = font.render(enemy.name, False, (255, 255, 255))
    screen.blit(name_surf, (1280 // 2 - name_surf.get_width() // 2, 16))

    ctrl = small_font.render("WASD move  |  CLICK shoot", False, (180, 180, 180))
    screen.blit(ctrl, (1280 // 2 - ctrl.get_width() // 2, 690))


def result_screen(screen, won, font, big_font):
    overlay = pygame.Surface((1280, 720), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    if won:
        msg = "YOU WIN!"
        color = (100, 255, 100)
        sub = "World unlocked!"
    else:
        msg = "YOU DIED"
        color = (255, 80, 80)
        sub = "Try again?"

    text = big_font.render(msg, False, color)
    screen.blit(text, (1280 // 2 - text.get_width() // 2, 260))

    sub_surf = font.render(sub, False, (220, 220, 220))
    screen.blit(sub_surf, (1280 // 2 - sub_surf.get_width() // 2, 350))

    hint = font.render("Press SPACE to continue", False, (180, 180, 180))
    screen.blit(hint, (1280 // 2 - hint.get_width() // 2, 420))

    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                waiting = False


def run_fight(screen, world):
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("slkscr", 30)
    small_font = pygame.font.SysFont("slkscr", 20)
    big_font = pygame.font.SysFont("slkscr", 72)

    if world == "water":
        bg_top = (10, 30, 80)
        bg_bot = (20, 80, 140)
        particle_color = (100, 180, 255)
        bg_image = None
    elif world == "moon":
        bg_top = (180, 178, 170)
        bg_bot = (210, 208, 200)
        particle_color = (200, 198, 190)
        bg_image = None

        path = find_moon_png()
        if path:
            try:
                bg_image = pygame.image.load(path).convert()
                bg_image = pygame.transform.scale(bg_image, (1280, 720))
                print(f"[fight/moon] loaded background from: {os.path.abspath(path)}")
            except Exception as e:
                print(f"[fight/moon] found {path} but could not load it: {e}")
        else:
            print("[fight/moon] WARNING: moon.png not found, using flat colors.")
    else:  # fire
        bg_top = (60, 10, 5)
        bg_bot = (140, 40, 10)
        particle_color = (255, 140, 30)
        bg_image = None

    fight_player = FightPlayer()
    if world == "moon":
        enemy = MoonBoss()
    else:
        enemy = Enemy(world)

    bullets = []
    particles = []

    for _ in range(30):
        particles.append({
            "x": random.randint(0, 1280),
            "y": random.randint(0, 720),
            "vy": random.uniform(-0.3, -0.8),
            "size": random.randint(2, 5),
            "alpha": random.randint(40, 120),
        })

    running = True
    result = None

    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if fight_player.shoot_cooldown == 0:
                    mx, my = event.pos
                    dx = mx - fight_player.x
                    dy = my - fight_player.y
                    bullets.append(Bullet(fight_player.x, fight_player.y, dx, dy))
                    fight_player.shoot_cooldown = 18

        keys = pygame.key.get_pressed()
        fight_player.update(keys)
        enemy.update(fight_player.x, fight_player.y)

        if enemy.try_sword(fight_player.x, fight_player.y):
            fight_player.take_hit()

        for p in enemy.projectiles:
            dx2 = p.x - fight_player.x
            dy2 = p.y - fight_player.y
            if math.sqrt(dx2 * dx2 + dy2 * dy2) <= fight_player.radius + p.radius:
                p.alive = False
                fight_player.take_hit()

        for b in bullets:
            b.update()

        for b in bullets:
            if not b.alive:
                continue
            dx = b.x - enemy.x
            dy = b.y - enemy.y
            if math.sqrt(dx * dx + dy * dy) <= enemy.radius + b.radius:
                b.alive = False
                enemy.hit()
                for _ in range(6):
                    particles.append({
                        "x": enemy.x + random.uniform(-10, 10),
                        "y": enemy.y + random.uniform(-10, 10),
                        "vy": random.uniform(-2, -0.5),
                        "vx": random.uniform(-2, 2),
                        "size": random.randint(3, 7),
                        "alpha": 200,
                        "decay": random.randint(8, 14),
                        "temp": True,
                    })

        bullets = [b for b in bullets if b.alive]

        new_particles = []
        for p in particles:
            p["y"] += p.get("vy", -0.5)
            p["x"] += p.get("vx", 0)
            if p.get("temp"):
                p["alpha"] -= p.get("decay", 10)
                if p["alpha"] > 0:
                    new_particles.append(p)
            else:
                if p["y"] < -10:
                    p["y"] = 730
                    p["x"] = random.randint(0, 1280)
                new_particles.append(p)
        particles = new_particles

        if enemy.hp <= 0:
            result = "win"
            running = False
        elif fight_player.hp <= 0:
            result = "lose"
            running = False

        # Draw background
        if bg_image:
            screen.blit(bg_image, (0, 0))
        else:
            for y in range(0, 720, 4):
                t = y / 720
                r = int(bg_top[0] + (bg_bot[0] - bg_top[0]) * t)
                g = int(bg_top[1] + (bg_bot[1] - bg_top[1]) * t)
                b = int(bg_top[2] + (bg_bot[2] - bg_top[2]) * t)
                pygame.draw.rect(screen, (r, g, b), (0, y, 1280, 4))

        # ambient particles
        for p in particles:
            if not p.get("temp"):
                s = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*particle_color, p["alpha"]), (p["size"], p["size"]), p["size"])
                screen.blit(s, (int(p["x"]) - p["size"], int(p["y"]) - p["size"]))
            else:
                col = enemy.sword_color if hasattr(enemy, "sword_color") else (255, 200, 100)
                s = pygame.Surface((p["size"] * 2, p["size"] * 2), pygame.SRCALPHA)
                pygame.draw.circle(s, (*col, int(p["alpha"])), (p["size"], p["size"]), p["size"])
                screen.blit(s, (int(p["x"]) - p["size"], int(p["y"]) - p["size"]))

        arena_surf = pygame.Surface((1280, 720), pygame.SRCALPHA)
        pygame.draw.circle(arena_surf, (255, 255, 255, 12), (640, 360), 320)
        screen.blit(arena_surf, (0, 0))

        enemy.draw(screen)
        fight_player.draw(screen)

        for b in bullets:
            b.draw(screen)

        for p in enemy.projectiles:
            p.draw(screen)

        draw_hud(screen, fight_player, enemy, font, small_font)

        pygame.display.flip()

    result_screen(screen, result == "win", font, big_font)
    return result == "win"