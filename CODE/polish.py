import math

import pygame


HOVER_SPEED = 0.22
BAR_SPEED = 0.14
PRESS_FRAMES = 9

HANG_SUBSTEP = 0.004
HANG_FAST_TAU = 0.03
HANG_SLOW_TAU = 0.16
HANG_SPAN = 0.10
HANG_MAX_DT = 0.05

_shadows = {}


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    if t < 0.5:
        return 4 * t ** 3

    return 1 - (-2 * t + 2) ** 3 / 2


def approach(current, target, speed):
    moved = current + (target - current) * speed

    return target if abs(target - moved) < 0.002 else moved


def mix(low, high, amount):
    amount = max(0.0, min(1.0, amount))

    return tuple(int(a + (b - a) * amount) for a, b in zip(low, high))


def breathe(tick, speed=0.05, depth=0.5):
    return (math.sin(tick * speed) * 0.5 + 0.5) * depth


def soft_shadow(width, height, alpha=74, layers=7):
    key = (width, height, alpha, layers)

    if key not in _shadows:
        surface = pygame.Surface((width, height), pygame.SRCALPHA)

        for step in range(layers):
            spread = step / max(1, layers - 1)
            shrink = (1 - spread) * 0.66
            spot = pygame.Rect(int(width * shrink / 2), int(height * shrink / 2),
                               max(1, int(width * (1 - shrink))),
                               max(1, int(height * (1 - shrink))))
            pygame.draw.ellipse(surface, (0, 0, 0, int(alpha * (0.2 + 0.8 * spread))), spot)

        _shadows[key] = surface

    return _shadows[key]


def cast(screen, rect, width_share=0.44, height=16, alpha=74, sink=12):
    shade = soft_shadow(max(6, int(rect.width * width_share)), height, alpha)
    screen.blit(shade, shade.get_rect(center=(rect.centerx, rect.bottom - sink)))


def hung_rect(art, turned, degrees, pivot, pivot_local):
    rad = math.radians(degrees)
    vx = art.get_width() / 2 - pivot_local[0]
    vy = art.get_height() / 2 - pivot_local[1]

    rx = vx * math.cos(rad) + vy * math.sin(rad)
    ry = -vx * math.sin(rad) + vy * math.cos(rad)

    return turned.get_rect(center=(int(pivot[0] + rx), int(pivot[1] + ry)))


# (shrink, white). Shearing the sprite sideways made it look stretched, so the
# fall is a uniform shrink instead -- it can never end up wider than it began.
DEATH_PLAN = ((1.00, 0.00), (0.94, 0.15), (0.84, 0.32), (0.70, 0.50),
              (0.55, 0.66), (0.40, 0.80), (0.28, 0.92))
DEATH_HOLD = 7
DEATH_REST = 18
DEATH_FRAMES = len(DEATH_PLAN) * DEATH_HOLD + DEATH_REST


def fade_down(art, shrink, white):
    """Shrink a sprite evenly and push its colours toward white.

    Anchored by its feet by the caller, so shrinking reads as sinking into the
    ground. Alpha is untouched -- BLEND_RGB_ADD adds nothing to it.
    """
    small = pygame.transform.smoothscale(
        art, (max(1, int(art.get_width() * shrink)),
              max(1, int(art.get_height() * shrink))))

    if white > 0:
        glare = int(255 * white)
        small.fill((glare, glare, glare, 0), special_flags=pygame.BLEND_RGB_ADD)

    return small


HURT_FLASH = 9
HURT_BLINK = 5
HURT_SHRINK = 0.10


def hurt_frame(art, rect, elapsed):
    """How the player looks `elapsed` frames after taking a hit.

    Returns (surface, blit rect), or None on the frames the blink hides them.
    A white flash with a small dip first, then blinking for the rest of the
    invulnerability -- the same read FightPlayer already gives in boss fights.
    The dip shrinks evenly rather than widening, to match the death.
    """
    if elapsed < HURT_FLASH:
        share = 1 - elapsed / HURT_FLASH
        body = art.get_bounding_rect()
        frame = fade_down(art.subsurface(body).copy(),
                          1 - HURT_SHRINK * share, share * 0.85)

        return frame, frame.get_rect(midbottom=(rect.x + body.centerx,
                                                rect.y + body.bottom))

    if (elapsed // HURT_BLINK) % 2:
        return None

    return art, art.get_rect(topleft=rect.topleft)


def death_frame(art, rect, tick):
    """The collapse frame for `tick`, and where to blit it.

    The art is cropped to the visible character first. The player sprite is
    166x120 with a 56x67 body inside it, so shearing the whole canvas mostly
    shears empty space and the fall barely shows.
    """
    step = min(len(DEATH_PLAN) - 1, max(0, tick) // DEATH_HOLD)
    body = art.get_bounding_rect()
    frame = fade_down(art.subsurface(body).copy(), *DEATH_PLAN[step])
    spot = frame.get_rect(midbottom=(rect.x + body.centerx, rect.y + body.bottom))

    return frame, spot


def lift(rect, amount, rise=5, grow=8):
    grown = rect.inflate(int(grow * amount), int(grow * amount))

    return grown.move(0, int(-rise * amount))


def drop(screen, rect, color=(0, 0, 0), offset=5, radius=10):
    pygame.draw.rect(screen, color, rect.move(offset, offset), border_radius=radius)


def plate(screen, rect, body, edge, radius=10, width=2, sheen=True):
    pygame.draw.rect(screen, body, rect, border_radius=radius)

    if sheen:
        top = pygame.Rect(rect.x + width + 2, rect.y + width + 1,
                          rect.width - (width + 2) * 2, max(2, rect.height // 9))
        pygame.draw.rect(screen, mix(body, (255, 255, 255), 0.14), top,
                         border_radius=max(2, radius // 2))

    pygame.draw.rect(screen, edge, rect, width, border_radius=radius)


class Hover:
    def __init__(self, speed=HOVER_SPEED):
        self.speed = speed
        self.amounts = {}
        self.presses = {}

    def update(self, key, hot):
        self.amounts[key] = approach(self.amounts.get(key, 0.0), 1.0 if hot else 0.0, self.speed)

        if self.presses.get(key, 0) > 0:
            self.presses[key] -= 1

        return self.amounts[key]

    def amount(self, key):
        return self.amounts.get(key, 0.0)

    def press(self, key):
        self.presses[key] = PRESS_FRAMES

    def squash(self, key):
        left = self.presses.get(key, 0)

        if left <= 0:
            return 0.0

        return ease_out(left / PRESS_FRAMES)


class Hanging:
    def __init__(self, gravity=2400.0, length=47.0, damping=2.6,
                 drive=0.025, cap=60000.0, limit=26.0):
        self.gravity = gravity
        self.length = length
        self.damping = damping
        self.drive = drive
        self.cap = cap
        self.limit = math.radians(limit)

        self.angle = 0.0
        self.spin = 0.0
        self.pivot = None
        self.fast = 0.0
        self.slow = 0.0

    def degrees(self):
        return math.degrees(self.angle)

    def rest(self, pivot_x):
        self.angle = 0.0
        self.spin = 0.0
        self.fast = 0.0
        self.slow = 0.0
        self.pivot = pivot_x

    def sensed_push(self, pivot_x, dt):
        if self.pivot is None:
            self.pivot = pivot_x

        speed = (pivot_x - self.pivot) / dt
        self.pivot = pivot_x

        self.fast += (speed - self.fast) * (1 - math.exp(-dt / HANG_FAST_TAU))
        self.slow += (speed - self.slow) * (1 - math.exp(-dt / HANG_SLOW_TAU))

        sensed = (self.fast - self.slow) / HANG_SPAN

        return max(-self.cap, min(self.cap, sensed))

    def step(self, pivot_x, dt):
        dt = max(0.0005, min(HANG_MAX_DT, dt))
        push = self.sensed_push(pivot_x, dt) * self.drive / self.length
        swing = self.gravity / self.length

        steps = max(1, int(math.ceil(dt / HANG_SUBSTEP)))
        h = dt / steps

        for _ in range(steps):
            torque = (-swing * math.sin(self.angle)
                      - push * math.cos(self.angle)
                      - self.damping * self.spin)
            self.spin += torque * h
            self.angle += self.spin * h

            if self.angle > self.limit:
                self.angle, self.spin = self.limit, min(self.spin, 0.0)
            elif self.angle < -self.limit:
                self.angle, self.spin = -self.limit, max(self.spin, 0.0)

        return self.degrees()


class Slider:
    def __init__(self, value=0.0, speed=BAR_SPEED):
        self.shown = value
        self.speed = speed

    def to(self, target):
        self.shown = approach(self.shown, target, self.speed)

        return self.shown

    def snap(self, value):
        self.shown = value

        return value
