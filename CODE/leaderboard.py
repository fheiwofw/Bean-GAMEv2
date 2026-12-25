from settings import *
from save import load_leaderboard, get_best_score, get_player_name


class Leaderboard:
    def __init__(self, screen):
        self.screen = screen

        self.font_title = pygame.font.SysFont("slkscr", 26)
        self.font = pygame.font.SysFont("slkscr", 24)
        self.font_small = pygame.font.SysFont("slkscr", 18)

        self.entries = []
        self.best = 0
        self.name = ""
        self.update()

    def update(self):
        self.entries = load_leaderboard()
        self.best = get_best_score()
        self.name = get_player_name()

    def fit_name(self, name, room):
        trimmed = name

        while trimmed and self.font.size(trimmed)[0] > room:
            trimmed = trimmed[:-1]

        return trimmed

    def draw(self, x, y):
        panel = pygame.Rect(x, y, 310, 345)
        top_bar = pygame.Rect(panel.x, panel.y, panel.width, 40)

        pygame.draw.rect(self.screen, (30, 30, 30), panel, border_radius=8)
        pygame.draw.rect(self.screen, (60, 60, 60), top_bar,
                         border_top_left_radius=8, border_top_right_radius=8)
        pygame.draw.rect(self.screen, (255, 255, 255), panel, 2, border_radius=8)

        title = self.font_title.render("HIGH SCORES", False, (255, 255, 255))
        self.screen.blit(
            title,
            (top_bar.centerx - title.get_width() // 2, top_bar.y + 9)
        )

        # Colours for the podium, then plain white for everyone else.
        medal_colors = [
            (255, 215, 0),
            (200, 200, 210),
            (205, 127, 50)
        ]

        if not self.entries:
            # No early return here -- YOUR BEST still needs to draw below.
            msg1 = self.font_small.render("NO SCORES YET", False, (170, 170, 170))
            msg2 = self.font_small.render("COLLECT A BEAN", False, (170, 170, 170))
            msg3 = self.font_small.render("TO GET ON!", False, (170, 170, 170))

            for i, m in enumerate((msg1, msg2, msg3)):
                self.screen.blit(
                    m,
                    (panel.centerx - m.get_width() // 2, panel.y + 110 + i * 26)
                )

        else:
            row_y = panel.y + 55

            for i, entry in enumerate(self.entries[:5]):
                color = medal_colors[i] if i < 3 else (255, 255, 255)

                rank_surf = self.font.render(f"{i + 1}.", False, color)
                self.screen.blit(rank_surf, (panel.x + 14, row_y))

                score_surf = self.font.render(str(entry["score"]), False, color)
                self.screen.blit(
                    score_surf,
                    (panel.right - score_surf.get_width() - 14, row_y)
                )

                room = panel.width - 52 - score_surf.get_width() - 28
                name_surf = self.font.render(self.fit_name(entry["name"], room), False, color)
                self.screen.blit(name_surf, (panel.x + 52, row_y))

                row_y += 34

        # Your own personal best, pinned to the bottom of the panel.
        pygame.draw.line(
            self.screen,
            (80, 80, 80),
            (panel.x + 12, panel.bottom - 46),
            (panel.right - 12, panel.bottom - 46),
            2
        )

        label = f"{self.name}: {self.best}" if self.name else f"YOUR BEST: {self.best}"

        best_surf = self.font_small.render(label, False, (255, 230, 100))
        self.screen.blit(
            best_surf,
            (panel.centerx - best_surf.get_width() // 2, panel.bottom - 34)
        )
