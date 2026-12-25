import pygame

import gear
import polish

from settings import *


MINI_FOLDER = "Mini"
MINI_SCALE = 2
MINI_FRAMES = {"idle": 4, "walk": 4, "jump": 4, "hurt": 3, "death": 6}
MINI_IDLE_HOLD = 10
MINI_HURT_HOLD = 7
MINI_DEATH_HOLD = 9

BASKET_FOLDER = "Basket"
BASKET_ART = "basket_0.png"
BASKET_SCALE = 2
BASKET_W = 88
BASKET_PIVOT = (41, 12)
BASKET_SPIN_STEP = 1

BOOM_FOLDER = "Boom"
BOMB_SCALE = 2
BOMB_FRAMES = 3
BOMB_HOLD = 5
BLAST_SCALE = 3
BLAST_FRAMES = 12
BLAST_HOLD = 3


class Blast:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tick = 0

    def update(self):
        self.tick += 1

    def done(self):
        return self.tick >= BLAST_FRAMES * BLAST_HOLD

    def draw(self, screen):
        index = min(BLAST_FRAMES - 1, self.tick // BLAST_HOLD)
        art = gear.load_sprite(BOOM_FOLDER, f"blast_{index}.png", BLAST_SCALE)
        screen.blit(art, art.get_rect(center=(int(self.x), int(self.y))))


ROWS = 6
COLUMNS = 5
LIVES = 3
BEANS_PER_ROW = 30
CROSS_BONUS = 120

HOP_FRAMES = 11
HOP_HEIGHT = 30
POP_FRAMES = 14
SHAKE_FRAMES = 16
SHAKE_SWING = 10


class Spark:
    def __init__(self, x, y, color, spread=2.6, life=22):
        self.x = float(x)
        self.y = float(y)
        self.vx = random.uniform(-spread, spread)
        self.vy = random.uniform(-spread * 1.6, -0.4)
        self.color = color
        self.life = life
        self.full = life
        self.size = random.randint(3, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.22
        self.life -= 1

    def alive(self):
        return self.life > 0

    def draw(self, screen):
        share = self.life / self.full
        size = max(1, int(self.size * share))
        pygame.draw.rect(screen, self.color,
                         (int(self.x) - size // 2, int(self.y) - size // 2, size, size))


def burst(sparks, center, color, count=10, spread=2.6):
    for _ in range(count):
        sparks.append(Spark(center[0], center[1], color, spread))

TILE = 80
GAP = 10
GRID_WIDTH = COLUMNS * TILE + (COLUMNS - 1) * GAP
GRID_HEIGHT = ROWS * TILE + (ROWS - 1) * GAP

RAIN_SECONDS = 30
CATCH_COLORS = {
    "normal": (236, 206, 160),
    "gold": (255, 221, 110),
    "rainbow": (255, 168, 228),
    "legendary": (170, 240, 255),
}
RAIN_TABLE = [
    ("normal", 50, 5),
    ("gold", 20, 10),
    ("rainbow", 15, 15),
    ("legendary", 5, 30),
    ("bomb", 25, 0),
]


def draw_bomb(screen, center, radius=20, frame=0):
    art = gear.load_sprite(BOOM_FOLDER, f"bomb_{frame % BOMB_FRAMES}.png", BOMB_SCALE)
    screen.blit(art, art.get_rect(center=center))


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

        self.hop = 0
        self.hop_from = (0, 0)
        self.hop_to = (0, 0)
        self.pops = {}
        self.sparks = []
        self.shake = 0
        self.shift = (0, 0)
        self.purse = polish.Slider(0.0, speed=0.18)
        self.beat = 0
        self.dead_for = 0
        self.blasts = []

    def make_path(self, start):
        column = start
        path = []

        for _ in range(ROWS):
            options = [c for c in (column - 1, column, column + 1) if 0 <= c < COLUMNS]
            column = random.choice(options)
            path.append(column)

        return path

    def tile_rect(self, row, column, shifted=False):
        x = self.grid_x + column * (TILE + GAP)
        y = self.grid_y + (ROWS - 1 - row) * (TILE + GAP)
        rect = pygame.Rect(x, y, TILE, TILE)

        return rect.move(*self.shift) if shifted else rect

    def reachable(self):
        if self.row + 1 >= ROWS:
            return []

        return [c for c in (self.column - 1, self.column, self.column + 1)
                if 0 <= c < COLUMNS]

    def resting_center(self):
        if self.row < 0:
            return self.tile_rect(0, self.column).centerx, self.grid_y + GRID_HEIGHT + 42

        return self.tile_rect(self.row, self.column).center

    def marker_center(self):
        if self.hop <= 0:
            return self.resting_center()

        along = 1 - self.hop / HOP_FRAMES
        eased = polish.ease_out(along)

        x = self.hop_from[0] + (self.hop_to[0] - self.hop_from[0]) * eased
        y = self.hop_from[1] + (self.hop_to[1] - self.hop_from[1]) * eased

        return x, y - math.sin(along * math.pi) * HOP_HEIGHT

    def settled(self):
        return self.hop <= 0 and self.shake <= 0

    def step(self, column):
        if self.hop > 0 or column not in self.reachable():
            return

        target = self.row + 1
        safe = column == self.path[target]
        self.revealed[(target, column)] = "safe" if safe else "bomb"
        landing = self.tile_rect(target, column)

        if safe:
            click_sound.play()
            self.hop_from = self.resting_center()
            self.hop_to = landing.center
            self.hop = HOP_FRAMES
            self.pops[(target, column)] = POP_FRAMES
            self.row = target
            self.column = column
            self.beans += BEANS_PER_ROW * self.multiplier
            return

        self.lives -= 1
        self.flash = 20
        self.shake = SHAKE_FRAMES
        self.pops[(target, column)] = POP_FRAMES
        self.blasts.append(Blast(*landing.center))
        burst(self.sparks, landing.center, (250, 160, 70), 18, 3.6)

    def advance(self):
        if self.hop > 0:
            self.hop -= 1

            if self.hop == 0:
                burst(self.sparks, self.resting_center(), (226, 210, 160), 9, 2.0)

        if self.shake > 0:
            self.shake -= 1

        for key in list(self.pops):
            self.pops[key] -= 1

            if self.pops[key] <= 0:
                self.pops.pop(key)

        for spark in self.sparks:
            spark.update()

        self.sparks = [s for s in self.sparks if s.alive()]
        self.beat += 1

        for blast in self.blasts:
            blast.update()

        self.blasts = [b for b in self.blasts if not b.done()]

        if self.lives <= 0:
            self.dead_for += 1

        if self.shake > 0:
            amount = self.shake / SHAKE_FRAMES
            self.shift = (int(random.uniform(-1, 1) * SHAKE_SWING * amount),
                          int(random.uniform(-1, 1) * SHAKE_SWING * amount))
        else:
            self.shift = (0, 0)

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

            self.advance()

            if self.settled():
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

        for spark in self.sparks:
            spark.draw(self.screen)

        for blast in self.blasts:
            blast.draw(self.screen)

        self.draw_hud()

        if self.flash > 0:
            self.flash -= 1
            overlay = pygame.Surface((self.width, self.height))
            overlay.fill((200, 40, 40))
            overlay.set_alpha(self.flash * 5)
            self.screen.blit(overlay, (0, 0))

    def draw_grid(self):
        reachable = self.reachable()
        pulse = polish.breathe(self.beat, 0.14, 1.0)

        for row in range(ROWS):
            for column in range(COLUMNS):
                rect = self.tile_rect(row, column, shifted=True)
                state = self.revealed.get((row, column))
                pop = self.pops.get((row, column), 0) / POP_FRAMES

                if pop:
                    rect = rect.inflate(int(10 * pop), int(10 * pop))

                if state == "safe":
                    color = polish.mix((70, 150, 85), (190, 255, 200), pop)
                elif state == "bomb":
                    color = polish.mix((55, 40, 45), (255, 170, 120), pop)
                else:
                    color = (72, 84, 110)

                polish.drop(self.screen, rect, (16, 20, 32), 4, 10)
                pygame.draw.rect(self.screen, color, rect, border_radius=10)

                if row == self.row + 1 and column in reachable and self.settled():
                    edge = polish.mix((190, 170, 90), (255, 244, 170), pulse)
                    pygame.draw.rect(self.screen, edge, rect, 4, border_radius=10)
                else:
                    pygame.draw.rect(self.screen, (32, 38, 54), rect, 2, border_radius=10)

                if state == "bomb":
                    draw_bomb(self.screen, rect.center)

    def marker_pose(self):
        if self.lives <= 0:
            return "death", min(MINI_FRAMES["death"] - 1, self.dead_for // MINI_DEATH_HOLD)

        if self.flash > 0:
            return "hurt", (self.beat // MINI_HURT_HOLD) % MINI_FRAMES["hurt"]

        if self.hop > 0:
            along = 1 - self.hop / HOP_FRAMES
            return "jump", min(MINI_FRAMES["jump"] - 1, int(along * MINI_FRAMES["jump"]))

        return "idle", (self.beat // MINI_IDLE_HOLD) % MINI_FRAMES["idle"]

    def draw_marker(self):
        x, y = self.marker_center()
        x += self.shift[0]
        y += self.shift[1]

        if self.hop > 0:
            ground = self.tile_rect(max(0, self.row), self.column, shifted=True).centery
            shade = polish.soft_shadow(26, 10, 70)
            self.screen.blit(shade, shade.get_rect(center=(int(x), ground + 12)))

        row, index = self.marker_pose()
        art = gear.load_sprite(MINI_FOLDER, f"mini_{row}_{index}.png", MINI_SCALE)
        self.screen.blit(art, art.get_rect(midbottom=(int(x), int(y) + 26)))

    def draw_hud(self):
        title = self.title_font.render("DON'T STEP ON THE WRONG TILE", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 26))

        hint = self.small_font.render(
            "A / W / D OR CLICK A GLOWING TILE  -  ESC TO LEAVE", False, (200, 210, 230))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 62))

        rows_text = self.font.render(f"ROW {self.row + 1} / {ROWS}", False, (255, 255, 255))
        self.screen.blit(rows_text, (40, 110))

        showing = int(round(self.purse.to(float(self.beans))))
        beans_text = self.font.render(f"BEANS {showing}", False, (255, 225, 140))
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

        if result == "win":
            burst(self.sparks, (self.width // 2, 340), (255, 235, 150), 40, 5.0)
        else:
            burst(self.sparks, self.resting_center(), (250, 120, 90), 30, 4.5)

        for frame in range(150):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if frame > 24 and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return

            self.advance()

            self.screen.fill((26, 32, 48))
            self.draw_grid()
            self.draw_marker()

            for spark in self.sparks:
                spark.draw(self.screen)

            self.draw_hud()

            grown = polish.ease_out(min(1.0, frame / 18))
            title = self.big_font.render(headline, False, color)

            if grown < 0.999:
                title = pygame.transform.scale(
                    title, (max(1, int(title.get_width() * grown)),
                            max(1, int(title.get_height() * grown))))

            self.screen.blit(title, (self.width // 2 - title.get_width() // 2,
                                     340 - title.get_height() // 2))

            if frame > 14:
                payout = self.font.render(f"+{self.beans} BEANS", False, (255, 255, 255))
                self.screen.blit(payout, (self.width // 2 - payout.get_width() // 2, 395))

            if frame > 30:
                nudge = self.small_font.render("PRESS ANY KEY", False, (170, 180, 200))
                self.screen.blit(nudge, (self.width // 2 - nudge.get_width() // 2, 448))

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
        self.drift = random.uniform(-0.7, 0.7)
        self.limit = width
        self.age = random.randint(0, BOMB_FRAMES * BOMB_HOLD)

    def rect(self):
        if self.image:
            return self.image.get_rect(topleft=(int(self.x), int(self.y)))

        return pygame.Rect(int(self.x), int(self.y), 42, 42)

    def update(self):
        self.y += self.speed
        self.x += self.drift
        self.age += 1

        if not 20 <= self.x <= self.limit - 70:
            self.drift = -self.drift

    def draw(self, screen):
        if self.image:
            screen.blit(self.image, (int(self.x), int(self.y)))
        else:
            draw_bomb(screen, (int(self.x) + 21, int(self.y) + 21),
                      frame=self.age // BOMB_HOLD)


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

        self.basket = pygame.Rect(self.width // 2 - BASKET_W // 2,
                                  self.height - 92, BASKET_W, 46)
        self.fallers = []
        self.spawn_timer = 0
        self.lives = LIVES
        self.beans = 0
        self.caught = 0
        self.flash = 0
        self.frames = RAIN_SECONDS * 60

        self.sparks = []
        self.shake = 0
        self.shift = (0, 0)
        self.purse = polish.Slider(0.0, speed=0.2)
        self.pop = 0.0
        self.hang = polish.Hanging()
        self.hang.rest(self.basket.centerx)
        self.dt = 1 / 60
        self.blasts = []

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
                    self.shake = SHAKE_FRAMES
                    self.blasts.append(Blast(rect.centerx, rect.centery))
                    burst(self.sparks, rect.center, (250, 150, 80), 20, 3.8)
                else:
                    collect_sound.play()
                    self.beans += faller.value * self.multiplier
                    self.caught += 1
                    self.pop = 1.0
                    burst(self.sparks, rect.center, CATCH_COLORS[faller.kind], 10, 2.4)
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

            self.basket.centerx = int(polish.approach(
                self.basket.centerx, pygame.mouse.get_pos()[0], 0.4))
            self.basket.clamp_ip(self.screen.get_rect())

            self.spawn()

            for faller in self.fallers:
                faller.update()

            self.catch()
            self.advance()
            self.draw()

            pygame.display.flip()
            self.dt = self.clock.tick(60) / 1000.0

        self.show_result("lose" if self.lives <= 0 else "win")
        return self.beans

    def advance(self):
        if self.shake > 0:
            self.shake -= 1
            amount = self.shake / SHAKE_FRAMES
            self.shift = (int(random.uniform(-1, 1) * SHAKE_SWING * amount),
                          int(random.uniform(-1, 1) * SHAKE_SWING * amount))
        else:
            self.shift = (0, 0)

        self.pop = polish.approach(self.pop, 0.0, 0.14)

        self.hang.step(self.basket.centerx, self.dt)

        for spark in self.sparks:
            spark.update()

        self.sparks = [s for s in self.sparks if s.alive()]

        for blast in self.blasts:
            blast.update()

        self.blasts = [b for b in self.blasts if not b.done()]

    def draw(self):
        self.screen.fill((30, 40, 58))

        for faller in self.fallers:
            faller.draw(self.screen)

        self.draw_basket()

        for spark in self.sparks:
            spark.draw(self.screen)

        for blast in self.blasts:
            blast.draw(self.screen)

        self.draw_hud()

        if self.flash > 0:
            self.flash -= 1
            overlay = pygame.Surface((self.width, self.height))
            overlay.fill((200, 40, 40))
            overlay.set_alpha(self.flash * 5)
            self.screen.blit(overlay, (0, 0))

    def draw_basket(self):
        rect = self.basket.move(*self.shift)
        angle = self.hang.degrees()
        art = gear.load_sprite(BASKET_FOLDER, BASKET_ART, BASKET_SCALE)
        turned = gear.turned_sprite(BASKET_FOLDER, BASKET_ART, BASKET_SCALE,
                                    angle, BASKET_SPIN_STEP)

        pivot = (rect.centerx + BASKET_PIVOT[0] - art.get_width() // 2,
                 rect.centery + BASKET_PIVOT[1] - art.get_height() // 2
                 + int(4 * self.pop))

        self.screen.blit(turned, polish.hung_rect(art, turned, angle, pivot, BASKET_PIVOT))

    def draw_hud(self):
        title = self.title_font.render("BEAN RAIN", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 20))

        hint = self.small_font.render(
            "MOVE THE BASKET WITH THE MOUSE  -  DODGE THE BOMBS", False, (200, 210, 230))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 56))

        seconds = self.frames // 60 + 1
        clock_text = self.font.render(f"{seconds}s", False, (255, 255, 255))
        self.screen.blit(clock_text, (self.width // 2 - clock_text.get_width() // 2, 86))

        showing = int(round(self.purse.to(float(self.beans))))
        beans_text = self.font.render(f"BEANS {showing}", False,
                                      polish.mix((255, 225, 140), (255, 255, 255), self.pop))
        self.screen.blit(beans_text, (40, 100))

        caught_text = self.small_font.render(f"CAUGHT {self.caught}", False, (220, 230, 245))
        self.screen.blit(caught_text, (40, 134))

        for life in range(LIVES):
            color = (210, 60, 60) if life < self.lives else (70, 70, 70)
            pygame.draw.circle(self.screen, color, (self.width - 50 - life * 40, 110), 13)

    def show_result(self, result):
        headline = "TIME!" if result == "win" else "BLOWN UP!"
        color = (255, 235, 140) if result == "win" else (240, 90, 90)
        burst(self.sparks, (self.width // 2, 340), color, 40, 5.0)

        for frame in range(150):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if frame > 24 and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    return

            self.advance()

            self.screen.fill((30, 40, 58))
            self.draw_basket()

            for spark in self.sparks:
                spark.draw(self.screen)

            self.draw_hud()

            grown = polish.ease_out(min(1.0, frame / 18))
            title = self.big_font.render(headline, False, color)

            if grown < 0.999:
                title = pygame.transform.scale(
                    title, (max(1, int(title.get_width() * grown)),
                            max(1, int(title.get_height() * grown))))

            self.screen.blit(title, (self.width // 2 - title.get_width() // 2,
                                     340 - title.get_height() // 2))

            if frame > 14:
                payout = self.font.render(f"+{self.beans} BEANS", False, (255, 255, 255))
                self.screen.blit(payout, (self.width // 2 - payout.get_width() // 2, 395))

            if frame > 30:
                nudge = self.small_font.render("PRESS ANY KEY", False, (170, 180, 200))
                self.screen.blit(nudge, (self.width // 2 - nudge.get_width() // 2, 448))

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