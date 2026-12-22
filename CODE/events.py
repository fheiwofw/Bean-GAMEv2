import math
import pygame
import random


EVENT_EVERY = 60 * 60
BANNER_FRAMES = 150
MAX_PARTICLES = 450
BEANS_PER_EVENT = 7

STYLES = {
    "rain":   {"color": (150, 190, 230), "vx": (-3, -1), "vy": (12, 17), "rate": 7, "trail": 2.0},
    "leaves": {"color": (95, 165, 75),   "vx": (-2, 2),  "vy": (2, 4),   "rate": 2, "trail": 1.5},
    "dust":   {"color": (155, 135, 105), "vx": (4, 8),   "vy": (-1, 1),  "rate": 3, "trail": 1.5},
    "ash":    {"color": (195, 195, 195), "vx": (-1, 1),  "vy": (2, 4),   "rate": 2, "trail": 1.0},
    "embers": {"color": (245, 145, 60),  "vx": (-1, 1),  "vy": (-5, -2), "rate": 2, "trail": 1.2},
    "void":   {"color": (195, 135, 245), "vx": (-1, 1),  "vy": (-4, -2), "rate": 2, "trail": 1.2},
    "snow":   {"color": (225, 235, 245), "vx": (-1, 1),  "vy": (2, 4),   "rate": 2, "trail": 0.8},
}


class WorldEvent:
    def __init__(self, name, weight, color, particles="none",
                 speed_mult=1.0, bean_bonus=1, respawn_mult=1.0, trap_mult=1.0,
                 shake=0, jitter=False, rush=False, saucer=False, hole=False,
                 blurb=""):
        self.name = name
        self.weight = weight
        self.color = color
        self.particles = particles
        self.speed_mult = speed_mult
        self.bean_bonus = bean_bonus
        self.respawn_mult = respawn_mult
        self.trap_mult = trap_mult
        self.shake = shake
        self.jitter = jitter
        self.rush = rush
        self.saucer = saucer
        self.hole = hole
        self.blurb = blurb


EVENTS = {
    "earth": [
        WorldEvent("GRASS ATTACK", 30, (70, 140, 60), "leaves",
                   speed_mult=0.6, blurb="THE GRASS GRABS YOUR LEGS"),
        WorldEvent("RAIN", 30, (90, 120, 160), "rain",
                   speed_mult=0.85, respawn_mult=0.5, blurb="BEANS GROW FASTER"),
        WorldEvent("EARTHQUAKE", 18, (140, 110, 70), "dust",
                   shake=7, jitter=True, blurb="THE BEANS ARE SHAKEN LOOSE"),
        WorldEvent("WILDFIRE", 12, (210, 90, 35), "embers",
                   trap_mult=2.0, speed_mult=1.15, blurb="WATCH YOUR STEP"),
        WorldEvent("UFO", 6, (90, 200, 180),
                   bean_bonus=3, jitter=True, saucer=True,
                   blurb="THE BEANS ARE BEING ABDUCTED"),
    ],
    "water": [
        WorldEvent("RAIN", 30, (70, 110, 170), "rain",
                   speed_mult=0.85, respawn_mult=0.5, blurb="BEANS GROW FASTER"),
        WorldEvent("HIGH TIDE", 30, (40, 110, 180), "rain",
                   speed_mult=0.6, bean_bonus=2, blurb="SWIMMING IS SLOW BUT RICH"),
        WorldEvent("WHIRLPOOL", 18, (30, 140, 170), "rain",
                   shake=4, jitter=True, blurb="EVERYTHING IS SPINNING"),
        WorldEvent("SEAQUAKE", 12, (25, 70, 130), "dust",
                   shake=9, jitter=True, blurb="THE SEABED IS SPLITTING"),
        WorldEvent("UFO", 6, (90, 200, 180),
                   bean_bonus=3, jitter=True, saucer=True,
                   blurb="THE BEANS ARE BEING ABDUCTED"),
    ],
    "fire": [
        WorldEvent("ASH FALL", 30, (120, 110, 105), "ash",
                   speed_mult=0.85, blurb="HARD TO SEE OUT THERE"),
        WorldEvent("HEAT WAVE", 30, (215, 120, 50), "embers",
                   trap_mult=1.6, respawn_mult=0.7, blurb="THE GROUND IS COOKING"),
        WorldEvent("ERUPTION", 18, (200, 60, 30), "embers",
                   shake=8, jitter=True, blurb="TAKE COVER"),
        WorldEvent("METEOR SHOWER", 12, (240, 160, 60), "embers",
                   bean_bonus=3, shake=3, blurb="BEANS FROM THE SKY"),
        WorldEvent("UFO", 6, (90, 200, 180),
                   bean_bonus=3, jitter=True, saucer=True,
                   blurb="THE BEANS ARE BEING ABDUCTED"),
    ],
    "moon": [
        WorldEvent("LOW GRAVITY", 30, (120, 130, 160), "snow",
                   speed_mult=1.7, blurb="FLOATY"),
        WorldEvent("DUST STORM", 30, (130, 125, 120), "dust",
                   speed_mult=0.75, blurb="MOON DUST EVERYWHERE"),
        WorldEvent("MOONQUAKE", 18, (100, 100, 120), "dust",
                   shake=7, jitter=True, blurb="THE CRATERS ARE MOVING"),
        WorldEvent("SOLAR FLARE", 12, (240, 210, 90), "embers",
                   bean_bonus=3, blurb="THE BEANS ARE GLOWING"),
        WorldEvent("UFO", 10, (90, 200, 180),
                   bean_bonus=3, jitter=True, saucer=True,
                   blurb="YOU ARE NOT ALONE UP HERE"),
    ],
    "end": [
        WorldEvent("VOID WIND", 30, (90, 60, 130), "void",
                   speed_mult=0.75, blurb="THE VOID PUSHES BACK"),
        WorldEvent("ENDER ATTACK", 20, (130, 70, 190), "void",
                   rush=True, blurb="THEY KEEP COMING"),
        WorldEvent("VOID QUAKE", 18, (70, 50, 110), "void",
                   shake=9, jitter=True, blurb="REALITY IS CRACKING"),
        WorldEvent("VOID BLOOM", 12, (170, 90, 230), "void",
                   bean_bonus=3, blurb="THE BEANS HAVE AWOKEN"),
        WorldEvent("UFO", 6, (90, 200, 180),
                   bean_bonus=3, jitter=True, saucer=True,
                   blurb="EVEN HERE?"),
        # Weighted to match the other five put together, so it lands on half
        # of all End events -- one roughly every two minutes.
        WorldEvent("BLACK HOLE", 86, (40, 15, 70), "void",
                   bean_bonus=2, hole=True, blurb="DO NOT GET PULLED IN"),
    ],
}


class Particle:
    def __init__(self, style, width, height):
        config = STYLES[style]
        self.width = width
        self.height = height
        self.color = config["color"]
        self.trail = config["trail"]
        self.vx = random.uniform(*config["vx"])
        self.vy = random.uniform(*config["vy"])
        self.x = random.uniform(-40, width + 40)
        self.y = random.uniform(-40, 0) if self.vy > 0 else random.uniform(height, height + 40)

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def gone(self):
        return (self.y < -80 or self.y > self.height + 80
                or self.x < -80 or self.x > self.width + 80)

    def draw(self, screen):
        tail = (self.x - self.vx * self.trail, self.y - self.vy * self.trail)
        pygame.draw.line(screen, self.color, (self.x, self.y), tail, 2)


class Saucer:
    def __init__(self, width):
        self.width = width
        self.y = random.randint(80, 230)
        self.speed = random.choice((-2.0, 2.0))
        self.x = -140.0 if self.speed > 0 else width + 140.0
        self.beam = pygame.Surface((150, 520), pygame.SRCALPHA)
        pygame.draw.polygon(self.beam, (120, 240, 210, 45),
                            [(60, 0), (90, 0), (148, 515), (2, 515)])

    def update(self):
        self.x += self.speed
        if self.x < -220:
            self.x = self.width + 180
        elif self.x > self.width + 220:
            self.x = -180

    def draw(self, screen):
        x, y = int(self.x), int(self.y)

        screen.blit(self.beam, (x - 75, y + 6))
        pygame.draw.ellipse(screen, (150, 235, 245), (x - 22, y - 28, 44, 32))
        pygame.draw.ellipse(screen, (95, 105, 125), (x - 48, y - 10, 96, 26))
        pygame.draw.ellipse(screen, (55, 65, 85), (x - 48, y - 10, 96, 26), 3)

        for slot in range(-3, 4):
            pygame.draw.circle(screen, (250, 230, 120), (x + slot * 14, y + 10), 3)


class BlackHole:
    def __init__(self, width, height):
        self.x = random.randint(280, width - 280)
        self.y = random.randint(200, height - 200)
        self.radius = 44
        self.spin = 0.0
        self.glow = self.build_glow()

    def build_glow(self):
        size = self.radius * 7
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        centre = size // 2

        for step in range(16, 0, -1):
            radius = int(self.radius * (1.0 + step * 0.2))
            alpha = int(80 * (1 - step / 16) ** 2) + 5
            pygame.draw.circle(glow, (150, 70, 225, alpha), (centre, centre), radius)

        return glow

    def update(self):
        self.spin += 0.055

    def pull(self, rect, strength):
        dx = self.x - rect.centerx
        dy = self.y - rect.centery
        dist = math.hypot(dx, dy)

        if dist < 6:
            return

        rect.x += int(round(dx / dist * strength))
        rect.y += int(round(dy / dist * strength))

    def draw(self, screen):
        x, y = int(self.x), int(self.y)

        screen.blit(self.glow, self.glow.get_rect(center=(x, y)))
        pygame.draw.circle(screen, (12, 6, 22), (x, y), self.radius)
        pygame.draw.circle(screen, (195, 125, 250), (x, y), self.radius, 3)

        for index in range(12):
            angle = self.spin + index * (math.tau / 12)
            orbit = self.radius + 18 + (index % 3) * 10
            speck = (int(self.x + math.cos(angle) * orbit * 1.4),
                     int(self.y + math.sin(angle) * orbit * 0.5))
            pygame.draw.circle(screen, (240, 205, 255), speck, 2)


class EventManager:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height
        self.timer = EVENT_EVERY
        self.active = None
        self.collected = 0
        self.banner = 0
        self.particles = []
        self.saucer = None
        self.hole = None
        self.tint_layer = pygame.Surface((width, height))
        self.title_font = pygame.font.SysFont("slkscr", 50)
        self.small_font = pygame.font.SysFont("slkscr", 22)
        self.tiny_font = pygame.font.SysFont("slkscr", 18)

    def start(self, world):
        table = EVENTS.get(world, EVENTS["earth"])
        weights = [event.weight for event in table]

        self.active = random.choices(table, weights=weights)[0]
        self.collected = 0
        self.banner = BANNER_FRAMES
        self.saucer = Saucer(self.width) if self.active.saucer else None
        self.hole = BlackHole(self.width, self.height) if self.active.hole else None

    def stop(self):
        self.active = None
        self.banner = 0
        self.saucer = None
        self.hole = None
        self.timer = EVENT_EVERY

    def count_bean(self):
        if self.active is None:
            return

        self.collected += 1

        if self.collected >= BEANS_PER_EVENT:
            self.stop()

    def clear(self):
        self.stop()
        self.particles = []
        self.timer = EVENT_EVERY

    def update(self, world):
        self.drift_particles()
        self.timer -= 1

        if self.active is None:
            if self.timer <= 0:
                self.start(world)
            return

        if self.active not in EVENTS.get(world, ()):
            self.stop()
            return

        self.banner = max(0, self.banner - 1)
        self.make_particles()

        if self.saucer:
            self.saucer.update()

        if self.hole:
            self.hole.update()

    def make_particles(self):
        if self.active.particles == "none" or len(self.particles) >= MAX_PARTICLES:
            return

        for _ in range(STYLES[self.active.particles]["rate"]):
            self.particles.append(Particle(self.active.particles, self.width, self.height))

    def drift_particles(self):
        for particle in self.particles:
            particle.update()

        self.particles = [p for p in self.particles if not p.gone()]

    def speed_mult(self):
        return self.active.speed_mult if self.active else 1.0

    def bean_bonus(self):
        return self.active.bean_bonus if self.active else 1

    def respawn_mult(self):
        return self.active.respawn_mult if self.active else 1.0

    def trap_mult(self):
        return self.active.trap_mult if self.active else 1.0

    def jitter(self):
        return bool(self.active and self.active.jitter)

    def rush(self):
        return bool(self.active and self.active.rush)

    def is_active(self):
        return self.active is not None

    def apply_pull(self, rect, strength):
        if self.hole:
            self.hole.pull(rect, strength)

    def hole_hit(self, rect):
        if not self.hole:
            return False

        dx = self.hole.x - rect.centerx
        dy = self.hole.y - rect.centery

        return math.hypot(dx, dy) < self.hole.radius

    def shake_offset(self):
        if not self.active or not self.active.shake:
            return 0, 0

        amount = self.active.shake
        return random.randint(-amount, amount), random.randint(-amount, amount)

    def draw_backdrop(self):
        if self.active:
            self.tint_layer.fill(self.active.color)
            self.tint_layer.set_alpha(40)
            self.screen.blit(self.tint_layer, (0, 0))

        if self.hole:
            self.hole.draw(self.screen)

    def draw(self):
        for particle in self.particles:
            particle.draw(self.screen)

        if self.saucer:
            self.saucer.draw(self.screen)

        if self.active:
            self.draw_label()

    def draw_label(self):
        if self.banner > 0:
            self.draw_banner()
            return

        name = self.small_font.render(self.active.name, False, (240, 240, 240))
        self.screen.blit(name, (self.width // 2 - name.get_width() // 2, 14))
        self.draw_counter(44)

    def draw_banner(self):
        title = self.title_font.render(self.active.name, False, (255, 255, 255))
        shadow = self.title_font.render(self.active.name, False, (20, 20, 20))

        x = self.width // 2 - title.get_width() // 2
        self.screen.blit(shadow, (x + 3, 143))
        self.screen.blit(title, (x, 140))

        if self.active.blurb:
            blurb = self.small_font.render(self.active.blurb, False, (235, 235, 235))
            self.screen.blit(blurb, (self.width // 2 - blurb.get_width() // 2, 200))

        self.draw_counter(238)

    def draw_counter(self, y):
        text = self.tiny_font.render(
            f"BEANS COLLECTED {self.collected} / {BEANS_PER_EVENT}", False, (235, 235, 235))
        self.screen.blit(text, (self.width // 2 - text.get_width() // 2, y))