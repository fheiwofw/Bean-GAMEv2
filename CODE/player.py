import pygame
import math
from settings import *


PLAYER_TALL = 120


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, screen_width, screen_height):
        super().__init__()
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.base_speed = 5
        self.speed = self.base_speed
        self.flip = False

        self.dx = 0
        self.dy = 0

        self.up = False
        self.down = True
        self.left = False
        self.right = False

        self.walk_index = 0

        self.idle_sprites = []
        self.walk_sprites = []

        self.idle_sprites.append(self.load_img("../IMG/PLAYER/down_idle/0.png"))
        self.idle_sprites.append(self.load_img("../IMG/PLAYER/up_idle/0.png"))
        self.idle_sprites.append(self.load_img("../IMG/PLAYER/right_idle/0.png"))
        self.idle_sprites.append(self.load_img("../IMG/PLAYER/left_idle/0.png"))

        for i in range(4):
            self.walk_sprites.append(self.load_img(f"../IMG/PLAYER/up/{i}.png"))

        for i in range(4):
            self.walk_sprites.append(self.load_img(f"../IMG/PLAYER/down/{i}.png"))

        for i in range(4):
            self.walk_sprites.append(self.load_img(f"../IMG/PLAYER/right/{i}.png"))

        for i in range(4):
            self.walk_sprites.append(self.load_img(f"../IMG/PLAYER/left/{i}.png"))

        self.image = self.idle_sprites[0]
        self.rect = self.image.get_rect(center=(x, y))

    def load_img(self, path):
        img = pygame.image.load(path).convert_alpha()
        wide = round(img.get_width() * PLAYER_TALL / img.get_height())

        return pygame.transform.smoothscale(img, (wide, PLAYER_TALL))

    def facing_angle(self):
        if self.up:
            return -math.pi / 2

        if self.left:
            return math.pi

        if self.right:
            return 0.0

        return math.pi / 2

    def update(self):
        keys = pygame.key.get_pressed()

        self.dx = 0
        self.dy = 0

        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.rect.top > 0:
            self.dy = -1
        elif (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.rect.bottom < self.screen_height:
            self.dy = 1

        if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.rect.left > 0:
            self.dx = -1
        elif (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.rect.right < self.screen_width:
            self.dx = 1

        moving = (self.dx != 0 or self.dy != 0)

        if moving:
            length = (self.dx ** 2 + self.dy ** 2) ** 0.5
            self.dx /= length
            self.dy /= length

            self.rect.x += self.dx * self.speed
            self.rect.y += self.dy * self.speed

        if self.dy < 0:
            self.up = True
            self.down = self.left = self.right = False
        elif self.dy > 0:
            self.down = True
            self.up = self.left = self.right = False
        elif self.dx < 0:
            self.left = True
            self.up = self.down = self.right = False
        elif self.dx > 0:
            self.right = True
            self.up = self.down = self.left = False

        if moving:
            self.walk_index += 0.2

            if self.up:
                frames = self.walk_sprites[0:4]
            elif self.down:
                frames = self.walk_sprites[4:8]
            elif self.right:
                frames = self.walk_sprites[8:12]
            else:
                frames = self.walk_sprites[12:16]

            frame = int(self.walk_index) % len(frames)
            self.image = frames[frame]
        else:
            self.walk_index = 0

            if self.up:
                self.image = self.idle_sprites[1]
            elif self.down:
                self.image = self.idle_sprites[0]
            elif self.right:
                self.image = self.idle_sprites[2]
            else:
                self.image = self.idle_sprites[3]