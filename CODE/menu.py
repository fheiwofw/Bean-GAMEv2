import pygame
from settings import *
import sys
from leaderboard import Leaderboard
from save import *
from index import Index

class Menu:
    def __init__(self, screen, TITLE):

        self.TITLE = TITLE
        self.screen = screen
        self.width, self.height = screen.get_size()

        self.widget = pygame.image.load('../IMG/coffee/widget.png')
        self.widget = pygame.transform.smoothscale(self.widget, (100, 100))

        self.leaderboard = Leaderboard(screen)
        self.index = Index(screen)

        self.menu_color = (110, 150, 104)

        self.title_font = pygame.font.SysFont("slkscr", 70)
        self.button_font = pygame.font.SysFont("slkscr", 40)
        self.small_font = pygame.font.SysFont("slkscr", 22)

        left_column = self.width // 2 - 220
        right_column = self.width // 2 + 20

        button_y = 290

        self.start_button = pygame.Rect(left_column, button_y, 200, 55)
        self.world_button = pygame.Rect(left_column, button_y + 65, 200, 55)
        self.index_button = pygame.Rect(left_column, button_y + 130, 200, 55)

        self.music_button = pygame.Rect(right_column, button_y, 200, 55)
        self.about_button = pygame.Rect(right_column, button_y + 65, 200, 55)
        self.exit_button = pygame.Rect(right_column, button_y + 130, 200, 55)

        self.minigames_button = pygame.Rect(left_column, button_y + 195, 440, 55)
        self.guns_button = pygame.Rect(left_column, button_y + 260, 440, 55)

        self.reset_button = pygame.Rect(20, self.height - 60, 180, 40)
        self.name_button = pygame.Rect(215, self.height - 60, 200, 40)
        self.rebirth_button = pygame.Rect(430, self.height - 60, 180, 40)
        self.codes_button = pygame.Rect(self.width - 200, self.height - 60, 180, 40)

        self.show_about = False
        self.show_reset_confirm = False


    def draw_widget(self):
        self.screen.blit(self.widget, (115, 35))


    def draw_button(self, rect, text):
        mouse = pygame.mouse.get_pos()

        color = (40, 40, 40)

        if rect.collidepoint(mouse):
            color = (25, 25, 25)

        pygame.draw.rect(
            self.screen,
            color,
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

        text_surf = self.button_font.render(
            text,
            False,
            (255,255,255)
        )

        self.screen.blit(
            text_surf,
            (
                rect.centerx - text_surf.get_width() // 2,
                rect.centery - text_surf.get_height() // 2
            )
        )


    def draw_small_button(self, rect, text, base, hover, text_color):

        mouse = pygame.mouse.get_pos()

        color = hover if rect.collidepoint(mouse) else base

        pygame.draw.rect(
            self.screen,
            color,
            rect,
            border_radius=8
        )

        label = self.small_font.render(
            text,
            False,
            text_color
        )

        self.screen.blit(
            label,
            (
                rect.centerx - label.get_width()//2,
                rect.centery - label.get_height()//2
            )
        )


    def draw_reset_button(self):

        self.draw_small_button(
            self.reset_button,
            "RESET SAVE",
            (140,40,40),
            (180,50,50),
            (255,200,200)
        )


    def draw_name_button(self):

        self.draw_small_button(
            self.name_button,
            "CHANGE NAME",
            (50, 65, 90),
            (70, 90, 120),
            (210, 225, 245)
        )


    def draw_rebirth_button(self):

        self.draw_small_button(
            self.rebirth_button,
            "REBIRTH",
            (105, 55, 140),
            (135, 75, 175),
            (235, 215, 250)
        )


    def draw_codes_button(self):

        self.draw_small_button(
            self.codes_button,
            "CODES",
            (50, 80, 55),
            (70, 110, 75),
            (215, 240, 215)
        )


    def draw_title(self):

        title = self.title_font.render(
            self.TITLE,
            False,
            (255,255,255)
        )

        self.screen.blit(
            title,
            (
                self.width//2 - title.get_width()//2,
                120
            )
        )


    def draw_about(self):

        popup = pygame.Rect(
            self.width//2 - 200,
            self.height//2 - 120,
            400,
            240
        )

        overlay = pygame.Surface(
            (self.width,self.height)
        )

        overlay.set_alpha(180)
        overlay.fill((0,0,0))

        self.screen.blit(overlay,(0,0))


        pygame.draw.rect(
            self.screen,
            (30,30,30),
            popup,
            border_radius=12
        )

        pygame.draw.rect(
            self.screen,
            (255,255,255),
            popup,
            2,
            border_radius=12
        )


        lines = [
            "BEAN ISLAND:",
            "",
            "Collect Beans",
            "Get the highest score",
            "Avoid dangerous fruits",
            "",
            "Click anywhere to close"
        ]


        for i,line in enumerate(lines):

            text = self.small_font.render(
                line,
                False,
                (255,255,255)
            )

            self.screen.blit(
                text,
                (
                    popup.x+20,
                    popup.y+20+i*25
                )
            )


    def draw_reset_confirm(self):

        popup = pygame.Rect(
            self.width//2-210,
            self.height//2-100,
            420,
            200
        )

        overlay = pygame.Surface(
            (self.width,self.height)
        )

        overlay.set_alpha(180)
        overlay.fill((0,0,0))

        self.screen.blit(overlay,(0,0))


        pygame.draw.rect(
            self.screen,
            (50,20,20),
            popup,
            border_radius=10
        )


        font = pygame.font.SysFont(
            "slkscr",
            24
        )


        text = font.render(
            "Reset ALL save data?",
            False,
            (255,180,180)
        )


        self.screen.blit(
            text,
            (
                popup.centerx-text.get_width()//2,
                popup.y+20
            )
        )


        yes = pygame.Rect(
            popup.x+40,
            popup.y+120,
            140,
            50
        )

        no = pygame.Rect(
            popup.x+240,
            popup.y+120,
            140,
            50
        )


        pygame.draw.rect(
            self.screen,
            (150,30,30),
            yes,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen,
            (30,100,30),
            no,
            border_radius=8
        )


        yes_text = font.render(
            "YES",
            False,
            (255,255,255)
        )

        no_text = font.render(
            "NO",
            False,
            (255,255,255)
        )


        self.screen.blit(
            yes_text,
            (
                yes.centerx-yes_text.get_width()//2,
                yes.centery-yes_text.get_height()//2
            )
        )

        self.screen.blit(
            no_text,
            (
                no.centerx-no_text.get_width()//2,
                no.centery-no_text.get_height()//2
            )
        )

        return yes, no



    def draw_leaderboard(self):

        self.leaderboard.update()
        self.leaderboard.draw(50,235)



    def fade(self, alphas):

        self.draw_leaderboard()

        snapshot = self.screen.copy()

        overlay = pygame.Surface(
            (self.width, self.height)
        )

        overlay.fill((0,0,0))

        for alpha in alphas:

            overlay.set_alpha(alpha)

            self.screen.blit(snapshot, (0,0))
            self.screen.blit(overlay, (0,0))

            pygame.display.flip()
            pygame.time.delay(10)


    def fade_out(self, step=40):

        self.fade(range(0, 256, step))


    def fade_in(self, step=40):

        self.fade(range(255, -1, -step))



    def run(self, fade=False):

        while True:

            self.screen.fill(self.menu_color)

            self.draw_title()
            self.draw_widget()


            if not self.show_about and not self.show_reset_confirm:

                self.draw_button(self.start_button, "START")
                self.draw_button(self.world_button, "WORLDS")
                self.draw_button(self.index_button, "INDEX")

                self.draw_button(self.music_button, "MUSIC")
                self.draw_button(self.about_button, "ABOUT")
                self.draw_button(self.exit_button, "EXIT")

                self.draw_button(self.minigames_button, "MINIGAMES")
                self.draw_button(self.guns_button, "GUNS")

                self.draw_reset_button()
                self.draw_name_button()
                self.draw_rebirth_button()
                self.draw_codes_button()



            if self.show_about:
                self.draw_about()


            if self.show_reset_confirm:

                yes_rect,no_rect = self.draw_reset_confirm()


            if fade:

                fade = False
                self.fade_in()



            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()


                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                    pos = event.pos


                    if self.show_about:

                        self.show_about = False


                    elif self.show_reset_confirm:

                        yes_rect,no_rect = self.draw_reset_confirm()

                        if yes_rect.collidepoint(pos):

                            # main.py's do_reset() does the actual wipe --
                            # don't reset here too, or it happens twice.
                            click_sound.play()
                            self.show_reset_confirm = False
                            return "reset"

                        elif no_rect.collidepoint(pos):

                            click_sound.play()
                            self.show_reset_confirm=False

                    else:

                        if self.start_button.collidepoint(pos):

                            click_sound.play()
                            self.fade_out()
                            return "start"


                        elif self.exit_button.collidepoint(pos):

                            click_sound.play()
                            pygame.quit()
                            sys.exit()


                        elif self.about_button.collidepoint(pos):

                            click_sound.play()
                            self.show_about=True


                        elif self.codes_button.collidepoint(pos):

                            click_sound.play()
                            return "codes"


                        elif self.world_button.collidepoint(pos):

                            click_sound.play()
                            return "worlds"

                        elif self.index_button.collidepoint(pos):

                            click_sound.play()
                            return "index"


                        elif self.music_button.collidepoint(pos):

                            click_sound.play()
                            return "music"


                        elif self.minigames_button.collidepoint(pos):

                            click_sound.play()
                            return "minigames"


                        elif self.guns_button.collidepoint(pos):

                            click_sound.play()
                            return "guns"


                        elif self.rebirth_button.collidepoint(pos):

                            click_sound.play()
                            return "rebirth"


                        elif self.reset_button.collidepoint(pos):

                            click_sound.play()
                            self.show_reset_confirm=True


                        elif self.name_button.collidepoint(pos):

                            click_sound.play()
                            return "rename"



            self.draw_leaderboard()

            pygame.display.flip()