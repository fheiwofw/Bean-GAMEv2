import pygame

import polish


LIFE = 54
RISE = 46
POP_FRAMES = 8
POP_FROM = 0.55
HOLD = 0.55
SHADOW = (24, 18, 14)


class FloatingText:
    fonts = {}

    def __init__(self, x, y, text, color=(255, 255, 255), size=40):
        self.x = x
        self.y = y
        self.life = LIFE
        self.body = self.face(size).render(text, False, color)
        self.shade = self.face(size).render(text, False, SHADOW)

    @classmethod
    def face(cls, size):
        if size not in cls.fonts:
            cls.fonts[size] = pygame.font.SysFont("slkscr", size)

        return cls.fonts[size]

    def update(self):
        self.life -= 1

    def alive(self):
        return self.life > 0

    def age(self):
        return 1 - self.life / LIFE

    def scale(self):
        done = min(1.0, (LIFE - self.life) / POP_FRAMES)

        return POP_FROM + (1 - POP_FROM) * polish.ease_out(done)

    def alpha(self):
        done = self.age()

        if done <= HOLD:
            return 255

        return int(255 * (1 - polish.ease_out((done - HOLD) / (1 - HOLD))))

    def draw(self, screen):
        body, shade = self.body, self.shade
        grow = self.scale()

        if grow < 0.995:
            size = (max(1, int(body.get_width() * grow)),
                    max(1, int(body.get_height() * grow)))
            body = pygame.transform.scale(body, size)
            shade = pygame.transform.scale(shade, size)

        fade = self.alpha()
        body.set_alpha(fade)
        shade.set_alpha(fade // 2)

        spot = body.get_rect(midbottom=(int(self.x),
                                        int(self.y - polish.ease_out(self.age()) * RISE)))

        screen.blit(shade, spot.move(2, 2))
        screen.blit(body, spot)
