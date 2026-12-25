import os

# bean.py, player.py, menu.py, settings.py and dimension.py all load art with
# bare '../IMG/...' paths, so the game only ran when launched from inside
# CODE/. Anywhere else died on the first image load. Pin the working directory
# here, before `from settings import *` loads every background.
os.chdir(os.path.dirname(os.path.abspath(__file__)))

import cutscene
import endings
import gear
import polish
import story
import superstore
import weapons

from player import Player
from menu import Menu
from settings import *
from bean import Bean
from save import (load_data, save_data, reset_save, submit_score,
                   get_player_name, save_player_name, get_best_score,
                  set_best_score, rename_player, get_music_choice,
                  set_music_choice)
from shop import Shop
from floating_text import FloatingText
from index import Index
from fight import run_fight
from Enemy import Enemy, Bullet, Puff, Splat, SPLAT_SLOW, MAX_SPLATS
from grenade import Grenades
from events import EventManager
from dimension import run_dimension
from minigame import run_minigame
from shield import Shield
from boss import Boss
from rebirth import (load_rebirths, add_rebirth, clear_rebirths, rebirth_bonus,
                     rebirth_cost, maxed_out, REBIRTH_FACTOR, MAX_REBIRTHS)
from upgrades import (load_upgrades, save_upgrades, clear_upgrades, can_upgrade,
                      max_grenades, max_hearts, magnet_speed, fire_cooldown,
                      bullet_damage, gun_count, spread_angles, auto_shoot_owned,
                      abilities_owned)
from abilities import Abilities, ability_for_keypress
from pickup import Field, FIELD_SIZE
from weapons import (load_state, clear_state, damage_mult, cooldown_mult,
                     weapon_name)
from equipment import run_equipment_screen
from shrekboger import run_shrekboger


CODES = {
    "FREE100": 100,
    "WELCOME": 67,
    "LEGEND": 50,
}

MILESTONES = [50, 75, 100, 125, 150, 175,
              200, 225, 250, 275, 300,
              325, 350, 375, 400, 425,
              450, 475, 500, 525, 550]

MUSIC_TRACKS = [
    ("TRACK 1", "music.mp3"),
    ("TRACK 2", "music2.mp3"),
    ("TRACK 3", "music3.mp3"),
    ("NO MUSIC", "")
]

SCORE_PER_ENEMY = 20
HURT_COOLDOWN = 60
BOSS_EVERY = 10
# ENDER ATTACK drips extra spawns in rather than setting the threshold every
# frame -- with no cap on enemies that would spawn sixty a second.
RUSH_RATE = SCORE_PER_ENEMY / 120.0

GUN_HOLD = 22
GUN_LENGTH = 38
MUZZLE_FRAMES = 3
MUZZLE_KICK = 5

# The sprite box is 166x120 around a body only 56x67, so goo has to be tested
# against the feet or you would slow down from half a screen away.
FOOT_WIDE = 44
FOOT_TALL = 18
FOOT_DOWN = 96
FADE_FRAMES = 20
FADE_DELAY = 12
KILL_SHAKE_FRAMES = 9
GOOBER_SHAKE = 5
BOSS_SHAKE = 11
HURT_SHAKE = 7

# Freeze the whole frame for a moment on impact. Nothing sells a hit like the
# game stopping dead for an instant.
HIT_STOP_GOOBER = 2
HIT_STOP_BOSS = 5
HIT_STOP_HURT = 4
FRAME_MS = 16

MAX_BULLETS = 400

AUTO_BUTTON_CENTER = (74, 556)
AUTO_BUTTON_RADIUS = 40

HEART_SPACING = 46
HEART_WIDTH = 36
HUD_MARGIN = 20

WORLD_MULTIPLIER = {"end": 4}

# Chain pickups inside the window to climb the ladder. Highest tier first.
COMBO_WINDOW = 120
BASE_ODDS = {"gold": 0.1, "rainbow": 0.2, "legendary": 0.01}
COMBO_TIERS = ((35, 8), (20, 5), (10, 3), (5, 2))

# Every shop row whose cost and level live in upgrades.py. A new row needs an
# entry here and nothing else -- forgetting one is what made ABILITIES unbuyable.
LEVEL_ITEMS = {
    "grenades": ("grenade_level", "GRENADES"),
    "hearts": ("heart_level", "HEARTS"),
    "magnet": ("magnet_level", "MAGNET"),
    "fire": ("fire_level", "FIRE RATE"),
    "damage": ("damage_level", "DAMAGE"),
    "guns": ("gun_level", "GUNS"),
    "autoshoot": ("autoshoot_level", "AUTO SHOOT"),
    "abilities": ("ability_level", "ABILITIES"),
}

used_codes = []
speed_level = 0
auto_collect_owned = False
trap_reduction = 0
trap_chance = 0.15
current_world = "earth"
water_unlocked = False
fire_unlocked = False
moon_unlocked = False
end_unlocked = False
rebirths = load_rebirths()
upgrades = load_upgrades()
store = superstore.load_store()
story_state = story.load_state()
shrek_served = False
weapon_state = load_state()
gear_state = gear.load_state()
swing = gear.Swing()
block = gear.Block()
max_health = max_hearts(upgrades)
auto_shoot_on = True
auto_angle = 0.0

pygame.init()
pygame.mixer.init()

clock = pygame.time.Clock()

TITLE = 'Bean island'
screen_width = 1280
screen_height = 720

HUD_Y = 24
GRENADES_Y = 14

screen = pygame.display.set_mode(size=(screen_width, screen_height))
pygame.display.set_caption(f"{TITLE}")

trap_imgs = []
for i in range(1, 4):
    img = pygame.image.load(f'../IMG/TRAP/trap{i}.png').convert_alpha()
    img = pygame.transform.smoothscale(img, (50, 50))
    trap_imgs.append(img)

# Resolve asset paths relative to THIS file, not the current working directory.
_here = os.path.dirname(os.path.abspath(__file__))


def music_path(filename):
    return os.path.join(_here, '..', 'AUDIO', filename)


def apply_music(filename):
    if not filename:
        pygame.mixer.music.stop()
        return

    try:
        pygame.mixer.music.load(music_path(filename))
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except pygame.error as e:
        print(f"[music] could not play {music_path(filename)}: {e}")
        pygame.mixer.music.stop()


def get_bg(world):
    return backgrounds.get(world, backgrounds["earth"])


def bean_multiplier():
    return (WORLD_MULTIPLIER.get(current_world, 1) * rebirth_bonus(rebirths)
            * superstore.value_bonus(store))


def apply_luck():
    luck = superstore.luck_bonus(store)
    bean.gold_chance = BASE_ODDS["gold"] * luck
    bean.rainbow_chance = BASE_ODDS["rainbow"] * luck
    bean.legendary_chance = BASE_ODDS["legendary"] * luck


def combo_span():
    return COMBO_WINDOW + superstore.combo_bonus(store)


def store_is_open():
    return superstore.unlocked(max(peak_score, bean.score))


def field_size():
    """Events that used to speed up respawns now thicken the field instead."""
    return max(4, int(FIELD_SIZE / events.respawn_mult()))


def combo_mult(streak):
    for need, mult in COMBO_TIERS:
        if streak >= need:
            return mult

    return 1

BG = get_bg(current_world)

confetti_x, confetti_y = 0, 0
confetti = False
confetti_img = pygame.image.load('../IMG/confetti/confetti.png').convert_alpha()
confetti_img = pygame.transform.smoothscale(confetti_img, (1080, 675))

player_sprite = pygame.sprite.Group()
player = Player(640, 360, screen_width, screen_height)
player_sprite.add(player)

bean = Bean(
    random.randint(0, 1200),
    random.randint(0, 650),
    screen
)
bean.score = 0
floating_texts = []
field = Field(screen, bean)
grenades = Grenades(screen, max_grenades(upgrades))
abilities = Abilities(screen)
events = EventManager(screen, screen_width, screen_height)

collected_beans = {
    "normal": False,
    "gold": False,
    "rainbow": False,
    "legendary": False
}


def wipe_progress():
    global speed_level, auto_collect_owned, trap_reduction, trap_chance
    global used_codes, current_world, water_unlocked, fire_unlocked, moon_unlocked
    global end_unlocked, collected_beans, BG, peak_score, confetti_scores
    global upgrades, max_health, weapon_state, gear_state, store

    upgrades = clear_upgrades()
    weapon_state = clear_state()
    gear_state = gear.clear_state()
    store = superstore.clear_store()
    apply_luck()
    max_health = max_hearts(upgrades)
    grenades.max_count = max_grenades(upgrades)

    bean.score = 0
    # Start a fresh run -- don't let the old peak get resubmitted.
    peak_score = 0
    speed_level = 0
    auto_collect_owned = False
    trap_reduction = 0
    trap_chance = 0.15
    used_codes = []
    current_world = "earth"
    water_unlocked = False
    fire_unlocked = False
    moon_unlocked = False
    end_unlocked = False
    collected_beans = {
        "normal": False,
        "gold": False,
        "rainbow": False,
        "legendary": False
    }
    confetti_scores = list(MILESTONES)
    BG = get_bg("earth")
    player.base_speed = 5
    player.speed = player.base_speed
    clear_combat()
    apply_music(get_music_choice())


def do_reset():
    global rebirths, story_state

    reset_save()
    clear_rebirths()
    rebirths = 0
    # RESET means all of it -- endings, Shrekboger and the intro flag go too,
    # so the story starts over on the next launch.
    story_state = story.clear_state()
    wipe_progress()

    # reset_save() cleared the name, so ask who's playing now. Defined further
    # down the file, but both are module level so it resolves at call time.
    pygame.event.clear()
    name_screen()
    pygame.event.clear()


def buy_upgrade(key, cost, label):
    global shop_cooldown, upgrades, max_health

    bean.score -= cost
    upgrades[key] += 1
    save_upgrades(upgrades)

    max_health = max_hearts(upgrades)
    grenades.max_count = max_grenades(upgrades)

    floating_texts.append(FloatingText(640, 360, f"{label} LV{upgrades[key]}!"))
    click_sound.play()
    shop_cooldown = 20

    save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
              used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
              moon_unlocked, end_unlocked)


def can_rebirth():
    return not maxed_out(rebirths) and bean.score >= rebirth_cost(rebirths)


def do_rebirth():
    global rebirths

    if not can_rebirth():
        return

    # A rebirth keeps who you are -- only the progress goes.
    name = get_player_name()
    reset_save()

    if name:
        save_player_name(name)

    rebirths = add_rebirth()
    wipe_progress()

    # The fifth rebirth is the last one. Taking it drops you straight onto
    # Shrekboger -- defined further down, but both are module level.
    if shrekboger_due():
        enter_shrekboger()


def draw_center_text(text, font, color, rect):
    surface = font.render(text, False, color)
    screen.blit(
        surface,
        (
            rect.centerx - surface.get_width() // 2,
            rect.centery - surface.get_height() // 2
        )
    )


def worlds_screen():
    global current_world, BG, water_unlocked, fire_unlocked, moon_unlocked
    global end_unlocked

    font = pygame.font.SysFont("slkscr", 45)
    small = pygame.font.SysFont("slkscr", 25)
    tiny = pygame.font.SysFont("slkscr", 20)

    def draw_center_text_local(text, fnt, color, rect):
        surface = fnt.render(text, False, color)
        screen.blit(
            surface,
            (
                rect.centerx - surface.get_width() // 2,
                rect.centery - surface.get_height() // 2
            )
        )

    def draw_card(rect, color, title, subtitle, locked=False, perk=None):
        mouse = pygame.mouse.get_pos()
        card_color = color
        if rect.collidepoint(mouse):
            card_color = tuple(min(c + 20, 255) for c in color)

        pygame.draw.rect(screen, card_color, rect, border_radius=25)
        pygame.draw.rect(screen, (255, 255, 255), rect, 3, border_radius=25)

        title_rect = pygame.Rect(rect.x, rect.y + 35, rect.width, 50)
        draw_center_text_local(title, font, (255, 255, 255), title_rect)

        sub_rect = pygame.Rect(rect.x + 10, rect.y + 150, rect.width - 20, 80)
        draw_center_text_local(subtitle, small, (255, 255, 255), sub_rect)

        if perk:
            perk_rect = pygame.Rect(rect.x + 10, rect.y + 212, rect.width - 20, 34)
            draw_center_text_local(perk, small, (255, 225, 120), perk_rect)

        if locked:
            lock_rect = pygame.Rect(rect.x, rect.y + 260, rect.width, 40)
            draw_center_text_local("LOCKED", tiny, (255, 220, 220), lock_rect)

    # 5 cards: earth, water, fire, moon, end — laid out in a row
    earth = pygame.Rect(42,   170, 220, 330)
    water = pygame.Rect(286,  170, 220, 330)
    fire  = pygame.Rect(530,  170, 220, 330)
    moon_r = pygame.Rect(774, 170, 220, 330)
    end_r = pygame.Rect(1018, 170, 220, 330)
    back  = pygame.Rect(40, 620, 160, 50)

    while True:
        screen.fill((35, 45, 70))

        title = font.render("SELECT WORLD", False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 50))

        draw_card(earth,  (70, 140, 70),   "EARTH", "STARTER WORLD")
        draw_card(water,  (50, 120, 200),  "WATER", "500 BEANS",   not water_unlocked)
        draw_card(fire,   (190, 70, 35),   "FIRE",  "1000 BEANS",  not fire_unlocked)
        draw_card(moon_r, (100, 100, 120), "MOON",  "1500 BEANS",  not moon_unlocked)
        draw_card(end_r,  (62, 45, 85),    "END",   "2500 BEANS",  not end_unlocked,
                  perk="4X BEANS")

        mouse = pygame.mouse.get_pos()
        back_color = (90, 90, 90) if back.collidepoint(mouse) else (60, 60, 60)
        pygame.draw.rect(screen, back_color, back, border_radius=12)
        pygame.draw.rect(screen, (255, 255, 255), back, 2, border_radius=12)
        draw_center_text_local("BACK", small, (255, 255, 255), back)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    pos = event.pos

                    if back.collidepoint(pos):
                        return

                    # EARTH
                    if earth.collidepoint(pos):
                        current_world = "earth"
                        BG = get_bg("earth")

                    # WATER
                    elif water.collidepoint(pos):
                        if water_unlocked:
                            current_world = "water"
                            BG = get_bg("water")
                        elif bean.score >= 500:
                            bean.score -= 500
                            pygame.event.clear()
                            won = run_fight(screen, "water", fight_loadout())
                            pygame.event.clear()
                            if won:
                                water_unlocked = True
                                current_world = "water"
                                BG = get_bg("water")
                            else:
                                bean.score += 500
                                continue
                        else:
                            continue

                    # FIRE
                    elif fire.collidepoint(pos):
                        if fire_unlocked:
                            current_world = "fire"
                            BG = get_bg("fire")
                        elif bean.score >= 1000:
                            bean.score -= 1000
                            pygame.event.clear()
                            won = run_fight(screen, "fire", fight_loadout())
                            pygame.event.clear()
                            if won:
                                fire_unlocked = True
                                current_world = "fire"
                                BG = get_bg("fire")
                            else:
                                bean.score += 1000
                                continue
                        else:
                            continue

                    # MOON
                    elif moon_r.collidepoint(pos):
                        if moon_unlocked:
                            current_world = "moon"
                            BG = get_bg("moon")
                        elif bean.score >= 1500:
                            bean.score -= 1500
                            pygame.event.clear()
                            won = run_fight(screen, "moon", fight_loadout())
                            pygame.event.clear()
                            if won:
                                moon_unlocked = True
                                current_world = "moon"
                                BG = get_bg("moon")
                            else:
                                bean.score += 1500
                                continue
                        else:
                            continue

                    # END
                    elif end_r.collidepoint(pos):
                        if end_unlocked:
                            current_world = "end"
                            BG = get_bg("end")
                        elif bean.score >= 2500:
                            bean.score -= 2500
                            pygame.event.clear()
                            won = run_fight(screen, "end", fight_loadout())
                            pygame.event.clear()
                            if won:
                                end_unlocked = True
                                current_world = "end"
                                BG = get_bg("end")
                            else:
                                bean.score += 2500
                                continue
                        else:
                            continue

                    else:
                        continue

                    save_data(
                        bean,
                        speed_level,
                        auto_collect_owned,
                        trap_reduction,
                        trap_chance,
                        used_codes,
                        current_world,
                        water_unlocked,
                        fire_unlocked,
                        collected_beans,
                        moon_unlocked,
                        end_unlocked
                    )

                    return

        pygame.display.flip()
        clock.tick(60)


def codes_screen():
    global speed_level, auto_collect_owned, trap_reduction, trap_chance
    font = pygame.font.SysFont("slkscr", 40)
    small_font = pygame.font.SysFont("slkscr", 25)

    entered_text = ""

    while True:
        screen.fill((80, 120, 90))

        title = font.render("ENTER CODE", False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 120))

        box = pygame.Rect(390, 250, 500, 70)
        pygame.draw.rect(screen, (30, 30, 30), box)
        pygame.draw.rect(screen, (255, 255, 255), box, 2)

        text = font.render(entered_text, False, (255, 255, 255))
        screen.blit(text, (box.x + 10, box.y + 15))

        hint = small_font.render("ENTER = redeem | ESC = back", False, (220, 220, 220))
        screen.blit(hint, (screen_width // 2 - hint.get_width() // 2, 350))

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    return

                elif event.key == pygame.K_RETURN:
                    code = entered_text.upper()

                    if code in CODES and code not in used_codes:
                        bean.score += CODES[code]
                        used_codes.append(code)

                        save_data(
                            bean,
                            speed_level,
                            auto_collect_owned,
                            trap_reduction,
                            trap_chance,
                            used_codes,
                            current_world,
                            water_unlocked,
                            fire_unlocked,
                            collected_beans,
                            moon_unlocked,
                            end_unlocked
                        )

                        print("Code redeemed!")
                    else:
                        print("Invalid or already used.")

                    entered_text = ""

                elif event.key == pygame.K_BACKSPACE:
                    entered_text = entered_text[:-1]

                elif event.unicode.isprintable() and len(entered_text) < 12:
                    entered_text += event.unicode

        pygame.display.flip()
        clock.tick(60)


def music_screen():
    font = pygame.font.SysFont("slkscr", 45)
    small = pygame.font.SysFont("slkscr", 25)
    tiny = pygame.font.SysFont("slkscr", 20)

    rows = [
        (pygame.Rect(390, 170 + i * 90, 500, 70), label, filename)
        for i, (label, filename) in enumerate(MUSIC_TRACKS)
    ]

    back = pygame.Rect(40, 620, 160, 50)

    # Read once -- nothing but this screen can change it, and it was parsing
    # savegame.json sixty times a second.
    current = get_music_choice()

    while True:
        screen.fill((80, 120, 90))

        title = font.render("MUSIC", False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 80))

        mouse = pygame.mouse.get_pos()

        for rect, label, filename in rows:
            if filename == current:
                color = (70, 150, 80)
            elif rect.collidepoint(mouse):
                color = (60, 60, 60)
            else:
                color = (35, 35, 35)

            pygame.draw.rect(screen, color, rect, border_radius=12)
            pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=12)
            draw_center_text(label, small, (255, 255, 255), rect)

            if filename == current:
                marker = tiny.render("PLAYING", False, (220, 245, 220))
                screen.blit(marker, (rect.right + 15, rect.centery - 10))

        back_color = (90, 90, 90) if back.collidepoint(mouse) else (60, 60, 60)
        pygame.draw.rect(screen, back_color, back, border_radius=12)
        pygame.draw.rect(screen, (255, 255, 255), back, 2, border_radius=12)
        draw_center_text("BACK", small, (255, 255, 255), back)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                if back.collidepoint(event.pos):
                    click_sound.play()
                    return

                for rect, label, filename in rows:
                    if rect.collidepoint(event.pos):
                        click_sound.play()
                        set_music_choice(filename)
                        apply_music(filename)
                        current = filename

        pygame.display.flip()
        clock.tick(60)


def superstore_screen():
    global store

    title_font = pygame.font.SysFont("slkscr", 48)
    row_font = pygame.font.SysFont("slkscr", 26)
    desc_font = pygame.font.SysFont("slkscr", 18)
    chip_font = pygame.font.SysFont("slkscr", 20)

    hover = polish.Hover()
    panel = pygame.Rect(screen_width // 2 - 520, 120, 1040, 460)
    back = pygame.Rect(screen_width // 2 - 110, 600, 220, 54)
    rows_top, row_h, row_gap = 232, 76, 8

    def row_rect(index):
        return pygame.Rect(panel.x + 24, rows_top + index * (row_h + row_gap),
                           panel.width - 48, row_h)

    while True:
        screen.fill((24, 18, 30))

        polish.drop(screen, panel, (12, 8, 18), 7, 14)
        polish.plate(screen, panel, (38, 28, 50), (214, 170, 96), radius=14, sheen=False)

        title = title_font.render("SUPER STORE", False, (255, 216, 120))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, panel.y + 18))

        held = row_font.render(f"{bean.score} BEANS", False, (190, 255, 190))
        screen.blit(held, (panel.right - 28 - held.get_width(), panel.y + 30))

        owned = chip_font.render(
            f"PERKS {superstore.owned_count(store)} / {superstore.total_levels()}",
            False, (206, 186, 226))
        screen.blit(owned, (panel.x + 28, panel.y + 86))

        mouse = pygame.mouse.get_pos()
        buttons = []

        for index, perk in enumerate(superstore.PERKS):
            rect = row_rect(index)
            level = store[perk["key"]]
            cap = superstore.CAPS[perk["key"]]
            maxed = not superstore.can_buy(store, perk["key"])
            cost = superstore.price(store, perk["key"])
            afford = bean.score >= cost and not maxed

            amount = hover.update(perk["key"], afford and rect.collidepoint(mouse))
            body = (34, 26, 44) if not afford else polish.mix((44, 34, 58), (66, 52, 84), amount)

            pygame.draw.rect(screen, body, rect, border_radius=8)
            pygame.draw.rect(screen, polish.mix((88, 70, 110), (214, 170, 96), amount),
                             rect, 2, border_radius=8)
            pygame.draw.rect(screen, (214, 170, 96) if afford else (92, 78, 112),
                             (rect.x + 3, rect.y + 10, 5, rect.height - 20))

            name = row_font.render(perk["name"], False,
                                   (255, 255, 255) if afford or maxed else (158, 146, 174))
            screen.blit(name, (rect.x + 22, rect.y + 8))

            desc = desc_font.render(perk["desc"], False, (178, 164, 198))
            screen.blit(desc, (rect.x + 22, rect.bottom - 8 - desc.get_height()))

            chip = chip_font.render("MAX" if maxed else f"{level}/{cap}", False,
                                    (140, 235, 160) if maxed else (214, 204, 228))
            screen.blit(chip, (rect.right - 320 - chip.get_width(),
                               rect.centery - chip.get_height() // 2))

            btn = pygame.Rect(rect.right - 290, rect.y + 13, 270, rect.height - 26)
            label = "MAXED" if maxed else f"BUY  {cost}"

            if maxed:
                fill, edge = (46, 40, 56), (104, 94, 120)
            elif afford:
                fill = polish.mix((126, 92, 40), (190, 142, 62), amount)
                edge = (246, 206, 130)
            else:
                fill, edge = (58, 38, 40), (128, 92, 94)

            pygame.draw.rect(screen, fill, btn, border_radius=6)
            pygame.draw.rect(screen, edge, btn, 2, border_radius=6)

            text = chip_font.render(label, False, (255, 255, 255) if afford else (182, 170, 176))
            screen.blit(text, (btn.centerx - text.get_width() // 2,
                               btn.centery - text.get_height() // 2))

            if not maxed:
                buttons.append((btn, perk["key"], cost))

        hot = back.collidepoint(mouse)
        polish.plate(screen, back, (52, 40, 66) if hot else (40, 30, 52),
                     (214, 170, 96), radius=10)
        label = row_font.render("BACK", False, (240, 232, 248))
        screen.blit(label, (back.centerx - label.get_width() // 2,
                            back.centery - label.get_height() // 2))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if back.collidepoint(event.pos):
                    click_sound.play()
                    return

                for btn, key, cost in buttons:
                    if btn.collidepoint(event.pos) and bean.score >= cost:
                        click_sound.play()
                        bean.score -= cost
                        store[key] += 1
                        superstore.save_store(store)
                        apply_luck()
                        floating_texts.append(
                            FloatingText(player.rect.centerx, player.rect.top,
                                         f"{superstore.perk_by_key(key)['name']} UP!",
                                         (255, 216, 120)))

        pygame.display.flip()
        clock.tick(60)


def rebirth_screen():
    font = pygame.font.SysFont("slkscr", 48)
    small = pygame.font.SysFont("slkscr", 24)
    tiny = pygame.font.SysFont("slkscr", 20)

    yes = pygame.Rect(350, 470, 240, 70)
    no = pygame.Rect(690, 470, 240, 70)

    while True:
        screen.fill((46, 28, 68))

        title = font.render("REBIRTH", False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 100))

        maxed = maxed_out(rebirths)
        cost = rebirth_cost(rebirths)
        allowed = can_rebirth()

        if maxed:
            lines = [
                f"YOU HAVE ALL {MAX_REBIRTHS} REBIRTHS",
                f"EVERY BEAN IS ALREADY WORTH {rebirth_bonus(rebirths)}X",
                "",
                f"A BEAN IN THE END IS {4 * rebirth_bonus(rebirths)}",
            ]
        else:
            lines = [
                "WIPE EVERY BEAN, UPGRADE AND WORLD",
                f"IN RETURN EVERY BEAN IS WORTH {REBIRTH_FACTOR}X MORE",
                "",
                f"NOW {rebirth_bonus(rebirths)}X       AFTER {rebirth_bonus(rebirths + 1)}X",
                f"A BEAN IN THE END WOULD BE {4 * rebirth_bonus(rebirths + 1)}",
            ]

        for index, line in enumerate(lines):
            if not line:
                continue
            color = (255, 225, 140) if index >= 3 else (235, 225, 245)
            surface = small.render(line, False, color)
            screen.blit(surface, (screen_width // 2 - surface.get_width() // 2, 190 + index * 42))

        if not maxed:
            price = tiny.render(f"COST {cost} BEANS       YOU HAVE {bean.score}", False,
                                (190, 240, 190) if allowed else (245, 180, 180))
            screen.blit(price, (screen_width // 2 - price.get_width() // 2, 408))

        badge = tiny.render(f"REBIRTHS USED: {rebirths} / {MAX_REBIRTHS}", False, (210, 190, 230))
        screen.blit(badge, (screen_width // 2 - badge.get_width() // 2, 438))

        mouse = pygame.mouse.get_pos()

        if maxed:
            yes_label = "MAXED OUT"
        elif allowed:
            yes_label = f"REBIRTH  {cost}"
        else:
            yes_label = f"NEED {cost - bean.score} MORE"

        yes_base = (130, 60, 170) if allowed else (62, 52, 72)
        yes_hover = (160, 80, 205) if allowed else (62, 52, 72)

        for rect, label, base, hover in ((yes, yes_label, yes_base, yes_hover),
                                        (no, "NOT YET", (60, 60, 60), (90, 90, 90))):
            color = hover if rect.collidepoint(mouse) else base
            pygame.draw.rect(screen, color, rect, border_radius=14)
            pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=14)
            draw_center_text(label, small, (255, 255, 255), rect)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if no.collidepoint(event.pos):
                    click_sound.play()
                    return

                if yes.collidepoint(event.pos) and allowed:
                    click_sound.play()
                    do_rebirth()
                    return

        pygame.display.flip()
        clock.tick(60)


# Load save
_save = load_data()
speed_level = _save.get("speed_level", 0)
auto_collect_owned = _save.get("auto_collect_owned", False)
trap_reduction = _save.get("trap_reduction", 0)
trap_chance = _save.get("trap_chance", 0.15)
bean.score = _save.get("score", 0)
used_codes = _save.get("used_codes", [])
current_world = _save.get("current_world", "earth")
water_unlocked = _save.get("water_unlocked", False)
fire_unlocked = _save.get("fire_unlocked", False)
moon_unlocked = _save.get("moon_unlocked", False)
end_unlocked = _save.get("end_unlocked", False)
collected_beans = _save.get(
    "collected_beans",
    {
        "normal": False,
        "gold": False,
        "rainbow": False,
        "legendary": False
    }
)

BG = get_bg(current_world)

apply_music(get_music_choice())


def name_screen(changing=False):
    """Ask the player what name should appear on the leaderboard.

    changing=True means they already have a name and are fixing it, so ESC
    can back out and the leaderboard row gets carried over to the new name.
    """
    font = pygame.font.SysFont("slkscr", 40)
    small_font = pygame.font.SysFont("slkscr", 25)
    tiny_font = pygame.font.SysFont("slkscr", 20)

    old_name = get_player_name()
    entered_text = old_name

    while True:
        screen.fill((80, 120, 90))

        heading = "CHANGE NAME" if changing else "WHO ARE YOU?"
        title = font.render(heading, False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 130))

        sub = tiny_font.render(
            "THIS NAME GOES ON THE HIGH SCORE BOARD", False, (215, 235, 215))
        screen.blit(sub, (screen_width // 2 - sub.get_width() // 2, 195))

        box = pygame.Rect(390, 250, 500, 70)
        pygame.draw.rect(screen, (30, 30, 30), box)
        pygame.draw.rect(screen, (255, 255, 255), box, 2)

        text = font.render(entered_text, False, (255, 255, 255))
        screen.blit(text, (box.x + 15, box.y + 15))

        # Blinking cursor.
        if (pygame.time.get_ticks() // 400) % 2 == 0:
            cursor_x = box.x + 18 + text.get_width()
            pygame.draw.line(screen, (255, 255, 255),
                             (cursor_x, box.y + 18),
                             (cursor_x, box.y + 52), 2)

        hint_text = ("ENTER = save  |  ESC = cancel" if changing
                     else "ENTER = confirm (max 12)")
        hint = small_font.render(hint_text, False, (220, 220, 220))
        screen.blit(hint, (screen_width // 2 - hint.get_width() // 2, 350))

        if changing and old_name:
            cur = tiny_font.render(
                f"CURRENTLY: {old_name}", False, (200, 225, 200))
            screen.blit(cur, (screen_width // 2 - cur.get_width() // 2, 395))

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                # Only allow backing out if they already have a name --
                # on first launch we need one before anything else.
                if event.key == pygame.K_ESCAPE and changing:
                    return old_name

                elif event.key == pygame.K_RETURN:
                    if entered_text.strip():
                        # rename_player carries the existing board row over
                        # so a typo fix doesn't leave a ghost entry behind.
                        return rename_player(entered_text)

                elif event.key == pygame.K_BACKSPACE:
                    entered_text = entered_text[:-1]

                elif event.unicode.isprintable() and len(entered_text) < 12:
                    entered_text += event.unicode

        pygame.display.flip()
        clock.tick(60)


def submit_current_run():
    """Push this run's peak score onto the leaderboard."""
    set_best_score(peak_score)

    name = get_player_name()
    if not name:
        name = name_screen()

    return submit_score(name, peak_score)


def hearts_origin():
    strip = (max_health - 1) * HEART_SPACING + HEART_WIDTH
    return screen_width - HUD_MARGIN - strip + 10


def grenades_origin():
    return hearts_origin() - 10 - HUD_MARGIN - grenades.width()


def draw_player_shadow():
    polish.cast(screen, player.rect, width_share=0.30, height=15, alpha=78, sink=11)


def draw_player():
    """The player, flashing and blinking while the hit cooldown runs.

    Returns False on a blink-off frame so the gun goes with them -- a floating
    pistol over an invisible player looks wrong.
    """
    if hurt_timer <= 0:
        player_sprite.draw(screen)
        return True

    shown = polish.hurt_frame(player.image, player.rect, HURT_COOLDOWN - hurt_timer)

    if shown is None:
        return False

    screen.blit(*shown)

    return True


def draw_hearts():
    origin = hearts_origin()

    for i in range(max_health):
        x = origin + i * HEART_SPACING
        y = HUD_Y

        color = (210, 60, 60) if i < player_health else (70, 70, 70)

        pygame.draw.circle(screen, color, (x, y), 10)
        pygame.draw.circle(screen, color, (x + 16, y), 10)
        pygame.draw.polygon(
            screen,
            color,
            [(x - 10, y + 4), (x + 26, y + 4), (x + 8, y + 24)]
        )


def draw_grenades():
    grenades.draw(grenades_origin(), GRENADES_Y)


def aim_angle():
    px, py = player.rect.center
    mx, my = pygame.mouse.get_pos()

    if math.hypot(mx - px, my - py) < 1:
        return None

    return math.atan2(my - py, mx - px)


def draw_gun():
    base = aim_angle()

    if base is None:
        return

    for angle in spread_angles(base, gun_count(upgrades)):
        draw_barrel(angle)


def draw_barrel(angle):
    px, py = player.rect.center
    share = muzzle / MUZZLE_FRAMES if muzzle > 0 else 0
    hold = GUN_HOLD + GUN_LENGTH // 2 - MUZZLE_KICK * share

    art = gear.turned_sprite(weapons.ART_FOLDER, weapons.equipped(weapon_state)["art"],
                             gear.WORLD_SCALE, -math.degrees(angle))
    spot = (int(px + math.cos(angle) * hold), int(py + math.sin(angle) * hold))
    screen.blit(art, art.get_rect(center=spot))

    if share:
        draw_flare(angle, px, py, share)


def draw_flare(angle, px, py, share):
    """Two circles at the muzzle. No surface, so it costs nothing at minigun
    fire rates."""
    reach = GUN_HOLD + GUN_LENGTH
    tip = (int(px + math.cos(angle) * reach), int(py + math.sin(angle) * reach))

    pygame.draw.circle(screen, (255, 206, 110), tip, max(1, int(10 * share)))
    pygame.draw.circle(screen, (255, 250, 220), tip, max(1, int(5 * share)))


def foot_box():
    spot = pygame.Rect(0, 0, FOOT_WIDE, FOOT_TALL)
    spot.center = (player.rect.centerx, player.rect.y + FOOT_DOWN)

    return spot


def in_goo():
    feet = foot_box()

    return any(goo.rect.colliderect(feet) for goo in splats)


def shot_cooldown():
    return max(1, int(fire_cooldown(upgrades) * cooldown_mult(weapon_state)))


def shot_kind():
    return weapons.equipped(weapon_state)["shot"]


def shot_damage():
    return max(1, int(bullet_damage(upgrades) * damage_mult(weapon_state)))


def auto_firing():
    return auto_shoot_owned(upgrades) and auto_shoot_on


def fight_loadout():
    """Everything the boss arenas need to know about your kit."""
    return {
        "hearts": max_health,
        "damage": shot_damage(),
        "cooldown": shot_cooldown(),
        "base_damage": bullet_damage(upgrades),
        "base_cooldown": fire_cooldown(upgrades),
        "guns": gun_count(upgrades),
        "auto": auto_firing(),
        "weapon": weapon_name(weapon_state),
        "shot": shot_kind(),
        "abilities": abilities if abilities_owned(upgrades) else None,
        "weapon_state": weapon_state,
        "gear_state": gear_state,
    }


def shrek_kit():
    """What Shrekboger needs to run your character. Mirrors fight_loadout()."""
    return {
        "player": player,
        "player_sprite": player_sprite,
        "bean": bean,
        "grenades": grenades,
        "abilities": abilities,
        "swing": swing,
        "block": block,
        "weapon_state": weapon_state,
        "gear_state": gear_state,
        "trap_imgs": trap_imgs,
        "multiplier": bean_multiplier,
        "max_health": max_health,
        "base_damage": bullet_damage(upgrades),
        "base_cooldown": fire_cooldown(upgrades),
        "guns": gun_count(upgrades),
        "auto": auto_firing(),
        "magnet": magnet_speed(upgrades) if auto_collect_owned else 0,
        "abilities_owned": abilities_owned(upgrades),
    }


def save_now():
    save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
              used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
              moon_unlocked, end_unlocked)


def shrekboger_due():
    """Max rebirth means the planet takes you -- no button, no choice. Once per
    launch, though: the upgrade shop only exists in the overworld, so dragging
    you in on every START would lock you out of your own kit forever."""
    return (not shrek_served and maxed_out(rebirths)
            and story.discovered_count(story_state) < endings.TOTAL)


def enter_shrekboger():
    global shrek_served

    shrek_served = True
    story.unlock(story_state)

    if not story_state["arrival_seen"]:
        cutscene.play(screen, "arrival")
        story.mark_seen(story_state, "arrival_seen")

    pygame.event.clear()
    ending, kills, earned = run_shrekboger(screen, shrek_kit(), story_state)
    pygame.event.clear()

    if ending:
        endings.show_ending(screen, story_state, ending, kills)
        endings.collection_screen(screen, story_state)
        # One ending per run, so the counter starts over for the next trip.
        story.clear_run(story_state)

    save_now()
    pygame.event.clear()


def use_ability(key):
    global enemies

    if not abilities_owned(upgrades) or not abilities.trigger(key):
        return

    if key != "superkill":
        return

    bullets.clear()

    for foe in enemies:
        reward_kill(foe)

    enemies = []


def jolt(power, freeze):
    """Shake the screen and hold the frame. One place for every impact."""
    global kill_shake, kill_power, hit_stop

    kill_shake = KILL_SHAKE_FRAMES
    kill_power = power
    hit_stop = max(hit_stop, freeze)


def reward_kill(dead):
    # take_hit() already started this for shot and swung kills, but SUPER KILL
    # hands over a foe that is still on its feet -- without this it skipped
    # straight from walking to gone.
    dead.begin_death()
    corpses.append(dead)

    boss = bool(getattr(dead, "reward_beans", 0))
    splats.append(Splat(dead.rect.centerx, dead.rect.bottom - 6, boss))

    while len(splats) > MAX_SPLATS:
        del splats[0]

    if boss:
        jolt(BOSS_SHAKE, HIT_STOP_BOSS)
    else:
        jolt(GOOBER_SHAKE, HIT_STOP_GOOBER)

    floating_texts.append(
        FloatingText(dead.rect.centerx, dead.rect.top, "ENEMY DOWN!"))

    bounty = int(getattr(dead, "reward_beans", 0) * bean_multiplier()
                 * superstore.bounty_bonus(store))

    if bounty:
        bean.score += bounty
        floating_texts.append(
            FloatingText(dead.rect.centerx, dead.rect.top - 80, f"+{bounty} BOUNTY!"))

    for _ in range(getattr(dead, "reward_grenades", 0)):
        grenades.add()

    if not grenades.is_full():
        grenades.add()
        floating_texts.append(
            FloatingText(dead.rect.centerx, dead.rect.top - 40, "+1 GRENADE!"))


PICKUP_COLORS = {
    "normal": (255, 255, 255),
    "gold": (255, 221, 110),
    "rainbow": (255, 168, 228),
    "legendary": (170, 240, 255),
    "trap": (255, 128, 120),
    "crate": (190, 235, 160),
    "heart": (255, 150, 165),
    "full": (205, 205, 205),
}


def shout(pickup, text, kind, big=False):
    floating_texts.append(
        FloatingText(pickup.rect.centerx, pickup.rect.top, text,
                     PICKUP_COLORS.get(kind, (255, 255, 255)), 48 if big else 40))


def report_break(name):
    if name:
        floating_texts.append(
            FloatingText(player.rect.centerx, player.rect.top, f"{name} BROKE!"))


def auto_target():
    alive = [foe for foe in enemies if foe.alive()]

    if not alive:
        return None

    px, py = player.rect.center
    nearest = min(alive, key=lambda foe: math.hypot(foe.rect.centerx - px,
                                                    foe.rect.centery - py))

    return math.atan2(nearest.rect.centery - py, nearest.rect.centerx - px)


def fire_bullets():
    global muzzle

    base = auto_target() if auto_firing() else aim_angle()

    if base is None:
        return

    px, py = player.rect.centerx, player.rect.centery
    fired = False

    for angle in spread_angles(base, gun_count(upgrades)):
        if len(bullets) >= MAX_BULLETS:
            break

        target = (px + math.cos(angle) * 400, py + math.sin(angle) * 400)
        bullets.append(Bullet(px, py, int(target[0]), int(target[1]), kind=shot_kind()))
        fired = True

    if not fired:
        return

    muzzle = MUZZLE_FRAMES
    report_break(weapons.register_shot(weapon_state))


def auto_button_hit(pos):
    dx = pos[0] - AUTO_BUTTON_CENTER[0]
    dy = pos[1] - AUTO_BUTTON_CENTER[1]
    return math.hypot(dx, dy) <= AUTO_BUTTON_RADIUS


def draw_auto_button():
    if not auto_shoot_owned(upgrades):
        return

    centre = AUTO_BUTTON_CENTER
    hovered = auto_button_hit(pygame.mouse.get_pos())

    body = (225, 55, 55) if auto_shoot_on else (105, 48, 52)
    shine = (255, 130, 125) if auto_shoot_on else (140, 80, 82)

    pygame.draw.circle(screen, (232, 232, 236), centre, AUTO_BUTTON_RADIUS + 7)
    pygame.draw.circle(screen, (150, 152, 160), centre, AUTO_BUTTON_RADIUS + 7, 3)
    pygame.draw.circle(screen, (58, 58, 64), centre, AUTO_BUTTON_RADIUS + 2)
    pygame.draw.circle(screen, body, centre, AUTO_BUTTON_RADIUS)

    if hovered:
        pygame.draw.circle(screen, (255, 245, 180), centre, AUTO_BUTTON_RADIUS, 3)

    pygame.draw.circle(screen, shine, (centre[0] - 12, centre[1] - 14), 11)

    label = hint_font.render("AUTO SHOOT", False, (235, 235, 240))
    screen.blit(label, (centre[0] - label.get_width() // 2, centre[1] + AUTO_BUTTON_RADIUS + 12))

    state = hint_font.render("ON" if auto_shoot_on else "OFF", False,
                             (190, 255, 190) if auto_shoot_on else (235, 170, 170))
    screen.blit(state, (centre[0] - state.get_width() // 2, centre[1] + AUTO_BUTTON_RADIUS + 34))


def spawn_enemy(kind=Enemy):
    edge = random.choice(("top", "bottom", "left", "right"))

    if edge == "top":
        return kind(random.randint(0, screen_width - 60), -70)

    if edge == "bottom":
        return kind(random.randint(0, screen_width - 60), screen_height + 10)

    if edge == "left":
        return kind(-70, random.randint(0, screen_height - 60))

    return kind(screen_width + 10, random.randint(0, screen_height - 60))


def draw_first_frame():
    screen.blit(BG, (0, 0))

    for goo in splats:
        goo.draw(screen)

    draw_player_shadow()

    if draw_player():
        draw_gun()

    field.draw()
    bean.draw_score()
    draw_hearts()
    draw_grenades()
    draw_auto_button()


def run_fade(brighten):
    snapshot = screen.copy()

    overlay = pygame.Surface((screen_width, screen_height))
    overlay.fill((0, 0, 0))

    for frame in range(FADE_FRAMES + 1):
        eased = polish.ease_in_out(frame / FADE_FRAMES)
        overlay.set_alpha(int(255 * (1 - eased if brighten else eased)))

        screen.blit(snapshot, (0, 0))
        screen.blit(overlay, (0, 0))

        pygame.display.flip()
        pygame.time.delay(FADE_DELAY)


def fade_in():
    run_fade(True)


def fade_out():
    run_fade(False)


def handle_menu_choice(choice):
    """Dispatch a menu button. Shared by the pre-game menu and the m key."""
    global weapon_state, gear_state

    if choice == "reset":
        do_reset()

    elif choice == "rename":
        pygame.event.clear()
        name_screen(changing=True)
        pygame.event.clear()

    elif choice == "codes":
        pygame.event.clear()
        codes_screen()
        pygame.event.clear()

    elif choice == "worlds":
        pygame.event.clear()
        worlds_screen()
        pygame.event.clear()

    elif choice == "music":
        pygame.event.clear()
        music_screen()
        pygame.event.clear()

    elif choice == "minigames":
        pygame.event.clear()
        bean.score += run_minigame(screen, bean_multiplier(), bean)
        save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                  used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                  moon_unlocked, end_unlocked)
        pygame.event.clear()

    elif choice == "superstore":
        pygame.event.clear()
        superstore_screen()
        save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                  used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                  moon_unlocked, end_unlocked)
        pygame.event.clear()

    elif choice == "guns":
        pygame.event.clear()
        weapon_state, gear_state = run_equipment_screen(screen, bean, weapon_state, gear_state)
        save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                  used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                  moon_unlocked, end_unlocked)
        pygame.event.clear()

    elif choice == "rebirth":
        pygame.event.clear()
        rebirth_screen()
        pygame.event.clear()

    elif choice == "index":
        pygame.event.clear()
        worlds = {
            "earth": True,
            "water": water_unlocked,
            "fire": fire_unlocked,
            "moon": moon_unlocked,
            "end": end_unlocked
        }
        Index(screen).run(worlds, collected_beans)
        pygame.event.clear()


def clear_combat():
    global player_health, hurt_timer, enemy_progress, enemies, corpses, bullets, puffs
    global shoot_timer, enemies_spawned, combo, combo_timer, kill_shake, hit_stop
    global splats, muzzle

    player_health = max_health
    hurt_timer = 0
    shoot_timer = 0
    enemies_spawned = 0
    enemy_progress = 0
    enemies = []
    corpses = []
    bullets = []
    puffs = []
    kill_shake = 0
    hit_stop = 0
    splats = []
    muzzle = 0
    combo = 0
    combo_timer = 0
    swing.reset()
    block.reset()
    grenades.reset()
    abilities.reset()
    events.clear()
    field.clear()


def throw_grenade():
    global enemies, bullets

    if not enemies:
        return

    if not grenades.use():
        return

    for foe in enemies:
        floating_texts.append(
            FloatingText(foe.rect.centerx, foe.rect.top, "BOOM!"))

    floating_texts.append(
        FloatingText(player.rect.centerx, player.rect.top - 40,
                     f"{len(enemies)} DOWN!"))

    enemies = []
    bullets = []


def enter_dimension():
    global player_health

    fade_out()

    hearts = run_dimension(screen, player, player_sprite, bean, grenades)
    player_health = min(player_health + hearts, max_health)
    events.clear()

    save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
              used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
              moon_unlocked, end_unlocked)

    pygame.event.clear()
    draw_first_frame()
    fade_in()


def play_intro_once():
    """The story opens the first time you press START, from any menu."""
    if story_state["intro_seen"]:
        return

    cutscene.play(screen, "intro")
    story.mark_seen(story_state, "intro_seen")


def menu_until_start(fade=False):
    """Stay in the menu until START is pressed.

    Picking RESET -- or WORLDS, MUSIC, anything else -- from the in-game menu
    used to fall straight back into the game, because only "start" led to a
    proper return. You ended up playing again having clicked nothing.
    """
    while True:
        pygame.event.clear()
        choice = menu.run(fade=fade)
        fade = False
        pygame.event.clear()

        if choice == "start":
            play_intro_once()
            return

        handle_menu_choice(choice)


def resume_play():
    """Back to the overworld -- unless Shrekboger still wants you."""
    if shrekboger_due():
        enter_shrekboger()

    draw_first_frame()
    fade_in()


def draw_dying(art, spot):
    """The world with the collapsing player in place of the live sprite."""
    screen.blit(BG, (0, 0))

    for goo in splats:
        goo.draw(screen)

    draw_player_shadow()
    screen.blit(art, spot)
    field.draw()

    for body in corpses:
        body.draw(screen)

    for foe in enemies:
        foe.draw(screen)

    bean.draw_score()
    draw_hearts()
    draw_grenades()


def play_death():
    """Fold the player over where they fell, the same way a goober goes down.
    Everything else holds still, so the last thing you see is what killed you.
    """
    art = player.image

    for tick in range(polish.DEATH_FRAMES):
        pygame.event.clear()
        draw_dying(*polish.death_frame(art, player.rect, tick))
        pygame.display.flip()
        clock.tick(60)


def game_over():
    submit_current_run()
    play_death()
    fade_out()
    clear_combat()
    menu_until_start(fade=True)
    resume_play()


menu = Menu(screen, TITLE)

# Ask for a name once, on first ever launch.
if not get_player_name():
    pygame.event.clear()
    name_screen()
    pygame.event.clear()

while True:
    menu_until_start()

    # Relaunching is not a way out of Shrekboger -- START puts you back on it
    # for as long as endings are missing.
    if shrekboger_due():
        enter_shrekboger()
        continue

    break


shop = Shop(screen)
shop_open = False
shop_buttons = []
shop_cooldown = 0

hint_font = pygame.font.SysFont("slkscr", 22)
milestone_font = pygame.font.SysFont("slkscr", 75)
fps_font = pygame.font.SysFont("slkscr", 25)

player.base_speed = 5 + speed_level
player.speed = player.base_speed


combo = 0
combo_timer = 0

confetti_scores = list(MILESTONES)
confetti_active = False
confetti_x, confetti_y = 0, 0
# Peak score is what the leaderboard ranks on. bean.score is spendable
# (shop + world unlocks), so the current value is not a measure of skill.
peak_score = max(bean.score, get_best_score())
apply_luck()

player_health = max_health
hurt_timer = 0
shoot_timer = 0
# Counts beans earned in THIS run. Keyed off the saved peak it would never
# fire for a returning player, who starts with their all-time best loaded.
enemy_progress = 0
enemies_spawned = 0
enemies = []
corpses = []
bullets = []
puffs = []
kill_shake = 0
kill_power = GOOBER_SHAKE
hit_stop = 0
splats = []
muzzle = 0

draw_first_frame()
fade_in()

running = True
while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            save_data(
                bean,
                speed_level,
                auto_collect_owned,
                trap_reduction,
                trap_chance,
                used_codes,
                current_world,
                water_unlocked,
                fire_unlocked,
                collected_beans,
                moon_unlocked,
                end_unlocked
            )
            submit_current_run()
            running = False
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            ability_key = ability_for_keypress(event.key)

            if event.key == pygame.K_b:
                shop_open = not shop_open
                click_sound.play()

            elif event.key == pygame.K_i and not shop_open:
                throw_grenade()

            elif ability_key and not shop_open:
                use_ability(ability_key)

            elif event.key == pygame.K_g and not shop_open:
                click_sound.play()
                handle_menu_choice("minigames")

            elif event.key == pygame.K_r and not shop_open:
                click_sound.play()
                handle_menu_choice("rebirth")

            elif event.key == pygame.K_m:
                click_sound.play()
                # Submit before showing the menu so the board is up to date
                # when the player looks at it.
                fade_out()
                submit_current_run()
                menu_until_start(fade=True)
                resume_play()

        if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and not shop_open and auto_shoot_owned(upgrades)
                and auto_button_hit(event.pos)):
            auto_shoot_on = not auto_shoot_on
            click_sound.play()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and shop_open:
            if shop_cooldown <= 0:
                for btn_rect, item_key, cost in shop_buttons:
                    if btn_rect.collidepoint(event.pos) and bean.score >= cost:
                        if item_key == "speed":
                            bean.score -= cost
                            speed_level += 1
                            player.base_speed += 1
                            player.speed = player.base_speed
                            floating_texts.append(FloatingText(640, 360, f"SPEED LV{speed_level}!"))
                            click_sound.play()
                            shop_cooldown = 20
                            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                      moon_unlocked, end_unlocked)

                        elif item_key == "auto" and not auto_collect_owned:
                            bean.score -= cost
                            auto_collect_owned = True
                            floating_texts.append(FloatingText(640, 360, "AUTO COLLECT!"))
                            click_sound.play()
                            shop_cooldown = 20
                            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                      moon_unlocked, end_unlocked)

                        elif item_key == "trap":
                            bean.score -= cost
                            trap_reduction += 1
                            trap_chance = max(0.01, 0.15 - trap_reduction * 0.03)
                            floating_texts.append(FloatingText(640, 360, f"TRAP SHIELD LV{trap_reduction}!"))
                            click_sound.play()
                            shop_cooldown = 20
                            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                      moon_unlocked, end_unlocked)

                        elif item_key in LEVEL_ITEMS:
                            level_key, label = LEVEL_ITEMS[item_key]

                            if can_upgrade(upgrades, level_key):
                                buy_upgrade(level_key, cost, label)

                                if item_key == "hearts":
                                    player_health = min(player_health + 1, max_health)
                                elif item_key == "autoshoot":
                                    auto_shoot_on = True

    if shop_cooldown > 0:
        shop_cooldown -= 1

    if not shop_open:
        events.update(current_world)

        player.speed = player.base_speed * events.speed_mult()

        if in_goo():
            player.speed *= SPLAT_SLOW

        player_sprite.update()
        events.apply_pull(player.rect, 2)

        if events.hole_hit(player.rect):
            enter_dimension()

        field.update(
            player.rect,
            magnet=magnet_speed(upgrades) if auto_collect_owned else 0,
            jitter=events.jitter(),
            pull=events.apply_pull if events.is_active() else None
        )

        taken = field.collect(player.rect)

        if combo_timer > 0:
            combo_timer -= 1
        else:
            combo = 0

        for pickup in taken:
            collect_sound.play()
            collect_sound.set_volume(0.3)
            player.boost_timer = 135
            events.count_bean()

            if pickup.kind == "trap":
                bean.score -= 1
                combo = 0
                combo_timer = 0
                shout(pickup, "-1 TRAP!", "trap")

            elif pickup.kind == "crate":
                if grenades.is_full():
                    shout(pickup, "GRENADES FULL!", "full")
                else:
                    grenades.add()
                    shout(pickup, "+1 GRENADE!", "crate")

            elif pickup.kind == "heart":
                player_health = min(player_health + 1, max_health)
                shout(pickup, "+1 HEART!", "heart")

            else:
                collected_beans[pickup.kind] = True
                combo += 1
                combo_timer = combo_span()

                streak = combo_mult(combo)
                gain = pickup.value * bean_multiplier() * events.bean_bonus() * streak
                bean.score += gain
                enemy_progress += gain

                tag = f" x{streak}" if streak > 1 else ""
                shout(pickup, f"+{gain}{tag}!", pickup.kind,
                      big=streak > 1 or pickup.kind == "legendary")

        if taken:
            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans,
                      moon_unlocked, end_unlocked)

        field.refill(trap_chance * events.trap_mult(), trap_imgs,
                     player_health < max_health, field_size())

        if bean.score < 0:
            bean.score = 0

        abilities.tick()

        for foe in enemies:
            if events.is_active():
                if foe.shield is None:
                    foe.shield = Shield()
            else:
                foe.shield = None

            if not abilities.is_active("freeze"):
                foe.chase(player.rect)

        for body in corpses:
            body.tick_death()

        corpses = [body for body in corpses if not body.death_done()]

        for spark in puffs:
            spark.tick()

        puffs = [spark for spark in puffs if not spark.done()]

        for goo in splats:
            goo.tick()

        splats = [goo for goo in splats if not goo.done()]

        if muzzle > 0:
            muzzle -= 1

        swing.tick()
        block.tick(pygame.mouse.get_pressed()[2], player.facing_angle())

        melee_gear = gear.equipped(gear_state, "melee")
        shield_gear = gear.equipped(gear_state, "shield")
        struck = swing.strike(player.rect, enemies, melee_gear)

        if struck:
            report_break(gear.register_use(gear_state, "melee"))

            for foe in struck:
                for _ in range(melee_gear["damage"]):
                    foe.take_hit()

            for foe in struck:
                if not foe.alive() and foe in enemies:
                    reward_kill(foe)
                    enemies.remove(foe)

        if hurt_timer > 0:
            hurt_timer -= 1

        elif not abilities.is_active("shield"):
            for foe in enemies:
                if not player.rect.colliderect(foe.rect):
                    continue

                if block.up and block.covers(player.rect, foe.rect, shield_gear):
                    block.absorb(shield_gear)
                    floating_texts.append(
                        FloatingText(player.rect.centerx, player.rect.top, "BLOCKED!"))
                    report_break(gear.register_use(gear_state, "shield"))
                else:
                    player_health -= 1
                    hurt_timer = HURT_COOLDOWN
                    jolt(HURT_SHAKE, HIT_STOP_HURT)
                    floating_texts.append(
                        FloatingText(player.rect.centerx, player.rect.top, "-1 HEART!"))

                break

        if shoot_timer > 0:
            shoot_timer -= 1

        auto_angle += 0.17

        holding = (pygame.mouse.get_pressed()[0]
                   and not auto_button_hit(pygame.mouse.get_pos()))

        if (auto_firing() or holding) and shoot_timer <= 0:
            fire_bullets()
            shoot_timer = shot_cooldown()

        for bullet in bullets:
            bullet.update()

        bullets = [
            b for b in bullets
            if not b.off_screen(screen_width, screen_height)
        ]

        for bullet in list(bullets):
            for foe in list(enemies):
                if not bullet.rect.colliderect(foe.rect):
                    continue

                if bullet in bullets:
                    bullets.remove(bullet)
                    puffs.append(Puff(bullet))

                if foe.shield and foe.shield.blocks(bullet.rect, foe.rect):
                    floating_texts.append(
                        FloatingText(bullet.rect.centerx, bullet.rect.centery, "BLOCKED!"))
                    break

                for _ in range(shot_damage()):
                    foe.take_hit()

                if not foe.alive():
                    reward_kill(foe)
                    enemies.remove(foe)

                break

        if player_health <= 0:
            game_over()

        # Remember the highest we ever got, before the shop can spend it.
        # Push it to the board straight away -- waiting until quit/menu meant
        # a new player saw "NO SCORES YET" the whole time they were playing.
        if bean.score > peak_score:
            peak_score = bean.score
            set_best_score(peak_score)
            submit_score(get_player_name(), peak_score)

        if events.rush():
            enemy_progress += RUSH_RATE

        while enemy_progress >= SCORE_PER_ENEMY:
            enemy_progress -= SCORE_PER_ENEMY
            enemies_spawned += 1

            if enemies_spawned % BOSS_EVERY == 0:
                foe = spawn_enemy(Boss)
                floating_texts.append(
                    FloatingText(500, 240, "MEGA GOOBER!"))
            else:
                foe = spawn_enemy()
                floating_texts.append(
                    FloatingText(540, 240, "ENEMY INCOMING!"))

            foe.shield = None
            enemies.append(foe)

    shake_x, shake_y = events.shake_offset()

    if shake_x or shake_y:
        screen.fill((15, 15, 20))

    screen.blit(BG, (shake_x, shake_y))
    events.draw_backdrop()

    # Goo lies on the ground, so it goes down before anything stands on it.
    for goo in splats:
        goo.draw(screen)

    if bean.score in confetti_scores and not confetti_active:
        confetti_scores.remove(bean.score)
        confetti_active = True
        milestone_timer = 180

    if confetti_active:
        confetti_img.set_alpha(min(255, milestone_timer * 4))
        screen.blit(confetti_img, (screen_width // 2 - confetti_img.get_width() // 2,
                                   screen_height // 2 - confetti_img.get_height() // 2))

        text = milestone_font.render('MILESTONE!', False, (220, 220, 220))
        screen.blit(text, (screen_width // 2 - text.get_width() // 2, 100))
        milestone_timer -= 1
        if milestone_timer <= 0:
            confetti_active = False

    draw_player_shadow()
    block.draw_under(screen, player.rect, gear_state)

    if draw_player():
        draw_gun()

    swing.draw(screen, player.rect, gear_state)
    block.draw_over(screen, player.rect, gear_state)

    for body in corpses:
        body.draw(screen)

    for foe in enemies:
        foe.draw(screen)

        if foe.shield:
            foe.shield.draw(screen, foe.rect)

    for bullet in bullets:
        bullet.draw(screen)

    for spark in puffs:
        spark.draw(screen)

    field.draw()

    events.draw()

    bean.draw_score()

    hud_line = 56

    if rebirths:
        rebirth_text = hint_font.render(
            f"REBIRTH {rebirths}  -  {rebirth_bonus(rebirths)}X BEANS", False, (235, 200, 255))
        screen.blit(rebirth_text, (14, hud_line))
        hud_line += 22

    gun_text = hint_font.render(
        f"GUN: {weapons.hud_label(weapon_state)}  x{gun_count(upgrades)}", False, (205, 220, 245))
    screen.blit(gun_text, (14, hud_line))
    hud_line += 22

    kit_text = hint_font.render(
        f"MELEE: {gear.hud_label(gear_state, 'melee')}   "
        f"SHIELD: {gear.hud_label(gear_state, 'shield')}", False, (228, 206, 168))
    screen.blit(kit_text, (14, hud_line))
    hud_line += 22

    if combo > 1:
        streak = combo_mult(combo)
        shade = (255, 215, 110) if streak > 1 else (215, 225, 240)

        combo_text = hint_font.render(f"COMBO {combo}   {streak}X", False, shade)
        screen.blit(combo_text, (14, hud_line))

        bar_w = int(140 * combo_timer / combo_span())
        pygame.draw.rect(screen, (50, 50, 55), (14, hud_line + 22, 140, 6), border_radius=3)
        pygame.draw.rect(screen, shade, (14, hud_line + 22, bar_w, 6), border_radius=3)

    draw_hearts()
    draw_grenades()
    draw_auto_button()

    if abilities_owned(upgrades):
        abilities.draw(screen_width // 2 - abilities.width() // 2, 650)

    for text in floating_texts:
        text.update()
        text.draw(screen)

    floating_texts = [t for t in floating_texts if t.alive()]

    hint_surf = hint_font.render("b = SHOP", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 30))

    hint_surf = hint_font.render("m = MENU", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 50))

    hint_surf = hint_font.render("i = GRENADE", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 70))

    hint_surf = hint_font.render("HOLD CLICK = SHOOT", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 90))

    hint_surf = hint_font.render("g = MINIGAME", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 110))

    hint_surf = hint_font.render("RIGHT CLICK = BLOCK", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 130))

    if shop_open:
        shop_buttons = shop.draw(bean, speed_level, auto_collect_owned, trap_reduction,
                                 upgrades)

    fps = clock.get_fps()
    fps_text = fps_font.render(f"FPS: {int(fps)}", False, (255, 255, 255))
    screen.blit(fps_text, (17, 675))

    if kill_shake > 0:
        kill_shake -= 1
        shake_amount = kill_shake / KILL_SHAKE_FRAMES
        screen.scroll(int(random.uniform(-1, 1) * kill_power * shake_amount),
                      int(random.uniform(-1, 1) * kill_power * shake_amount))

    pygame.display.flip()

    if hit_stop > 0:
        # Hold the impact frame on screen before the world moves again.
        pygame.time.delay(hit_stop * FRAME_MS)
        hit_stop = 0

    clock.tick(60)