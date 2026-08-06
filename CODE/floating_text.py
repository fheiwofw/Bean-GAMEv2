import pygame
class FloatingText:
    def __init__(self, x, y, text):
        self.x = x
        self.y = y
        self.text = text
        self.font = pygame.font.SysFont("slkscr", 40)
        self.life = 60

    def update(self):
        self.y -= 1
        self.life -= 1

    def draw(self, screen):
        alpha = int(255 * (self.life / 60))
        surface = self.font.render(self.text, False, (255, 255, 255))
        surface.set_alpha(max(0, alpha))
        screen.blit(surface, (self.x, self.y))

    def alive(self):
        return self.life > 0