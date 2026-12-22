import pygame
from settings import *


ROWS = 6
COLUMNS = 5
LIVES = 3
BEANS_PER_ROW = 30
CROSS_BONUS = 120

TILE = 80
GAP = 10
GRID_WIDTH = COLUMNS * TILE + (COLUMNS - 1) * GAP
GRID_HEIGHT = ROWS * TILE + (ROWS - 1) * GAP

RAIN_SECONDS = 30
RAIN_TABLE = [
    ("normal", 50, 5),
    ("gold", 20, 10),
    ("rainbow", 15, 15),
    ("legendary", 5, 30),
    ("bomb", 25, 0),
]


def draw_bomb(screen, center, radius=20):
    pygame.draw.circle(screen, (18, 18, 22), center, radius)
    pygame.draw.circle(screen, (90, 90, 100), center, radius, 2)
    pygame.draw.line(screen, (160, 120, 60),
                     (center[0] + radius // 2, center[1] - radius + 4),
                     (center[0] + radius, center[1] - radius - 8), 3)
    pygame.draw.circle(screen, (250, 190, 70),
                       (center[0] + radius + 1, center[1] - radius - 10), 4)


class TileCrossing:
    def __init__(self, screen, multiplier=1):
        self.screen = screen
        self.multiplier = multiplier
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.grid_x = self.width // 2 - GRID_WIDTH // 2
        self.grid_y = 90

        self.title_font = pygame.font.SysFont("slkscr", 34)
        self.font = pygame.font.SysFont("slkscr", 26)
        self.small_font = pygame.font.SysFont("slkscr", 20)
        self.big_font = pygame.font.SysFont("slkscr", 64)

        self.column = COLUMNS // 2
        self.row = -1
        self.path = self.make_path(self.column)
        self.revealed = {}
        self.lives = LIVES
        self.beans = 0
        self.flash = 0

    def make_path(self, start):
        column = start
        path = []

        for _ in range(ROWS):
            options = [c for c in (column - 1, column, column + 1) if 0 <= c < COLUMNS]
            column = random.choice(options)
            path.append(column)

        return path

    def tile_rect(self, row, column):
        x = self.grid_x + column * (TILE + GAP)
        y = self.grid_y + (ROWS - 1 - row) * (TILE + GAP)
        return pygame.Rect(x, y, TILE, TILE)

    def reachable(self):
        if self.row + 1 >= ROWS:
            return []

        return [c for c in (self.column - 1, self.column, self.column + 1)
                if 0 <= c < COLUMNS]

    def marker_center(self):
        if self.row < 0:
            return self.tile_rect(0, self.column).centerx, self.grid_y + GRID_HEIGHT + 42

        return self.tile_rect(self.row, self.column).center

    def step(self, column):
        if column not in self.reachable():
            return

        target = self.row + 1
        safe = column == self.path[target]
        self.revealed[(target, column)] = "safe" if safe else "bomb"

        if safe:
            click_sound.play()
            self.row = target
            self.column = column
            self.beans += BEANS_PER_ROW * self.multiplier
            return

        self.lives -= 1
        self.flash = 20

    def run(self):
        result = "quit"

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return self.beans

                    if event.key in (pygame.K_LEFT, pygame.K_a):
                        self.step(self.column - 1)
                    elif event.key in (pygame.K_UP, pygame.K_w):
                        self.step(self.column)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.step(self.column + 1)

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for column in self.reachable():
                        if self.tile_rect(self.row + 1, column).collidepoint(event.pos):
                            self.step(column)

            if self.lives <= 0:
                result = "lose"
                break

            if self.row >= ROWS - 1:
                self.beans += CROSS_BONUS * self.multiplier
                result = "win"
                break

            self.draw()
            pygame.display.flip()
            self.clock.tick(60)

        self.show_result(result)
        return self.beans

    def draw(self):
        self.screen.fill((26, 32, 48))
        self.draw_grid()
        self.draw_marker()
        self.draw_hud()

        if self.flash > 0:
            self.flash -= 1
            overlay = pygame.Surface((self.width, self.height))
            overlay.fill((200, 40, 40))
            overlay.set_alpha(self.flash * 5)
            self.screen.blit(overlay, (0, 0))

    def draw_grid(self):
        reachable = self.reachable()

        for row in range(ROWS):
            for column in range(COLUMNS):
                rect = self.tile_rect(row, column)
                state = self.revealed.get((row, column))

                if state == "safe":
                    color = (70, 150, 85)
                elif state == "bomb":
                    color = (55, 40, 45)
                else:
                    color = (72, 84, 110)

                pygame.draw.rect(self.screen, color, rect, border_radius=10)

                if row == self.row + 1 and column in reachable:
                    pygame.draw.rect(self.screen, (245, 230, 140), rect, 4, border_radius=10)
                else:
                    pygame.draw.rect(self.screen, (32, 38, 54), rect, 2, border_radius=10)

                if state == "bomb":
                    draw_bomb(self.screen, rect.center)

    def draw_marker(self):
        x, y = self.marker_center()

        pygame.draw.circle(self.screen, (240, 225, 180), (int(x), int(y)), 20)
        pygame.draw.circle(self.screen, (120, 95, 60), (int(x), int(y)), 20, 3)
        pygame.draw.circle(self.screen, (40, 35, 30), (int(x) - 7, int(y) - 5), 3)
        pygame.draw.circle(self.screen, (40, 35, 30), (int(x) + 7, int(y) - 5), 3)

    def draw_hud(self):
        title = self.title_font.render("DON'T STEP ON THE WRONG TILE", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 26))

        hint = self.small_font.render(
            "A / W / D OR CLICK A GLOWING TILE  -  ESC TO LEAVE", False, (200, 210, 230))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 62))

        rows_text = self.font.render(f"ROW {self.row + 1} / {ROWS}", False, (255, 255, 255))
        self.screen.blit(rows_text, (40, 110))

        beans_text = self.font.render(f"BEANS {self.beans}", False, (255, 225, 140))
        self.screen.blit(beans_text, (40, 148))

        if self.multiplier > 1:
            mult = self.small_font.render(f"{self.multiplier}X PER ROW", False, (235, 200, 255))
            self.screen.blit(mult, (40, 182))

        for life in range(LIVES):
            color = (210, 60, 60) if life < self.lives else (70, 70, 70)
            pygame.draw.circle(self.screen, color, (self.width - 50 - life * 40, 124), 13)

    def show_result(self, result):
        if result == "win":
            headline = "YOU CROSSED!"
            color = (255, 235, 140)
        elif result == "lose":
            headline = "BOOM!"
            color = (240, 90, 90)
        else:
            return

        for _ in range(130):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.screen.fill((26, 32, 48))
            self.draw_grid()
            self.draw_hud()

            title = self.big_font.render(headline, False, color)
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 300))

            payout = self.font.render(f"+{self.beans} BEANS", False, (255, 255, 255))
            self.screen.blit(payout, (self.width // 2 - payout.get_width() // 2, 385))

            pygame.display.flip()
            self.clock.tick(60)


class Faller:
    def __init__(self, kind, image, value, width):
        self.kind = kind
        self.value = value
        self.image = image
        self.x = float(random.randint(30, width - 90))
        self.y = -70.0
        self.speed = random.uniform(3.2, 6.4)

    def rect(self):
        if self.image:
            return self.image.get_rect(topleft=(int(self.x), int(self.y)))

        return pygame.Rect(int(self.x), int(self.y), 42, 42)

    def update(self):
        self.y += self.speed

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, (int(self.x), int(self.y)))
        else:
            draw_bomb(screen, (int(self.x) + 21, int(self.y) + 21))


class BeanRain:
    def __init__(self, screen, multiplier, bean):
        self.screen = screen
        self.multiplier = multiplier
        self.bean = bean
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("slkscr", 34)
        self.font = pygame.font.SysFont("slkscr", 26)
        self.small_font = pygame.font.SysFont("slkscr", 20)
        self.big_font = pygame.font.SysFont("slkscr", 64)

        self.basket = pygame.Rect(self.width // 2 - 55, self.height - 92, 110, 46)
        self.fallers = []
        self.spawn_timer = 0
        self.lives = LIVES
        self.beans = 0
        self.caught = 0
        self.flash = 0
        self.frames = RAIN_SECONDS * 60

    def image_for(self, kind):
        return {
            "normal": self.bean.img,
            "gold": self.bean.gold_bean,
            "rainbow": self.bean.rainbow_bean,
            "legendary": self.bean.legendary_bean,
            "bomb": None,
        }[kind]

    def spawn_gap(self):
        done = 1 - self.frames / (RAIN_SECONDS * 60)
        return int(26 - done * 14)

    def spawn(self):
        self.spawn_timer -= 1

        if self.spawn_timer > 0:
            return

        self.spawn_timer = self.spawn_gap()

        kinds = [row[0] for row in RAIN_TABLE]
        weights = [row[1] for row in RAIN_TABLE]
        values = dict((row[0], row[2]) for row in RAIN_TABLE)

        kind = random.choices(kinds, weights=weights)[0]
        self.fallers.append(
            Faller(kind, self.image_for(kind), values[kind], self.width))

    def catch(self):
        kept = []

        for faller in self.fallers:
            rect = faller.rect()

            if rect.colliderect(self.basket):
                if faller.kind == "bomb":
                    self.lives -= 1
                    self.flash = 20
                else:
                    collect_sound.play()
                    self.beans += faller.value * self.multiplier
                    self.caught += 1
                continue

            if rect.top > self.height:
                continue

            kept.append(faller)

        self.fallers = kept

    def run(self):
        while self.frames > 0 and self.lives > 0:
            self.frames -= 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return self.beans

            self.basket.centerx = pygame.mouse.get_pos()[0]
            self.basket.clamp_ip(self.screen.get_rect())

            self.spawn()

            for faller in self.fallers:
                faller.update()

            self.catch()
            self.draw()

            pygame.display.flip()
            self.clock.tick(60)

        self.show_result("lose" if self.lives <= 0 else "win")
        return self.beans

    def draw(self):
        self.screen.fill((30, 40, 58))

        for faller in self.fallers:
            faller.draw(self.screen)

        self.draw_basket()
        self.draw_hud()

        if self.flash > 0:
            self.flash -= 1
            overlay = pygame.Surface((self.width, self.height))
            overlay.fill((200, 40, 40))
            overlay.set_alpha(self.flash * 5)
            self.screen.blit(overlay, (0, 0))

    def draw_basket(self):
        rect = self.basket
        points = [(rect.left, rect.top), (rect.right, rect.top),
                  (rect.right - 14, rect.bottom), (rect.left + 14, rect.bottom)]

        pygame.draw.polygon(self.screen, (150, 110, 60), points)
        pygame.draw.polygon(self.screen, (90, 62, 32), points, 3)
        pygame.draw.rect(self.screen, (190, 145, 85), (rect.left, rect.top, rect.width, 8))

    def draw_hud(self):
        title = self.title_font.render("BEAN RAIN", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 20))

        hint = self.small_font.render(
            "MOVE THE BASKET WITH THE MOUSE  -  DODGE THE BOMBS", False, (200, 210, 230))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 56))

        seconds = self.frames // 60 + 1
        clock_text = self.font.render(f"{seconds}s", False, (255, 255, 255))
        self.screen.blit(clock_text, (self.width // 2 - clock_text.get_width() // 2, 86))

        beans_text = self.font.render(f"BEANS {self.beans}", False, (255, 225, 140))
        self.screen.blit(beans_text, (40, 100))

        caught_text = self.small_font.render(f"CAUGHT {self.caught}", False, (220, 230, 245))
        self.screen.blit(caught_text, (40, 134))

        for life in range(LIVES):
            color = (210, 60, 60) if life < self.lives else (70, 70, 70)
            pygame.draw.circle(self.screen, color, (self.width - 50 - life * 40, 110), 13)

    def show_result(self, result):
        headline = "TIME!" if result == "win" else "BLOWN UP!"
        color = (255, 235, 140) if result == "win" else (240, 90, 90)

        for _ in range(130):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.screen.fill((30, 40, 58))
            self.draw_basket()
            self.draw_hud()

            title = self.big_font.render(headline, False, color)
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 300))

            payout = self.font.render(f"+{self.beans} BEANS", False, (255, 255, 255))
            self.screen.blit(payout, (self.width // 2 - payout.get_width() // 2, 385))

            pygame.display.flip()
            self.clock.tick(60)


class Picker:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont("slkscr", 50)
        self.font = pygame.font.SysFont("slkscr", 30)
        self.small_font = pygame.font.SysFont("slkscr", 20)

        self.cards = [
            (pygame.Rect(170, 210, 420, 300), "tiles", "TILE CROSSING",
             ["SIX ROWS OF TILES", "ONE IS SAFE PER ROW", "BOMBS UNDER THE REST"], (72, 84, 110)),
            (pygame.Rect(690, 210, 420, 300), "rain", "BEAN RAIN",
             ["CATCH FALLING BEANS", "FOR THIRTY SECONDS", "DODGE THE BOMBS"], (60, 110, 95)),
        ]

        self.back = pygame.Rect(40, 620, 160, 50)

    def run(self):
        while True:
            self.screen.fill((26, 32, 48))

            title = self.title_font.render("MINIGAMES", False, (255, 255, 255))
            self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 90))

            mouse = pygame.mouse.get_pos()

            for rect, key, name, lines, color in self.cards:
                shade = tuple(min(c + 22, 255) for c in color) if rect.collidepoint(mouse) else color

                pygame.draw.rect(self.screen, shade, rect, border_radius=20)
                pygame.draw.rect(self.screen, (255, 255, 255), rect, 3, border_radius=20)

                label = self.font.render(name, False, (255, 255, 255))
                self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 40))

                for index, line in enumerate(lines):
                    text = self.small_font.render(line, False, (225, 232, 245))
                    self.screen.blit(text, (rect.centerx - text.get_width() // 2,
                                            rect.y + 130 + index * 34))

            back_color = (90, 90, 90) if self.back.collidepoint(mouse) else (60, 60, 60)
            pygame.draw.rect(self.screen, back_color, self.back, border_radius=12)
            pygame.draw.rect(self.screen, (255, 255, 255), self.back, 2, border_radius=12)

            back_text = self.small_font.render("BACK", False, (255, 255, 255))
            self.screen.blit(back_text, (self.back.centerx - back_text.get_width() // 2,
                                         self.back.centery - back_text.get_height() // 2))

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return None

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.back.collidepoint(event.pos):
                        click_sound.play()
                        return None

                    for rect, key, name, lines, color in self.cards:
                        if rect.collidepoint(event.pos):
                            click_sound.play()
                            return key

            pygame.display.flip()
            self.clock.tick(60)


def run_minigame(screen, multiplier, bean):
    choice = Picker(screen).run()

    if choice == "tiles":
        return TileCrossing(screen, multiplier).run()

    if choice == "rain":
        return BeanRain(screen, multiplier, bean).run()

    return 0