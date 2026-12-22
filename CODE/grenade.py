import pygame

START_GRENADES = 1


class Grenades:
    def __init__(self, screen, max_count=5):
        self.screen = screen
        self.max_count = max_count
        self.count = START_GRENADES
        self.size = 26
        self.spacing = 32

    def reset(self):
        self.count = START_GRENADES

    def add(self, amount=1):
        self.count = min(self.count + amount, self.max_count)

    def is_full(self):
        return self.count >= self.max_count

    def use(self):
        if self.count <= 0:
            return False

        self.count -= 1
        return True

    def width(self):
        return (self.max_count - 1) * self.spacing + self.size

    def draw(self, x, y):
        for slot in range(self.max_count):
            self.draw_slot(x + slot * self.spacing, y, slot < self.count)

    def draw_slot(self, x, y, filled):
        body = (78, 112, 62) if filled else (48, 48, 48)
        metal = (52, 78, 44) if filled else (34, 34, 34)
        centre = (x + self.size // 2, y + self.size // 2 + 4)
        radius = self.size // 2 - 2

        pygame.draw.circle(self.screen, body, centre, radius)
        pygame.draw.circle(self.screen, metal, centre, radius, 2)
        pygame.draw.rect(self.screen, metal, (centre[0] - 5, y + 2, 10, 8))
        pygame.draw.line(self.screen, metal, (centre[0] + 5, y + 4), (centre[0] + 12, y), 2)
        pygame.draw.circle(self.screen, metal, (centre[0] + 13, y - 1), 4, 2)

        if filled:
            pygame.draw.circle(self.screen, (130, 170, 110), (centre[0] - 4, centre[1] - 4), 3)