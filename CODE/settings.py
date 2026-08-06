import sys
import pygame
import math
import random
import os
import json

SCREEN_WIDTH, SCREEN_HEIGHT = 1280, 720

pygame.init()
pygame.mixer.init()

AUDIO_PATH = "../AUDIO"
IMG_PATH = "../IMG"

pygame.mixer.music.load(os.path.join(AUDIO_PATH, "music.mp3"))
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.3)

collect_sound = pygame.mixer.Sound(
    os.path.join(AUDIO_PATH, "coffee_collect.mp3")
)

click_sound = pygame.mixer.Sound(
    os.path.join(AUDIO_PATH, "click.mp3")
)


backgrounds = {
    "earth": pygame.transform.smoothscale(
        pygame.image.load(
            os.path.join(IMG_PATH, "MAP", "earth.png")
        ),
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    ),

    "water": pygame.transform.smoothscale(
        pygame.image.load(
            os.path.join(IMG_PATH, "MAP", "water.png")
        ),
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    ),

"fire": pygame.transform.smoothscale(
        pygame.image.load(
            os.path.join(IMG_PATH, "MAP", "fire.png")
        ),
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    ),
"moon": pygame.transform.smoothscale(
        pygame.image.load(
            os.path.join(IMG_PATH, "MAP", "moon_bg.png")
        ),
        (SCREEN_WIDTH, SCREEN_HEIGHT)

    )
}