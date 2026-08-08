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

        center = self.width // 2 - 100

        button_y = 250

        self.start_button = pygame.Rect(center, button_y, 200, 55)
        self.exit_button = pygame.Rect(center, button_y + 65, 200, 55)
        self.about_button = pygame.Rect(center, button_y + 130, 200, 55)
        self.codes_button = pygame.Rect(center, button_y + 195, 200, 55)
        self.world_button = pygame.Rect(center, button_y + 260, 200, 55)
        self.index_button = pygame.Rect(center, button_y + 325, 200, 55)

        self.reset_button = pygame.Rect(20, self.height - 60, 180, 40)
        self.name_button = pygame.Rect(215, self.height - 60, 200, 40)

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


    def draw_reset_button(self):

        mouse = pygame.mouse.get_pos()

        color = (
            (180,50,50)
            if self.reset_button.collidepoint(mouse)
            else
            (140,40,40)
        )

        pygame.draw.rect(
            self.screen,
            color,
            self.reset_button,
            border_radius=8
        )

        label = self.small_font.render(
            "RESET SAVE",
            False,
            (255,200,200)
        )

        self.screen.blit(
            label,
            (
                self.reset_button.centerx - label.get_width()//2,
                self.reset_button.centery - label.get_height()//2
            )
        )


    def draw_name_button(self):

        mouse = pygame.mouse.get_pos()

        color = (
            (70, 90, 120)
            if self.name_button.collidepoint(mouse)
            else
            (50, 65, 90)
        )

        pygame.draw.rect(
            self.screen,
            color,
            self.name_button,
            border_radius=8
        )

        label = self.small_font.render(
            "CHANGE NAME",
            False,
            (210, 225, 245)
        )

        self.screen.blit(
            label,
            (
                self.name_button.centerx - label.get_width()//2,
                self.name_button.centery - label.get_height()//2
            )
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



    def run(self):

        while True:

            self.screen.fill(self.menu_color)

            self.draw_title()
            self.draw_widget()


            if not self.show_about and not self.show_reset_confirm:

                self.draw_button(self.start_button,"START")
                self.draw_button(self.exit_button,"EXIT")
                self.draw_button(self.about_button,"ABOUT")
                self.draw_button(self.codes_button,"CODES")
                self.draw_button(self.world_button, "WORLDS")
                self.draw_button(self.index_button, "INDEX")
                self.draw_reset_button()
                self.draw_name_button()



            if self.show_about:
                self.draw_about()


            if self.show_reset_confirm:

                yes_rect,no_rect = self.draw_reset_confirm()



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


                        elif self.reset_button.collidepoint(pos):

                            click_sound.play()
                            self.show_reset_confirm=True


                        elif self.name_button.collidepoint(pos):

                            click_sound.play()
                            return "rename"



            self.draw_leaderboard()

            pygame.display.flip()