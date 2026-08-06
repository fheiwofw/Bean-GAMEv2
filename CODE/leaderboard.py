from settings import *
from menu import *
from save import *

class Leaderboard:
    def __init__(self, screen):
        self.screen = screen
        self.font_title = pygame.font.SysFont("slkscr", 30)
        self.font = pygame.font.SysFont("slkscr", 30)

        self.data = load_data()
        self.score = self.data.get("score", 0)

    def update(self):
        self.data = load_data()
        self.score = self.data.get("score", 0)

    def draw(self, x, y):
        panel = pygame.Rect(x, y, 310, 345)


        top_bar = pygame.Rect(panel.x, panel.y, panel.width, 40)

        pygame.draw.rect(self.screen, (30, 30, 30), panel)
        pygame.draw.rect(self.screen, (60, 60, 60), top_bar)
        pygame.draw.rect(self.screen, (30, 30, 30), panel, 2)

        title = self.font_title.render("LAST SCORE:", False, (255, 255, 255))
        self.screen.blit(title, (top_bar.x + 10, top_bar.y + 8))

        score_text = self.font.render(f"{self.score}", False, (255, 230, 100))
        self.screen.blit(score_text, (panel.x + 120, panel.y + 60))