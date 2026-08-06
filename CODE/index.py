import pygame
import sys


class Index:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()

        self.font = pygame.font.SysFont("slkscr", 45)
        self.small_font = pygame.font.SysFont("slkscr", 25)

        self.mode = "worlds"

        self.world_button = pygame.Rect(
            300, 80, 250, 60
        )

        self.bean_button = pygame.Rect(
            730, 80, 250, 60
        )

        self.back_button = pygame.Rect(
            20, 20, 120, 45
        )


    def draw_button(self, rect, text):

        pygame.draw.rect(
            self.screen,
            (40,40,40),
            rect,
            border_radius=12
        )

        pygame.draw.rect(
            self.screen,
            (255,255,255),
            rect,
            2,
            border_radius=12
        )

        label = self.font.render(
            text,
            False,
            (255,255,255)
        )

        self.screen.blit(
            label,
            (
                rect.centerx-label.get_width()//2,
                rect.centery-label.get_height()//2
            )
        )


    def run(self, worlds, beans):

        while True:

            self.screen.fill((70,100,80))


            self.draw_button(
                self.world_button,
                "WORLDS"
            )

            self.draw_button(
                self.bean_button,
                "BEANS"
            )

            self.draw_button(
                self.back_button,
                "BACK"
            )


            if self.mode == "worlds":

                title = self.font.render(
                    "WORLD INDEX",
                    False,
                    (255,255,255)
                )

                self.screen.blit(
                    title,
                    (430,170)
                )


                y = 250

                for name, collected in worlds.items():

                    text = (
                        name.upper()
                        + "   "
                        + ("✅" if collected else "❌")
                    )

                    surf = self.small_font.render(
                        text,
                        False,
                        (255,255,255)
                    )

                    self.screen.blit(
                        surf,
                        (400,y)
                    )

                    y += 50



            else:

                title = self.font.render(
                    "BEAN INDEX",
                    False,
                    (255,255,255)
                )

                self.screen.blit(
                    title,
                    (430,170)
                )


                y = 250

                for name, collected in beans.items():

                    text = (
                        name.upper()
                        + "   "
                        + ("✅" if collected else "❌")
                    )

                    surf = self.small_font.render(
                        text,
                        False,
                        (255,255,255)
                    )

                    self.screen.blit(
                        surf,
                        (400,y)
                    )

                    y += 50



            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()


                if event.type == pygame.MOUSEBUTTONDOWN:

                    pos = event.pos


                    if self.back_button.collidepoint(pos):
                        return


                    if self.world_button.collidepoint(pos):
                        self.mode = "worlds"


                    if self.bean_button.collidepoint(pos):
                        self.mode = "beans"



            pygame.display.flip()