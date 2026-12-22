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

collect_sound = pygame.mixer.Sound(
    os.path.join(AUDIO_PATH, "coffee_collect.mp3")
)

click_sound = pygame.mixer.Sound(
    os.path.join(AUDIO_PATH, "click.mp3")
)


def load_map(filename):
    return pygame.transform.smoothscale(
        pygame.image.load(
            os.path.join(IMG_PATH, "MAP", filename)
        ),
        (SCREEN_WIDTH, SCREEN_HEIGHT)
    )


backgrounds = {
    "earth": load_map("earth.png"),
    "water": load_map("water.png"),
    "fire": load_map("fire.png"),
    "moon": load_map("moon_bg.png"),
    "end": load_map("end.png")
}