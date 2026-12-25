import pygame
import sys


class Index:

    def __init__(self, screen):

        self.screen = screen
        self.width, self.height = screen.get_size()

        self.font = pygame.font.SysFont("slkscr", 45)
        self.small_font = pygame.font.SysFont("slkscr", 25)
        self.tiny_font = pygame.font.SysFont("slkscr", 20)

        # Without this the index loop spins the CPU flat out.
        self.clock = pygame.time.Clock()

        self.mode = "worlds"


        self.world_button = pygame.Rect(
            280, 70, 250, 65
        )

        self.bean_button = pygame.Rect(
            750, 70, 250, 65
        )


        self.back_button = pygame.Rect(
            30, 630, 160, 50
        )



    def draw_center_text(self, text, font, color, rect):

        surf = font.render(
            text,
            False,
            color
        )

        self.screen.blit(
            surf,
            (
                rect.centerx - surf.get_width()//2,
                rect.centery - surf.get_height()//2
            )
        )



    def draw_button(self, rect, text):

        mouse = pygame.mouse.get_pos()

        color = (40,40,40)

        if rect.collidepoint(mouse):
            color = (70,70,70)


        pygame.draw.rect(
            self.screen,
            color,
            rect,
            border_radius=15
        )


        pygame.draw.rect(
            self.screen,
            (255,255,255),
            rect,
            2,
            border_radius=15
        )


        self.draw_center_text(
            text,
            self.font,
            (255,255,255),
            rect
        )



    def draw_card(self, rect, title, unlocked):

        if unlocked:
            color = (60,120,70)
            status = "FOUND"
            status_color = (200,255,200)

        else:
            color = (70,70,70)
            status = "NOT FOUND"
            status_color = (255,180,180)



        pygame.draw.rect(
            self.screen,
            color,
            rect,
            border_radius=20
        )


        pygame.draw.rect(
            self.screen,
            (255,255,255),
            rect,
            3,
            border_radius=20
        )


        title_rect = pygame.Rect(
            rect.x,
            rect.y+25,
            rect.width,
            40
        )


        self.draw_center_text(
            title.upper(),
            self.small_font,
            (255,255,255),
            title_rect
        )


        status_rect = pygame.Rect(
            rect.x,
            rect.y+100,
            rect.width,
            40
        )


        self.draw_center_text(
            status,
            self.tiny_font,
            status_color,
            status_rect
        )



    def run(self, worlds, beans):

        while True:


            self.screen.fill((55,80,70))


            # top buttons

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



            title = (
                "WORLD INDEX"
                if self.mode == "worlds"
                else
                "BEAN INDEX"
            )


            title_surf = self.font.render(
                title,
                False,
                (255,255,255)
            )


            self.screen.blit(
                title_surf,
                (
                    self.width//2-title_surf.get_width()//2,
                    170
                )
            )



            data = worlds if self.mode == "worlds" else beans



            x_positions = [
                180,
                510,
                840
            ]


            y = 280

            for i,(name,collected) in enumerate(data.items()):


                card = pygame.Rect(
                    x_positions[i % 3],
                    y,
                    250,
                    160
                )


                self.draw_card(
                    card,
                    name,
                    collected
                )


                if (i+1)%3 == 0:
                    y += 190



            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()


                # Every other screen closes on ESC. This one only had BACK.
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return


                if event.type == pygame.MOUSEBUTTONDOWN:

                    pos = event.pos


                    if self.back_button.collidepoint(pos):
                        return


                    elif self.world_button.collidepoint(pos):

                        self.mode = "worlds"


                    elif self.bean_button.collidepoint(pos):

                        self.mode = "beans"



            pygame.display.flip()
            self.clock.tick(60)