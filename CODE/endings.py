import pygame

import polish
import story
import cutscene

from coderain import CodeRain
from settings import click_sound


ENDINGS = [
    {
        "num": 1,
        "key": "victory",
        "video": "ending_victory",
        "name": "THE THOUSANDTH GOOBER",
        "color": (150, 255, 170),
        "lines": [
            "A THOUSAND GOOBERS. YOU COUNTED EVERY ONE.",
            "THE CODE STOPS FALLING. THE PLANET GOES QUIET.",
            "SOMEWHERE A KETTLE BOILS. YOU ARE GOING HOME.",
        ],
    },
    {
        "num": 2,
        "key": "give_up",
        "video": "ending_give_up",
        "name": "WALKED HOME",
        "color": (205, 205, 215),
        "lines": [
            "YOU PUT THE GUN DOWN AND WALKED INTO THE CODE.",
            "NOBODY STOPPED YOU. THAT WAS THE WORST PART.",
            "SHREKBOGER DOES NOT MISS WHAT IT DOES NOT KEEP.",
        ],
    },
    {
        "num": 3,
        "key": "goobers",
        "video": "ending_goobers",
        "name": "GROUND, ROASTED, GONE",
        "color": (255, 120, 110),
        "lines": [
            "THE GOOBERS GOT THERE FIRST.",
            "ALL OF THEM. AT ONCE. POLITELY.",
            "YOU WERE ALWAYS A BEAN. BEANS GET ROASTED.",
        ],
    },
    {
        "num": 4,
        "key": "gun_stolen",
        "video": "ending_gun_stolen",
        "name": "UNARMED AND UNAMUSED",
        "color": (255, 205, 120),
        "lines": [
            "ONE HEART LEFT AND ONE GOOBER WITH AN IDEA.",
            "IT TOOK THE GUN. IT DID NOT EVEN RUN.",
            "IT JUST STOOD THERE, HOLDING IT, LOOKING AT YOU.",
        ],
    },
    {
        "num": 5,
        "key": "boss",
        "video": "ending_boss",
        "name": "FED TO THE GRINDER",
        "color": (200, 140, 255),
        "lines": [
            "THE BIG ONE WAS NEVER A GOOBER.",
            "IT IS WHAT THE CODE DREAMS UP WHEN IT GETS BORED.",
            "YOU WERE A ROUNDING ERROR.",
        ],
    },
]

TOTAL = len(ENDINGS)
LINE_EVERY = 34
HIDDEN_NAME = "? ? ? ? ?"


def entry_for(key):
    for ending in ENDINGS:
        if ending["key"] == key:
            return ending

    return None


def backdrop(screen, rain, dt):
    screen.fill((2, 6, 3))
    rain.update(dt)
    rain.draw(screen)

    veil = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    veil.fill((0, 0, 0, 185))
    screen.blit(veil, (0, 0))


def show_ending(screen, state, key, kills):
    """Play the ending for `key`, record it, and sit on the result screen."""
    ending = entry_for(key)

    if ending is None:
        return

    story.discover(state, key)
    cutscene.play(screen, ending["video"])

    width, height = screen.get_size()
    rain = CodeRain((width, height))
    clock = pygame.time.Clock()

    number_font = pygame.font.SysFont("slkscr", 26)
    title_font = pygame.font.SysFont("slkscr", 52)
    line_font = pygame.font.SysFont("slkscr", 24)
    small_font = pygame.font.SysFont("slkscr", 22)

    panel = pygame.Rect(width // 2 - 430, 120, 860, 400)
    button = pygame.Rect(width // 2 - 150, 560, 300, 60)
    hover = polish.Hover()
    shown = 0

    while True:
        dt = clock.tick(60) / 1000.0
        shown += 1
        revealed = shown // LINE_EVERY

        backdrop(screen, rain, dt)

        polish.drop(screen, panel, (0, 14, 4), 8, 14)
        polish.plate(screen, panel, (10, 22, 12), ending["color"], radius=14, sheen=False)

        tag = number_font.render(f"ENDING {ending['num']} / {TOTAL}", False, ending["color"])
        screen.blit(tag, (panel.centerx - tag.get_width() // 2, panel.y + 34))

        title = title_font.render(ending["name"], False, (240, 255, 242))
        screen.blit(title, (panel.centerx - title.get_width() // 2, panel.y + 86))

        for index, line in enumerate(ending["lines"]):
            if index > revealed:
                break

            fade = min(1.0, (shown - index * LINE_EVERY) / LINE_EVERY)
            text = line_font.render(line, False, (198, 228, 204))
            text.set_alpha(int(255 * polish.ease_out(fade)))
            screen.blit(text, (panel.centerx - text.get_width() // 2,
                               panel.y + 190 + index * 42))

        kill_text = small_font.render(f"GOOBERS ELIMINATED: {kills}", False, (150, 196, 158))
        screen.blit(kill_text, (panel.centerx - kill_text.get_width() // 2, panel.bottom - 86))

        progress = small_font.render(
            f"ENDINGS DISCOVERED: {story.discovered_count(state)} / {TOTAL}",
            False, (235, 225, 150))
        screen.blit(progress, (panel.centerx - progress.get_width() // 2, panel.bottom - 54))

        amount = hover.update("continue", button.collidepoint(pygame.mouse.get_pos()))
        box = polish.lift(button, amount)
        polish.drop(screen, box, (0, 14, 4), 6 - int(3 * amount), 12)
        polish.plate(screen, box, polish.mix((16, 40, 20), (30, 78, 38), amount),
                     ending["color"], radius=12)

        label = line_font.render("CONTINUE", False, (236, 255, 238))
        screen.blit(label, (box.centerx - label.get_width() // 2,
                            box.centery - label.get_height() // 2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                if shown < len(ending["lines"]) * LINE_EVERY:
                    shown = len(ending["lines"]) * LINE_EVERY
                elif event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                    click_sound.play()
                    return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if shown < len(ending["lines"]) * LINE_EVERY:
                    shown = len(ending["lines"]) * LINE_EVERY
                elif button.collidepoint(event.pos):
                    click_sound.play()
                    return

        pygame.display.flip()


def collection_screen(screen, state):
    """ENDINGS DISCOVERED x/5. Undiscovered rows stay blank on purpose."""
    width, height = screen.get_size()
    rain = CodeRain((width, height))
    clock = pygame.time.Clock()

    title_font = pygame.font.SysFont("slkscr", 48)
    row_font = pygame.font.SysFont("slkscr", 28)
    small_font = pygame.font.SysFont("slkscr", 20)

    back = pygame.Rect(width // 2 - 110, height - 86, 220, 54)
    hover = polish.Hover()

    def row_rect(index):
        return pygame.Rect(width // 2 - 400, 190 + index * 76, 800, 64)

    while True:
        dt = clock.tick(60) / 1000.0
        backdrop(screen, rain, dt)

        title = title_font.render("ENDINGS", False, (160, 255, 180))
        screen.blit(title, (width // 2 - title.get_width() // 2, 70))

        count = row_font.render(
            f"DISCOVERED: {story.discovered_count(state)} / {TOTAL}", False, (235, 225, 150))
        screen.blit(count, (width // 2 - count.get_width() // 2, 130))

        for index, ending in enumerate(ENDINGS):
            rect = row_rect(index)
            known = story.found(state, ending["key"])
            edge = ending["color"] if known else (54, 72, 58)

            polish.plate(screen, rect, (10, 22, 13) if known else (8, 14, 9),
                         edge, radius=10, sheen=False)
            pygame.draw.rect(screen, edge, (rect.x + 4, rect.y + 10, 5, rect.height - 20))

            number = row_font.render(f"{ending['num']}", False, edge)
            screen.blit(number, (rect.x + 26, rect.centery - number.get_height() // 2))

            name = row_font.render(ending["name"] if known else HIDDEN_NAME, False,
                                   (238, 252, 240) if known else (76, 96, 80))
            screen.blit(name, (rect.x + 76, rect.centery - name.get_height() // 2))

            mark = small_font.render("FOUND" if known else "UNDISCOVERED", False,
                                     (170, 240, 180) if known else (80, 100, 84))
            screen.blit(mark, (rect.right - 24 - mark.get_width(),
                               rect.centery - mark.get_height() // 2))

        amount = hover.update("back", back.collidepoint(pygame.mouse.get_pos()))
        box = polish.lift(back, amount)
        polish.plate(screen, box, polish.mix((16, 40, 20), (30, 78, 38), amount),
                     (150, 230, 165), radius=12)
        label = row_font.render("BACK", False, (236, 255, 238))
        screen.blit(label, (box.centerx - label.get_width() // 2,
                            box.centery - label.get_height() // 2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

            if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and back.collidepoint(event.pos)):
                click_sound.play()
                return

        pygame.display.flip()
