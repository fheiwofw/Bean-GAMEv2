import pygame
from settings import *


DIMENSION_FOLDERS = ('../IMG/Dimensions', '../Dimensions', '../IMG/DIMENSIONS')
DIMENSION_SECONDS = 15
DROP_COUNT = 30

DROP_TABLE = [
    ("rainbow", 45, 150),
    ("gold", 20, 90),
    ("legendary", 15, 300),
    ("grenade", 12, 0),
    ("heart", 8, 0),
]


class Drop:
    def __init__(self, kind, image, value, bounds):
        width, height = bounds
        self.kind = kind
        self.value = value
        self.image = image
        self.rect = image.get_rect(topleft=(random.randint(40, width - 110),
                                            random.randint(40, height - 110)))

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)


class Dimension:
    def __init__(self, screen, player, player_sprite, bean, grenades):
        self.screen = screen
        self.player = player
        self.player_sprite = player_sprite
        self.bean = bean
        self.grenades = grenades

        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.big_font = pygame.font.SysFont("slkscr", 70)
        self.font = pygame.font.SysFont("slkscr", 40)
        self.small_font = pygame.font.SysFont("slkscr", 22)

        self.background = self.load_background()
        self.stars = self.make_stars()
        self.drops = [self.make_drop() for _ in range(DROP_COUNT)]
        self.earned = 0

    def load_background(self):
        for folder in DIMENSION_FOLDERS:
            if not os.path.isdir(folder):
                continue

            names = sorted(name for name in os.listdir(folder)
                           if name.lower().endswith(('.png', '.jpg', '.jpeg')))

            if names:
                path = os.path.join(folder, random.choice(names))
                image = pygame.image.load(path).convert()
                return pygame.transform.smoothscale(image, (self.width, self.height))

        return None

    def make_stars(self):
        return [(random.randint(0, self.width), random.randint(0, self.height),
                 random.randint(1, 3)) for _ in range(160)]

    def make_drop(self):
        kinds = [row[0] for row in DROP_TABLE]
        weights = [row[1] for row in DROP_TABLE]
        kind = random.choices(kinds, weights=weights)[0]
        value = dict((row[0], row[2]) for row in DROP_TABLE)[kind]

        return Drop(kind, self.image_for(kind), value, (self.width, self.height))

    def image_for(self, kind):
        return {
            "rainbow": self.bean.rainbow_bean,
            "gold": self.bean.gold_bean,
            "legendary": self.bean.legendary_bean,
            "grenade": self.bean.crate_bean,
            "heart": self.bean.heart_crate,
        }[kind]

    def run(self):
        start_pos = self.player.rect.topleft
        self.player.rect.center = (self.width // 2, self.height // 2)
        self.player.speed = self.player.base_speed

        hearts = 0
        frames = DIMENSION_SECONDS * 60

        while frames > 0:
            frames -= 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

            self.player_sprite.update()
            hearts += self.collect()
            self.draw(frames)

            pygame.display.flip()
            self.clock.tick(60)

        self.player.rect.topleft = start_pos
        return hearts

    def collect(self):
        hearts = 0

        for index, drop in enumerate(self.drops):
            if not self.player.rect.colliderect(drop.rect):
                continue

            collect_sound.play()

            if drop.kind == "grenade":
                self.grenades.add()
            elif drop.kind == "heart":
                hearts += 1
            else:
                self.bean.score += drop.value
                self.earned += drop.value

            self.drops[index] = self.make_drop()

        return hearts

    def draw(self, frames):
        self.draw_background()

        for drop in self.drops:
            drop.draw(self.screen)

        self.player_sprite.draw(self.screen)
        self.draw_hud(frames)

    def draw_background(self):
        if self.background:
            self.screen.blit(self.background, (0, 0))
            return

        self.screen.fill((26, 14, 46))

        for x, y, size in self.stars:
            pygame.draw.circle(self.screen, (210, 190, 245), (x, y), size)

    def draw_hud(self, frames):
        seconds = frames // 60 + 1
        clock_text = self.big_font.render(str(seconds), False, (255, 255, 255))
        shadow = self.big_font.render(str(seconds), False, (25, 10, 40))

        x = self.width // 2 - clock_text.get_width() // 2
        self.screen.blit(shadow, (x + 3, 21))
        self.screen.blit(clock_text, (x, 18))

        title = self.small_font.render("DIMENSION  -  GRAB EVERYTHING", False, (240, 225, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 96))

        score = self.font.render(f"BEAN SCORE: {self.bean.score}", False, (255, 255, 255))
        self.screen.blit(score, (10, 10))

        earned = self.small_font.render(f"+{self.earned} THIS TRIP", False, (255, 225, 140))
        self.screen.blit(earned, (14, 56))

        self.grenades.draw(self.width - 180, 14)


def run_dimension(screen, player, player_sprite, bean, grenades):
    return Dimension(screen, player, player_sprite, bean, grenades).run()