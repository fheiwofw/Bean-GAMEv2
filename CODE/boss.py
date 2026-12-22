import math
import pygame


BOSS_HEALTH = 12
BOSS_SPEED = 1.7
BOSS_SIZE = 110
BOSS_BEANS = 150
BOSS_GRENADES = 1


class Boss:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, BOSS_SIZE, BOSS_SIZE)
        self.x = float(x)
        self.y = float(y)
        self.health = BOSS_HEALTH
        self.max_health = BOSS_HEALTH
        self.reward_beans = BOSS_BEANS
        self.reward_grenades = BOSS_GRENADES
        self.bob = 0.0

    def chase(self, target):
        self.bob += 0.12

        dx = target.centerx - self.rect.centerx
        dy = target.centery - self.rect.centery
        dist = math.hypot(dx, dy)

        if dist > 1:
            self.x += dx / dist * BOSS_SPEED
            self.y += dy / dist * BOSS_SPEED

        self.rect.topleft = (int(self.x), int(self.y))

    def take_hit(self):
        self.health -= 1

    def alive(self):
        return self.health > 0

    def draw(self, screen):
        wobble = int(math.sin(self.bob) * 3)
        center = (self.rect.centerx, self.rect.centery + wobble)
        radius = BOSS_SIZE // 2 - 6

        pygame.draw.circle(screen, (85, 18, 24), center, radius + 4)
        pygame.draw.circle(screen, (185, 45, 50), center, radius)
        pygame.draw.circle(screen, (225, 90, 85), (center[0] - 14, center[1] - 16), 11)

        for side in (-1, 1):
            tip = (center[0] + side * (radius - 4), center[1] - radius)
            inner = (center[0] + side * (radius - 28), center[1] - radius + 16)
            outer = (center[0] + side * (radius + 4), center[1] - radius + 24)
            pygame.draw.polygon(screen, (240, 228, 212), [tip, inner, outer])

        for side in (-1, 1):
            eye = (center[0] + side * 17, center[1] - 4)
            pygame.draw.circle(screen, (255, 255, 255), eye, 12)
            pygame.draw.circle(screen, (20, 14, 14), eye, 6)
            pygame.draw.line(screen, (70, 12, 16),
                             (eye[0] - side * 13, eye[1] - 15),
                             (eye[0] + side * 9, eye[1] - 7), 4)

        pygame.draw.arc(screen, (60, 12, 16),
                        (center[0] - 22, center[1] + 12, 44, 26), math.pi, 2 * math.pi, 4)

        self.draw_health(screen)

    def draw_health(self, screen):
        width = BOSS_SIZE + 20
        x = self.rect.centerx - width // 2
        y = self.rect.top - 24
        filled = int(width * max(self.health, 0) / self.max_health)

        pygame.draw.rect(screen, (28, 24, 28), (x - 3, y - 3, width + 6, 18), border_radius=5)
        pygame.draw.rect(screen, (62, 52, 58), (x, y, width, 12), border_radius=3)
        pygame.draw.rect(screen, (225, 70, 70), (x, y, filled, 12), border_radius=3)