import math
import random
import pygame


SHIELD_SPAN = 200
PLATES = 18
PLATE_GAP = 10


class Shield:
    def __init__(self):
        self.angle = random.uniform(0, 360)

    def radius(self, enemy_rect):
        return max(enemy_rect.width, enemy_rect.height) // 2 + PLATE_GAP

    def blocks(self, bullet_rect, enemy_rect):
        dx = bullet_rect.centerx - enemy_rect.centerx
        dy = bullet_rect.centery - enemy_rect.centery
        incoming = math.degrees(math.atan2(dy, dx))

        return abs((incoming - self.angle + 180) % 360 - 180) < SHIELD_SPAN / 2

    def draw(self, screen, enemy_rect):
        radius = self.radius(enemy_rect)
        center = enemy_rect.center

        for index in range(PLATES):
            offset = -SHIELD_SPAN / 2 + SHIELD_SPAN * index / (PLATES - 1)
            angle = math.radians(self.angle + offset)
            point = (int(center[0] + math.cos(angle) * radius),
                     int(center[1] + math.sin(angle) * radius))

            pygame.draw.circle(screen, (58, 68, 90), point, 8)
            pygame.draw.circle(screen, (160, 175, 205), point, 5)