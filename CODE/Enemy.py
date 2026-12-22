import math
import events
import pygame


class Bullet:
    def __init__(self, x, y, target_x, target_y, speed=12):
        self.x = float(x)
        self.y = float(y)
        self.radius = 6

        dx = target_x - x
        dy = target_y - y
        distance = math.hypot(dx, dy) or 1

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

    def off_screen(self, width, height):
        return (
            self.x < -40 or self.x > width + 40
            or self.y < -40 or self.y > height + 40
        )

    def draw(self, screen):
        center = (int(self.x), int(self.y))
        pygame.draw.circle(screen, (255, 220, 90), center, self.radius)
        pygame.draw.circle(screen, (120, 90, 20), center, self.radius, 2)


class Enemy:
    def __init__(self, x, y, speed=2.2, health=3):
        self.x = float(x)
        self.y = float(y)
        self.size = 54
        self.speed = speed
        self.max_health = health
        self.health = health
        self.hit_flash = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.size, self.size)

    def chase(self, target_rect):
        dx = target_rect.centerx - self.rect.centerx
        dy = target_rect.centery - self.rect.centery
        distance = math.hypot(dx, dy)

        if distance > 1:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed



        if self.hit_flash > 0:
            self.hit_flash -= 1

    def take_hit(self):
        self.health -= 1
        self.hit_flash = 6

    def alive(self):
        return self.health > 0

    def draw(self, screen):
        center = self.rect.center
        radius = self.size // 2

        body = (245, 245, 245) if self.hit_flash > 0 else (200, 55, 55)

        pygame.draw.circle(screen, body, center, radius)
        pygame.draw.circle(screen, (90, 20, 20), center, radius, 3)

        self.draw_eyes(screen)
        self.draw_health(screen)

    def draw_eyes(self, screen):
        left = (self.rect.centerx - 9, self.rect.centery - 6)
        right = (self.rect.centerx + 9, self.rect.centery - 6)

        for eye in (left, right):
            pygame.draw.circle(screen, (255, 255, 255), eye, 7)
            pygame.draw.circle(screen, (30, 20, 20), eye, 3)

    def draw_health(self, screen):
        back = pygame.Rect(self.rect.x, self.rect.y - 14, self.size, 7)
        pygame.draw.rect(screen, (55, 30, 30), back)

        filled = int(self.size * self.health / self.max_health)
        pygame.draw.rect(screen, (95, 200, 95), (back.x, back.y, filled, back.height))