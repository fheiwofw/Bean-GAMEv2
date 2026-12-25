import math
import random

import pygame

import gear
import polish
import story
import weapons

from Enemy import (Enemy, Bullet, Puff, Splat, SPLAT_SLOW, MAX_SPLATS,
                   frame_name, ART_FOLDER as ENEMY_FOLDER)
from abilities import ability_for_keypress
from boss import Boss, ART_PREFIX as BOSS_PREFIX, ART_SCALE as BOSS_SCALE
from coderain import CodeRain
from floating_text import FloatingText
from pickup import Field
from settings import click_sound, collect_sound
from upgrades import spread_angles


GOAL = story.GOOBER_GOAL
SAVE_EVERY = 10

FIELD_BEANS = 12
HURT_COOLDOWN = 60
MAX_BULLETS = 400
GUN_HOLD = 22
GUN_LENGTH = 38
MUZZLE_FRAMES = 3
MUZZLE_KICK = 5

FOOT_WIDE = 44
FOOT_TALL = 18
FOOT_DOWN = 96

SPAWN_GAP = 26
SPAWN_GAP_FLOOR = 7
LIVE_BASE = 8
KILLS_PER_EXTRA = 60
LIVE_CAP = 30

# You are not eased into this. The Compiler is on the field from frame one.
BOSS_FIRST = 0
BOSS_GAP = 150
BOSS_HEALTH = 60
BOSS_SPEED = 2.0
BOSS_SIZE = 120
BOSS_BEANS = 400
BOSS_NAME = "THE COMPILER"

STEAL_AT_HEARTS = 1
STEAL_FRAMES = 115
THIEF_FLEE = 3.6

BANNER_FRAMES = 190
END_BEAT = 54
DEATH_ENDINGS = ("goobers", "boss")
KILL_SHAKE_FRAMES = 9
GOOBER_SHAKE = 5
BOSS_SHAKE = 11

GREEN = (82, 240, 120)
DIM = (120, 182, 132)
PANEL = (8, 20, 10)
SHADOW = (0, 10, 3)

HEART_SPACING = 46
HEART_WIDTH = 36
HUD_MARGIN = 20
HEARTS_Y = 24
# A grenade slot draws its pin ring at y - 5, so 58 is the first row that
# clears the hearts (which reach y 48 at the bottom of their polygon).
GRENADES_Y = 58
# The counter lives between the left HUD column and the hearts. Both edges
# move -- the score plate grows with the digits and the hearts strip with
# max_health -- so both get measured every frame rather than guessed at.
COUNTER_GAP = 16
COUNTER_SIZES = (34, 30, 26, 22, 18, 16)
KIT_TOP = 62
KIT_ROW = 22

HINTS = ("ESC = GIVE UP", "RIGHT CLICK = BLOCK", "i = GRENADE")

_tinted = {}
_flashed = {}


def code_sprite(folder, name, scale):
    """The boss is made of the planet, so its art is multiplied toward green.
    Copy first -- gear.load_sprite hands back a surface the rest of the game
    is still using."""
    key = (folder, name, scale)

    if key not in _tinted:
        art = gear.load_sprite(folder, name, scale).copy()
        art.fill(GREEN + (255,), special_flags=pygame.BLEND_RGB_MULT)
        _tinted[key] = art

    return _tinted[key]


def code_flash(folder, name, scale):
    """Hit flash on the green sprite. gear.flash_sprite would brighten the
    original brown one, so the boss popped from green to brown on every hit."""
    key = (folder, name, scale)

    if key not in _flashed:
        art = code_sprite(folder, name, scale).copy()
        art.fill((140, 140, 140, 0), special_flags=pygame.BLEND_RGB_ADD)
        _flashed[key] = art

    return _flashed[key]


class Compiler(Boss):
    def __init__(self, x, y):
        super().__init__(x, y, health=BOSS_HEALTH, speed=BOSS_SPEED,
                         size=BOSS_SIZE, beans=BOSS_BEANS, name=BOSS_NAME)

    def skin(self, flashing):
        name = frame_name(BOSS_PREFIX, self.row, int(self.frame))
        art = code_flash if flashing else code_sprite

        return art(ENEMY_FOLDER, name, BOSS_SCALE)


class Shrekboger:
    def __init__(self, screen, kit, state):
        self.screen = screen
        self.kit = kit
        self.state = state

        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()

        self.player = kit["player"]
        self.player_sprite = kit["player_sprite"]
        self.bean = kit["bean"]
        self.grenades = kit["grenades"]
        self.abilities = kit["abilities"]
        self.swing = kit["swing"]
        self.block = kit["block"]
        self.weapon_state = kit["weapon_state"]
        self.gear_state = kit["gear_state"]
        self.max_health = kit["max_health"]

        self.rain = CodeRain((self.width, self.height))
        self.veil = CodeRain((self.width, self.height), spacing=104, alpha=46, hurry=1.5)
        self.field = Field(screen, self.bean, FIELD_BEANS)

        self.huge_font = pygame.font.SysFont("slkscr", 74)
        self.title_font = pygame.font.SysFont("slkscr", 40)
        self.count_fonts = [pygame.font.SysFont("slkscr", size) for size in COUNTER_SIZES]
        self.label_font = pygame.font.SysFont("slkscr", 24)
        self.hint_font = pygame.font.SysFont("slkscr", 20)
        self.hover = polish.Hover()
        self.bar = polish.Slider(0.0, speed=0.12)
        self.hints = self.build_hints()

        self.kills = state["goobers"]
        self.saved_at = self.kills
        self.banked = 0

        self.enemies = []
        self.corpses = []
        self.bullets = []
        self.puffs = []
        self.splats = []
        self.texts = []
        self.muzzle = 0

        self.health = self.max_health
        self.hurt_timer = 0
        self.shoot_timer = 0
        self.spawn_timer = 0
        self.spawned = 0
        self.next_boss = BOSS_FIRST
        self.boss = None

        self.killer = "goobers"
        self.thief = None
        self.stolen = False
        self.steal_timer = 0
        self.gun_gone = False

        self.ending = None
        self.beat = END_BEAT
        self.confirming = False
        self.banner = BANNER_FRAMES
        self.shout_text = ""
        self.shout_timer = 0
        self.shake = 0
        self.shake_power = GOOBER_SHAKE

        self.give_up_button = pygame.Rect(20, self.height - 70, 196, 46)
        self.win_button = pygame.Rect(self.width // 2 - 180, self.height - 72, 360, 54)
        self.yes_button = pygame.Rect(self.width // 2 - 230, self.height // 2 + 30, 200, 60)
        self.no_button = pygame.Rect(self.width // 2 + 30, self.height // 2 + 30, 200, 60)

    # ------------------------------------------------------------------ kit

    def damage(self):
        return max(1, int(self.kit["base_damage"] * weapons.damage_mult(self.weapon_state)))

    def cooldown(self):
        return max(1, int(self.kit["base_cooldown"] * weapons.cooldown_mult(self.weapon_state)))

    def guns(self):
        return self.kit["guns"]

    def armed(self):
        return not self.gun_gone

    def auto_firing(self):
        return self.kit["auto"] and self.armed()

    def multiplier(self):
        return self.kit["multiplier"]()

    # -------------------------------------------------------------- endings

    def finish(self, key):
        """The only way an ending is ever set. First one through wins."""
        if self.ending is not None:
            return

        self.ending = key
        self.confirming = False

        # A death holds long enough for the player to fold over.
        if key in DEATH_ENDINGS:
            self.beat = polish.DEATH_FRAMES

        story.set_goobers(self.state, self.kills)

    def dying(self):
        return self.ending in DEATH_ENDINGS

    def complete(self):
        return self.kills >= GOAL

    def running(self):
        return self.ending is None and not self.confirming

    # ----------------------------------------------------------------- loop

    def run(self):
        spot = self.player.rect.topleft
        self.player.rect.center = (self.width // 2, self.height // 2)
        self.player.speed = self.player.base_speed
        self.abilities.reset()
        self.swing.reset()
        self.block.reset()
        pygame.event.clear()

        while True:
            dt = self.clock.tick(60) / 1000.0
            self.read_events()

            if self.running():
                self.update()
            elif self.ending is not None:
                # Combat stops dead but corpses and popups finish, so the last
                # moment settles instead of freezing mid-frame.
                self.tick_timers()
                self.beat -= 1

                if self.beat <= 0:
                    break

            self.draw(dt)
            pygame.display.flip()

        story.set_goobers(self.state, self.kills)
        self.player.rect.topleft = spot

        return self.ending, self.kills, self.banked

    def read_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                story.set_goobers(self.state, self.kills)
                pygame.quit()
                raise SystemExit

            if event.type == pygame.KEYDOWN:
                self.key_down(event.key)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.click(event.pos)

    def key_down(self, key):
        if self.confirming:
            if key == pygame.K_ESCAPE:
                self.confirming = False
            return

        if self.ending is not None:
            return

        if key == pygame.K_ESCAPE:
            click_sound.play()
            self.confirming = True

        elif key == pygame.K_i:
            self.throw_grenade()

        else:
            ability = ability_for_keypress(key)

            if ability:
                self.use_ability(ability)

    def click(self, pos):
        if self.confirming:
            if self.yes_button.collidepoint(pos):
                click_sound.play()
                self.finish("give_up")
            elif self.no_button.collidepoint(pos):
                click_sound.play()
                self.confirming = False
            return

        if self.ending is not None:
            return

        if self.give_up_button.collidepoint(pos):
            click_sound.play()
            self.confirming = True

        elif self.complete() and self.win_button.collidepoint(pos):
            click_sound.play()
            self.finish("victory")

    # --------------------------------------------------------------- update

    def foot_box(self):
        spot = pygame.Rect(0, 0, FOOT_WIDE, FOOT_TALL)
        spot.center = (self.player.rect.centerx, self.player.rect.y + FOOT_DOWN)

        return spot

    def in_goo(self):
        feet = self.foot_box()

        return any(goo.rect.colliderect(feet) for goo in self.splats)

    def update(self):
        self.player.speed = self.player.base_speed

        if self.in_goo():
            self.player.speed *= SPLAT_SLOW

        self.player_sprite.update()
        self.abilities.tick()
        self.tick_timers()

        self.collect()
        self.move_enemies()
        self.melee()
        self.contact()
        self.shoot()
        self.bullet_hits()
        self.spawn()

        if self.stolen:
            self.tick_steal()

        if self.health <= 0:
            self.finish(self.killer)

    def tick_timers(self):
        if self.banner > 0:
            self.banner -= 1

        if self.shout_timer > 0:
            self.shout_timer -= 1

        if self.hurt_timer > 0:
            self.hurt_timer -= 1

        if self.shoot_timer > 0:
            self.shoot_timer -= 1

        if self.spawn_timer > 0:
            self.spawn_timer -= 1

        for body in self.corpses:
            body.tick_death()

        self.corpses = [body for body in self.corpses if not body.death_done()]

        for spark in self.puffs:
            spark.tick()

        self.puffs = [spark for spark in self.puffs if not spark.done()]

        for goo in self.splats:
            goo.tick()

        self.splats = [goo for goo in self.splats if not goo.done()]

        if self.muzzle > 0:
            self.muzzle -= 1

        for text in self.texts:
            text.update()

        self.texts = [text for text in self.texts if text.alive()]

    def write(self, font, text, color, x, y, center=False, alpha=255):
        """Every bare label on this planet sits over moving code, so it gets a
        hard offset shadow the way floating text does over grass."""
        art = font.render(text, False, color)
        shade = font.render(text, False, SHADOW)

        if center:
            x -= art.get_width() // 2

        if alpha < 255:
            art.set_alpha(alpha)
            shade.set_alpha(alpha)

        self.screen.blit(shade, (x + 2, y + 2))
        self.screen.blit(art, (x, y))

        return art

    def say(self, text):
        self.shout_text = text
        self.shout_timer = 110

    def pop(self, x, y, text, color=(235, 255, 238), size=40):
        self.texts.append(FloatingText(x, y, text, color, size))

    # -------------------------------------------------------------- pickups

    def collect(self):
        self.field.update(self.player.rect, magnet=self.kit["magnet"])

        for pickup in self.field.collect(self.player.rect):
            collect_sound.play()
            collect_sound.set_volume(0.3)

            if pickup.kind == "crate":
                if self.grenades.is_full():
                    self.pop(pickup.rect.centerx, pickup.rect.top, "GRENADES FULL!", DIM)
                else:
                    self.grenades.add()
                    self.pop(pickup.rect.centerx, pickup.rect.top, "+1 GRENADE!", (190, 235, 160))

            elif pickup.kind == "heart":
                self.health = min(self.health + 1, self.max_health)
                self.pop(pickup.rect.centerx, pickup.rect.top, "+1 HEART!", (255, 150, 165))

            else:
                gain = int(pickup.value * self.multiplier())
                self.bean.score += gain
                self.banked += gain
                self.pop(pickup.rect.centerx, pickup.rect.top, f"+{gain}!", (210, 255, 216))

        # No traps on Shrekboger -- beans cannot be spent here, so a -1 would
        # cost nothing and only add noise to a kill-count mission.
        self.field.refill(0.0, self.kit["trap_imgs"], self.health < self.max_health)

    # --------------------------------------------------------------- combat

    def live_cap(self):
        return min(LIVE_CAP, LIVE_BASE + self.kills // KILLS_PER_EXTRA)

    def spawn_gap(self):
        return max(SPAWN_GAP_FLOOR, SPAWN_GAP - self.kills // 40)

    def spawn(self):
        if self.complete() or self.spawn_timer > 0:
            return

        if self.boss is None and self.spawned >= self.next_boss:
            self.next_boss = self.spawned + BOSS_GAP
            self.boss = self.spawn_at_edge(Compiler)
            self.enemies.append(self.boss)
            self.spawn_timer = self.spawn_gap()
            self.say(f"{BOSS_NAME} IS AWAKE")
            return

        if len([foe for foe in self.enemies if foe.alive()]) >= self.live_cap():
            return

        foe = self.spawn_at_edge(Enemy)
        self.enemies.append(foe)
        self.spawned += 1
        self.spawn_timer = self.spawn_gap()

    def spawn_at_edge(self, kind):
        edge = random.choice(("top", "bottom", "left", "right"))

        if edge == "top":
            foe = kind(random.randint(0, self.width - 60), -70)
        elif edge == "bottom":
            foe = kind(random.randint(0, self.width - 60), self.height + 10)
        elif edge == "left":
            foe = kind(-70, random.randint(0, self.height - 60))
        else:
            foe = kind(self.width + 10, random.randint(0, self.height - 60))

        foe.shield = None

        return foe

    def move_enemies(self):
        frozen = self.abilities.is_active("freeze")

        for foe in self.enemies:
            if foe is self.thief and self.stolen:
                self.flee(foe)
            elif not frozen:
                foe.chase(self.player.rect)

        self.pick_thief()

    def flee(self, foe):
        dx = foe.rect.centerx - self.player.rect.centerx
        dy = foe.rect.centery - self.player.rect.centery
        gap = math.hypot(dx, dy) or 1

        foe.x += dx / gap * THIEF_FLEE
        foe.y += dy / gap * THIEF_FLEE

        if isinstance(foe, Boss):
            foe.rect.topleft = (int(foe.x), int(foe.y))

        foe.step_animation(False)

    def kill(self, foe):
        if foe is self.boss:
            self.boss = None

        if foe is self.thief:
            self.thief = None

        # take_hit() already started this for shot and swung kills, but a
        # grenade or a super kill hands over a foe that is still on its feet.
        foe.begin_death()
        self.corpses.append(foe)

        boss = bool(getattr(foe, "reward_beans", 0))
        self.splats.append(Splat(foe.rect.centerx, foe.rect.bottom - 6, boss))

        while len(self.splats) > MAX_SPLATS:
            del self.splats[0]

        self.shake = KILL_SHAKE_FRAMES
        self.shake_power = BOSS_SHAKE if boss else GOOBER_SHAKE

        bounty = int(getattr(foe, "reward_beans", 0) * self.multiplier())

        if bounty:
            self.bean.score += bounty
            self.banked += bounty
            self.pop(foe.rect.centerx, foe.rect.top - 70, f"+{bounty} BOUNTY!", (255, 225, 140))

        for _ in range(getattr(foe, "reward_grenades", 0)):
            self.grenades.add()

        self.count_kill()

    def count_kill(self):
        """One kill, one tick. Only ever called from kill()."""
        if self.kills >= GOAL:
            return

        self.kills += 1

        if self.kills - self.saved_at >= SAVE_EVERY or self.kills >= GOAL:
            self.saved_at = self.kills
            story.set_goobers(self.state, self.kills)

        if self.kills >= GOAL:
            self.clear_field()
            self.say("OBJECTIVE COMPLETE")

    def clear_field(self):
        """At 1000 the mission is over -- nothing left alive may steal the win."""
        for foe in list(self.enemies):
            foe.begin_death()
            self.corpses.append(foe)

        self.enemies = []
        self.bullets = []
        self.boss = None
        self.thief = None
        self.muzzle = 0

    def melee(self):
        self.swing.tick()
        self.block.tick(pygame.mouse.get_pressed()[2], self.player.facing_angle())

        weapon = gear.equipped(self.gear_state, "melee")
        struck = self.swing.strike(self.player.rect, self.enemies, weapon)

        if not struck:
            return

        self.report_break(gear.register_use(self.gear_state, "melee"))

        for foe in struck:
            for _ in range(weapon["damage"]):
                foe.take_hit()

        for foe in struck:
            if not foe.alive() and foe in self.enemies:
                self.enemies.remove(foe)
                self.kill(foe)

    def contact(self):
        # The theft is its own scripted beat -- a stray goober must not kill
        # you during it and steal the ending that is already playing out.
        if self.stolen or self.hurt_timer > 0 or self.abilities.is_active("shield"):
            return

        shield = gear.equipped(self.gear_state, "shield")

        for foe in self.enemies:
            if not self.player.rect.colliderect(foe.rect):
                continue

            if self.block.up and self.block.covers(self.player.rect, foe.rect, shield):
                self.block.absorb(shield)
                self.pop(self.player.rect.centerx, self.player.rect.top, "BLOCKED!", DIM)
                self.report_break(gear.register_use(self.gear_state, "shield"))
                return

            if foe is self.thief and self.health == STEAL_AT_HEARTS:
                self.steal(foe)
                return

            self.hurt(foe)
            return

    def hurt(self, foe):
        self.health -= 1
        self.hurt_timer = HURT_COOLDOWN
        self.killer = "boss" if foe is self.boss else "goobers"
        self.pop(self.player.rect.centerx, self.player.rect.top, "-1 HEART!", (255, 128, 120))

    # ------------------------------------------------------------- gun theft

    def pick_thief(self):
        """A goober only gets ideas when you are down to your last heart."""
        if self.stolen or self.complete() or self.health != STEAL_AT_HEARTS:
            self.thief = None
            return

        if self.thief is not None and self.thief in self.enemies and self.thief.alive():
            return

        hunters = [foe for foe in self.enemies
                   if foe.alive() and not isinstance(foe, Boss)]

        if not hunters:
            self.thief = None
            return

        px, py = self.player.rect.center
        self.thief = min(hunters, key=lambda foe: math.hypot(foe.rect.centerx - px,
                                                             foe.rect.centery - py))
        self.say("ONE OF THEM WANTS YOUR GUN")

    def steal(self, foe):
        self.stolen = True
        self.gun_gone = True
        self.steal_timer = STEAL_FRAMES
        self.bullets = []
        self.say("IT TOOK YOUR GUN")
        self.pop(foe.rect.centerx, foe.rect.top, "MINE NOW!", (255, 205, 120), 48)

    def tick_steal(self):
        self.steal_timer -= 1

        if self.steal_timer <= 0:
            self.finish("gun_stolen")

    # --------------------------------------------------------------- firing

    def aim_angle(self):
        px, py = self.player.rect.center
        mx, my = pygame.mouse.get_pos()

        if math.hypot(mx - px, my - py) < 1:
            return None

        return math.atan2(my - py, mx - px)

    def auto_target(self):
        alive = [foe for foe in self.enemies if foe.alive()]

        if not alive:
            return None

        px, py = self.player.rect.center
        near = min(alive, key=lambda foe: math.hypot(foe.rect.centerx - px,
                                                    foe.rect.centery - py))

        return math.atan2(near.rect.centery - py, near.rect.centerx - px)

    def shoot(self):
        if not self.armed():
            return

        holding = pygame.mouse.get_pressed()[0] and not self.over_button()

        if not (self.auto_firing() or holding) or self.shoot_timer > 0:
            return

        if self.fire():
            self.shoot_timer = self.cooldown()

    def over_button(self):
        pos = pygame.mouse.get_pos()

        return (self.give_up_button.collidepoint(pos)
                or (self.complete() and self.win_button.collidepoint(pos)))

    def fire(self):
        base = self.auto_target() if self.auto_firing() else self.aim_angle()

        if base is None:
            return False

        px, py = self.player.rect.center
        fired = False

        for angle in self.spread(base):
            if len(self.bullets) >= MAX_BULLETS:
                break

            target = (px + math.cos(angle) * 400, py + math.sin(angle) * 400)
            self.bullets.append(Bullet(px, py, int(target[0]), int(target[1]),
                                       kind=weapons.equipped(self.weapon_state)["shot"]))
            fired = True

        if not fired:
            return False

        self.muzzle = MUZZLE_FRAMES
        self.report_break(weapons.register_shot(self.weapon_state))

        return True

    def spread(self, base):
        return spread_angles(base, self.guns())

    def bullet_hits(self):
        for bullet in self.bullets:
            bullet.update()

        self.bullets = [b for b in self.bullets
                        if not b.off_screen(self.width, self.height)]

        for bullet in list(self.bullets):
            for foe in list(self.enemies):
                if not bullet.rect.colliderect(foe.rect):
                    continue

                if bullet in self.bullets:
                    self.bullets.remove(bullet)
                    self.puffs.append(Puff(bullet))

                for _ in range(self.damage()):
                    foe.take_hit()

                if not foe.alive() and foe in self.enemies:
                    self.enemies.remove(foe)
                    self.kill(foe)

                break

    def wipe_enemies(self):
        """Clear the list BEFORE rewarding -- the 1000th kill empties it too,
        and removing from an already-emptied list raises."""
        doomed = list(self.enemies)
        self.enemies = []
        self.bullets = []

        for foe in doomed:
            self.kill(foe)

        return len(doomed)

    def throw_grenade(self):
        if not self.enemies or not self.grenades.use():
            return

        downed = self.wipe_enemies()
        self.pop(self.player.rect.centerx, self.player.rect.top - 40,
                 f"{downed} DOWN!", (255, 205, 120))

    def use_ability(self, key):
        if not self.kit["abilities_owned"] or not self.abilities.trigger(key):
            return

        if key == "superkill":
            self.wipe_enemies()

    def report_break(self, name):
        if name:
            self.pop(self.player.rect.centerx, self.player.rect.top, f"{name} BROKE!")

    # ----------------------------------------------------------------- draw

    def draw(self, dt):
        self.screen.fill((2, 6, 3))
        self.rain.update(dt)
        self.rain.draw(self.screen)

        self.draw_world()

        self.veil.update(dt)
        self.veil.draw(self.screen)

        self.draw_hud()

        if self.confirming:
            self.draw_confirm()

        if self.shake > 0:
            self.shake -= 1
            jolt = self.shake / KILL_SHAKE_FRAMES
            self.screen.scroll(int(random.uniform(-1, 1) * self.shake_power * jolt),
                               int(random.uniform(-1, 1) * self.shake_power * jolt))

    def draw_world(self):
        # Goo lies on the ground, so it goes down before anything stands on it.
        for goo in self.splats:
            goo.draw(self.screen)

        self.field.draw()

        polish.cast(self.screen, self.player.rect, width_share=0.30, height=15,
                    alpha=90, sink=11)

        if self.dying():
            art, spot = polish.death_frame(self.player.image, self.player.rect,
                                           polish.DEATH_FRAMES - self.beat)
            self.screen.blit(art, spot)
        else:
            self.block.draw_under(self.screen, self.player.rect, self.gear_state)

            if self.draw_player():
                self.draw_gun()

            self.swing.draw(self.screen, self.player.rect, self.gear_state)
            self.block.draw_over(self.screen, self.player.rect, self.gear_state)

        for body in self.corpses:
            body.draw(self.screen)

        for foe in self.enemies:
            foe.draw(self.screen)

            if foe is self.thief:
                self.draw_thief_mark(foe)

        for bullet in self.bullets:
            bullet.draw(self.screen)

        for spark in self.puffs:
            spark.draw(self.screen)

        for text in self.texts:
            text.draw(self.screen)

    def draw_player(self):
        """False on a blink-off frame, so the gun hides with the player."""
        if self.hurt_timer <= 0:
            self.player_sprite.draw(self.screen)
            return True

        shown = polish.hurt_frame(self.player.image, self.player.rect,
                                  HURT_COOLDOWN - self.hurt_timer)

        if shown is None:
            return False

        self.screen.blit(*shown)

        return True

    def gun_art(self, degrees):
        return gear.turned_sprite(weapons.ART_FOLDER,
                                  weapons.equipped(self.weapon_state)["art"],
                                  gear.WORLD_SCALE, degrees)

    def draw_gun(self):
        if not self.armed():
            return

        base = self.aim_angle()

        if base is None:
            return

        px, py = self.player.rect.center
        share = self.muzzle / MUZZLE_FRAMES if self.muzzle > 0 else 0
        hold = GUN_HOLD + GUN_LENGTH // 2 - MUZZLE_KICK * share

        for angle in self.spread(base):
            art = self.gun_art(-math.degrees(angle))
            spot = (int(px + math.cos(angle) * hold), int(py + math.sin(angle) * hold))
            self.screen.blit(art, art.get_rect(center=spot))

            if share:
                self.draw_flare(angle, px, py, share)

    def draw_flare(self, angle, px, py, share):
        reach = GUN_HOLD + GUN_LENGTH
        tip = (int(px + math.cos(angle) * reach), int(py + math.sin(angle) * reach))

        pygame.draw.circle(self.screen, (255, 206, 110), tip, max(1, int(10 * share)))
        pygame.draw.circle(self.screen, (255, 250, 220), tip, max(1, int(5 * share)))

    def draw_thief_mark(self, foe):
        if self.stolen:
            art = self.gun_art(-20)
            self.screen.blit(art, art.get_rect(center=(foe.rect.centerx + 6,
                                                       foe.rect.centery - 6)))

        glow = 3 + int(polish.breathe(pygame.time.get_ticks() // 16, 0.2, 4))
        pygame.draw.circle(self.screen, (255, 205, 120), foe.rect.center,
                           foe.rect.width // 2 + glow, 2)

        self.write(self.hint_font, "THIEF", (255, 205, 120),
                   foe.rect.centerx, foe.rect.top - 34, True)

    # ------------------------------------------------------------------ hud

    def draw_hud(self):
        self.bean.draw_score()
        self.draw_counter()
        self.draw_hearts()
        self.grenades.draw(self.grenades_origin(), GRENADES_Y)
        self.draw_kit_lines()
        self.draw_buttons()

        if self.kit["abilities_owned"]:
            self.abilities.draw(self.width // 2 - self.abilities.width() // 2, 580)

        if self.banner > 0:
            self.draw_banner()

        if self.shout_timer > 0:
            self.draw_shout()

        self.draw_hints()

    def left_edge(self):
        """Right-hand edge of the score plate and the gun/melee lines, whichever
        reaches further. The counter plate is tall enough to cross the kit rows,
        so clearing the score alone is not enough."""
        score = self.bean.FONT.size(f"BEAN SCORE: {int(self.bean.score)}")[0] + 24
        kit = max(self.hint_font.size(text)[0] for text, _ in self.kit_lines()) + 14

        return max(score, kit) + COUNTER_GAP

    def right_edge(self):
        """Grenades sit a row below the hearts but start further left, so the
        nearer of the two is what the counter has to clear."""
        return min(self.hearts_origin(), self.grenades_origin()) - 14

    def counter_room(self):
        return max(200, self.right_edge() - self.left_edge())

    def counter_font(self, text):
        room = self.counter_room()

        for font in self.count_fonts:
            if font.size(text)[0] + 44 <= room:
                return font

        return self.count_fonts[-1]

    def draw_counter(self):
        # Always the full phrase, whatever the kill count, so the plate does
        # not jump about as the digits grow.
        text = f"GOOBERS KILLED: {self.kills} / {GOAL}"
        done = self.complete()
        font = self.counter_font(f"GOOBERS KILLED: {GOAL} / {GOAL}")
        label = font.render(text, False, (170, 255, 190) if done else (235, 255, 238))

        middle = (self.left_edge() + self.right_edge()) // 2
        plate = pygame.Rect(middle - label.get_width() // 2 - 22, 14,
                            label.get_width() + 44, label.get_height() + 28)

        polish.drop(self.screen, plate, (0, 12, 4), 5, 10)
        polish.plate(self.screen, plate, PANEL, GREEN if done else (46, 110, 58),
                     radius=10, sheen=False)
        self.screen.blit(label, (plate.centerx - label.get_width() // 2, plate.y + 8))

        track = pygame.Rect(plate.x + 16, plate.bottom - 14, plate.width - 32, 7)
        pygame.draw.rect(self.screen, (16, 34, 20), track, border_radius=3)

        share = self.bar.to(min(1.0, self.kills / GOAL))
        pygame.draw.rect(self.screen, GREEN if done else (58, 160, 76),
                         (track.x, track.y, int(track.width * share), track.height),
                         border_radius=3)

    def hearts_origin(self):
        strip = (self.max_health - 1) * HEART_SPACING + HEART_WIDTH

        return self.width - HUD_MARGIN - strip + 10

    def grenades_origin(self):
        """Its own row under the hearts -- beside them it reached into the
        goober counter at five hearts."""
        return self.width - HUD_MARGIN - self.grenades.width()

    def draw_hearts(self):
        origin = self.hearts_origin()

        for index in range(self.max_health):
            x = origin + index * HEART_SPACING
            y = HEARTS_Y
            color = (225, 70, 70) if index < self.health else (40, 58, 44)

            pygame.draw.circle(self.screen, color, (x, y), 10)
            pygame.draw.circle(self.screen, color, (x + 16, y), 10)
            pygame.draw.polygon(self.screen, color,
                                [(x - 10, y + 4), (x + 26, y + 4), (x + 8, y + 24)])

    def kit_lines(self):
        gun = "STOLEN" if self.gun_gone else weapons.hud_label(self.weapon_state)

        return [
            (f"GUN: {gun}  x{self.guns()}", (255, 150, 140) if self.gun_gone else (190, 240, 200)),
            (f"MELEE: {gear.hud_label(self.gear_state, 'melee')}   "
             f"SHIELD: {gear.hud_label(self.gear_state, 'shield')}", DIM),
        ]

    def draw_kit_lines(self):
        for index, (text, color) in enumerate(self.kit_lines()):
            self.write(self.hint_font, text, color, 14, KIT_TOP + index * KIT_ROW)

    def draw_buttons(self):
        self.draw_button(self.give_up_button, "GIVE UP", (120, 36, 40), (170, 54, 58),
                         (255, 210, 205), self.ending is None)

        if self.complete():
            self.draw_button(self.win_button, "YOU WIN", (24, 104, 48), (36, 150, 68),
                             (225, 255, 230), self.ending is None)

    def draw_button(self, rect, text, base, hot, ink, live):
        # Keyed by position as well as label -- the confirm's YES button says
        # GIVE UP too, and a shared key made both animate together.
        hovered = live and rect.collidepoint(pygame.mouse.get_pos())
        amount = self.hover.update((text, rect.x, rect.y), hovered)
        box = polish.lift(rect, amount, rise=3, grow=5)

        polish.drop(self.screen, box, (0, 10, 3), 4 - int(2 * amount), 9)
        polish.plate(self.screen, box, polish.mix(base, hot, amount) if live else (34, 40, 36),
                     polish.mix(ink, (255, 255, 255), amount) if live else (70, 80, 72),
                     radius=9, width=2)

        label = self.label_font.render(text, False, ink if live else (110, 124, 112))
        self.screen.blit(label, (box.centerx - label.get_width() // 2,
                                 box.centery - label.get_height() // 2))

    def draw_banner(self):
        alpha = int(255 * min(1.0, self.banner / 40.0))
        middle = self.width // 2

        self.write(self.huge_font, "SHREKBOGER", GREEN, middle, 180, True, alpha)
        self.write(self.title_font, f"KILL {GOAL} GOOBERS", (215, 255, 222),
                   middle, 268, True, alpha)
        self.write(self.hint_font, "THERE IS NO SHOP HERE", DIM, middle, 320, True, alpha)

    def draw_shout(self):
        alpha = int(255 * min(1.0, self.shout_timer / 30.0))
        self.write(self.title_font, self.shout_text, (255, 225, 150),
                   self.width // 2, 120, True, alpha)

    def build_hints(self):
        """Rendered once. These strings never change, and re-rendering text
        every frame is the bug floating_text.py was rewritten to kill."""
        built = []

        for index, text in enumerate(HINTS):
            art = self.hint_font.render(text, False, (112, 158, 120))
            shade = self.hint_font.render(text, False, SHADOW)
            spot = (self.width - art.get_width() - 14, self.height - 30 - index * 22)
            built.append((art, shade, spot))

        return built

    def draw_hints(self):
        for art, shade, spot in self.hints:
            self.screen.blit(shade, (spot[0] + 2, spot[1] + 2))
            self.screen.blit(art, spot)

    def draw_confirm(self):
        veil = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        veil.fill((0, 0, 0, 190))
        self.screen.blit(veil, (0, 0))

        panel = pygame.Rect(self.width // 2 - 330, self.height // 2 - 150, 660, 300)
        polish.drop(self.screen, panel, (0, 12, 4), 8, 14)
        polish.plate(self.screen, panel, PANEL, (170, 70, 70), radius=14, sheen=False)

        head = self.title_font.render("ABANDON SHREKBOGER?", False, (255, 190, 185))
        self.screen.blit(head, (panel.centerx - head.get_width() // 2, panel.y + 40))

        note = self.label_font.render(f"{self.kills} OF {GOAL} GOOBERS DOWN", False, DIM)
        self.screen.blit(note, (panel.centerx - note.get_width() // 2, panel.y + 100))

        warn = self.hint_font.render("THIS ENDS THE RUN AND COUNTS AS AN ENDING", False,
                                     (200, 160, 160))
        self.screen.blit(warn, (panel.centerx - warn.get_width() // 2, panel.y + 136))

        self.draw_button(self.yes_button, "GIVE UP", (150, 40, 44), (190, 56, 60),
                         (255, 215, 210), True)
        self.draw_button(self.no_button, "KEEP GOING", (24, 104, 48), (36, 150, 68),
                         (225, 255, 230), True)


def run_shrekboger(screen, kit, state):
    return Shrekboger(screen, kit, state).run()
