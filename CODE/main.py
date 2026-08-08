import os

from player import Player
from menu import Menu
from settings import *
from bean import Bean
from leaderboard import Leaderboard
from save import (load_data, save_data, reset_save, submit_score,
                  get_player_name, save_player_name, get_best_score,
                  set_best_score, rename_player)
from shop import Shop
from floating_text import FloatingText
from index import Index
from fight import run_fight


CODES = {
    "FREE100": 100,
    "WELCOME": 67,
    "LEGEND": 50,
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

pygame.init()
pygame.mixer.init()

clock = pygame.time.Clock()

TITLE = 'Bean island'
screen_width = 1280
screen_height = 720

trap_imgs = []
for i in range(1, 4):
    img = pygame.image.load(f'../IMG/TRAP/trap{i}.png')
    img = pygame.transform.smoothscale(img, (50, 50))
    trap_imgs.append(img)

screen = pygame.display.set_mode(size=(screen_width, screen_height))
pygame.display.set_caption(f"{TITLE}")

# Load moon background once (used in game loop and worlds screen)
# Resolve relative to THIS file, not the current working directory.
_here = os.path.dirname(os.path.abspath(__file__))

_MOON_NAMES = ('moon_bg.png', 'moon.png')


def _find_moon_png():
    """Search the project tree for the moon background. Returns a path or None."""
    # Fast path: the usual suspects.
    for p in (
        os.path.join(_here, '..', 'IMG', 'MAP', 'moon_bg.png'),
        os.path.join(_here, '..', 'MAP', 'moon_bg.png'),
        os.path.join(_here, '..', 'IMG', 'MAP', 'moon.png'),
        os.path.join(_here, '..', 'MAP', 'moon.png'),
        os.path.join(_here, 'moon_bg.png'),
        os.path.join(_here, 'moon.png'),
    ):
        if os.path.isfile(p):
            return p

    # Fallback: actually walk the project looking for it (case-insensitive).
    project_root = os.path.abspath(os.path.join(_here, '..'))
    for root, dirs, files in os.walk(project_root):
        for f in files:
            if f.lower() in _MOON_NAMES:
                return os.path.join(root, f)
    return None


moon_bg = None
_moon_path = _find_moon_png()

if _moon_path:
    try:
        moon_bg = pygame.image.load(_moon_path).convert()
        moon_bg = pygame.transform.scale(moon_bg, (screen_width, screen_height))
        print(f"[moon] loaded background from: {os.path.abspath(_moon_path)}")
    except Exception as e:
        print(f"[moon] found {_moon_path} but pygame could not load it: {e}")
else:
    print("[moon] WARNING: no moon_bg.png / moon.png found anywhere under "
          f"{os.path.abspath(os.path.join(_here, '..'))}")
    print(f"[moon] script dir is: {_here}")


def get_bg(world):
    if world == "moon":
        if moon_bg is None:
            print("[moon] moon_bg is None -> falling back to earth background")
            return backgrounds.get("earth")
        return moon_bg
    return backgrounds.get(world, backgrounds["earth"])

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

collected_beans = {
    "normal": False,
    "gold": False,
    "rainbow": False,
    "legendary": False
}


def do_reset():
    global speed_level, auto_collect_owned, trap_reduction, trap_chance
    global used_codes, current_world, water_unlocked, fire_unlocked, moon_unlocked
    global collected_beans, BG, peak_score

    reset_save()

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
    collected_beans = {
        "normal": False,
        "gold": False,
        "rainbow": False,
        "legendary": False
    }
    BG = get_bg("earth")
    player.base_speed = 5
    player.speed = player.base_speed

    # reset_save() cleared the name, so ask who's playing now. Defined further
    # down the file, but both are module level so it resolves at call time.
    pygame.event.clear()
    name_screen()
    pygame.event.clear()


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

    def draw_card(rect, color, title, subtitle, locked=False):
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

        if locked:
            lock_rect = pygame.Rect(rect.x, rect.y + 260, rect.width, 40)
            draw_center_text_local("LOCKED", tiny, (255, 220, 220), lock_rect)

    # 4 cards: earth, water, fire, moon — laid out in a row
    earth = pygame.Rect(60,  170, 240, 330)
    water = pygame.Rect(340, 170, 240, 330)
    fire  = pygame.Rect(620, 170, 240, 330)
    moon_r = pygame.Rect(900, 170, 240, 330)
    back  = pygame.Rect(40, 620, 160, 50)

    while True:
        screen.fill((35, 45, 70))

        title = font.render("SELECT WORLD", False, (255, 255, 255))
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, 50))

        draw_card(earth,  (70, 140, 70),   "EARTH", "STARTER WORLD")
        draw_card(water,  (50, 120, 200),  "WATER", "500 BEANS",   not water_unlocked)
        draw_card(fire,   (190, 70, 35),   "FIRE",  "1000 BEANS",  not fire_unlocked)
        draw_card(moon_r, (100, 100, 120), "MOON",  "1500 BEANS",  not moon_unlocked)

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
                            won = run_fight(screen, "water")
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
                            won = run_fight(screen, "fire")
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
                            won = run_fight(screen, "moon")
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
                        moon_unlocked
                    )

                    return

        pygame.display.flip()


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
                            moon_unlocked
                        )

                        print("Code redeemed!")
                    else:
                        print("Invalid or already used.")

                    entered_text = ""

                elif event.key == pygame.K_BACKSPACE:
                    entered_text = entered_text[:-1]

                else:
                    entered_text += event.unicode

        pygame.display.flip()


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


menu = Menu(screen, TITLE)

# Ask for a name once, on first ever launch.
if not get_player_name():
    pygame.event.clear()
    name_screen()
    pygame.event.clear()

while True:
    choice = menu.run()

    if choice == "start":
        break

    elif choice == "reset":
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

    elif choice == "index":
        pygame.event.clear()
        index = Index(screen)
        worlds = {
            "earth": True,
            "water": water_unlocked,
            "fire": fire_unlocked,
            "moon": moon_unlocked
        }
        index.run(worlds, collected_beans)
        pygame.event.clear()


shop = Shop(screen)
shop_open = False
shop_buttons = []
shop_cooldown = 0

hint_font = pygame.font.SysFont("slkscr", 22)

player.base_speed = 5 + speed_level
player.speed = player.base_speed


def spawn_bean():
    bean.rect.topleft = (random.randint(0, 1200), random.randint(0, 650))
    bean.trap_checked = False

    roll = random.random()

    if roll < bean.legendary_chance:
        bean.is_legendary = True
        bean.is_gold = False
        bean.is_rainbow = False
        bean.is_trap = False
        bean.img = bean.legendary_bean

    if roll < bean.gold_chance:
        bean.is_gold = True
        bean.is_rainbow = False
        bean.is_trap = False
        bean.img = bean.gold_bean

    elif roll < bean.gold_chance + bean.rainbow_chance:
        bean.is_gold = False
        bean.is_rainbow = True
        bean.is_trap = False
        bean.img = bean.rainbow_bean

    elif roll < bean.gold_chance + bean.rainbow_chance + trap_chance:
        bean.is_gold = False
        bean.is_rainbow = False
        bean.is_trap = True
        bean.hidden_trap_img = random.choice(trap_imgs)
        bean.img = pygame.transform.smoothscale(
            pygame.image.load('../IMG/coffee/coffee bean.png'), (50, 50))

    else:
        bean.is_gold = False
        bean.is_rainbow = False
        bean.is_trap = False
        bean.img = pygame.transform.smoothscale(
            pygame.image.load('../IMG/coffee/coffee bean.png'), (50, 50))


bean_visible = True
bean_respawn_time = 0
bean_delay = 250

confetti_scores = [50, 75, 100, 125, 150, 175,
                   200, 225, 250, 275, 300,
                   325, 350, 375, 400, 425,
                   450, 475, 500, 525, 550]
confetti_active = False
confetti_x, confetti_y = 0, 0

# Peak score is what the leaderboard ranks on. bean.score is spendable
# (shop + world unlocks), so the current value is not a measure of skill.
peak_score = max(bean.score, get_best_score())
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
                moon_unlocked
            )
            submit_current_run()
            running = False
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_b:
                shop_open = not shop_open
                click_sound.play()

            elif event.key == pygame.K_m:
                click_sound.play()
                # Submit before showing the menu so the board is up to date
                # when the player looks at it.
                submit_current_run()
                pygame.event.clear()
                choice = menu.run()
                pygame.event.clear()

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

                elif choice == "index":
                    pygame.event.clear()
                    index = Index(screen)
                    worlds = {
                        "earth": True,
                        "water": water_unlocked,
                        "fire": fire_unlocked,
                        "moon": moon_unlocked
                    }
                    index.run(worlds, collected_beans)
                    pygame.event.clear()

                elif choice == "start":
                    pass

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
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans, moon_unlocked)

                        elif item_key == "auto" and not auto_collect_owned:
                            bean.score -= cost
                            auto_collect_owned = True
                            floating_texts.append(FloatingText(640, 360, "AUTO COLLECT!"))
                            click_sound.play()
                            shop_cooldown = 20
                            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans, moon_unlocked)

                        elif item_key == "trap":
                            bean.score -= cost
                            trap_reduction += 1
                            trap_chance = max(0.01, 0.15 - trap_reduction * 0.03)
                            floating_texts.append(FloatingText(640, 360, f"TRAP SHIELD LV{trap_reduction}!"))
                            click_sound.play()
                            shop_cooldown = 20
                            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans, moon_unlocked)

    if shop_cooldown > 0:
        shop_cooldown -= 1

    if not shop_open:
        player_sprite.update()

        bean_range = bean.rect.inflate(100, 100)

        if player.rect.colliderect(bean_range):
            if not bean.triggered:
                bean.triggered = True
                if bean.is_trap:
                    bean.img = bean.hidden_trap_img
        else:
            bean.triggered = False

        if auto_collect_owned and bean_visible:
            bx, by = bean.rect.centerx, bean.rect.centery
            px, py = player.rect.centerx, player.rect.centery
            ddx, ddy = px - bx, py - by
            dist = math.sqrt(ddx * ddx + ddy * ddy)
            if dist > 1:
                speed_drift = 2
                bean.rect.x += (ddx / dist) * speed_drift
                bean.rect.y += (ddy / dist) * speed_drift

        current_time = pygame.time.get_ticks()

        if bean_visible and player.rect.colliderect(bean.rect):
            collect_sound.play()
            collect_sound.set_volume(0.3)
            player.boost_timer = 135

            if not bean.is_trap:
                if bean.is_gold:
                    collected_beans["gold"] = True
                elif bean.is_rainbow:
                    collected_beans["rainbow"] = True
                elif bean.is_legendary:
                    collected_beans["legendary"] = True
                else:
                    collected_beans["normal"] = True

            if bean.is_trap:
                bean.score -= 1
                floating_texts.append(FloatingText(player.rect.centerx, bean.rect.top, "-1 TRAP!"))
            elif getattr(bean, "is_gold", False):
                bean.score += 3
                floating_texts.append(FloatingText(player.rect.centerx, bean.rect.top, "+3 GOLD!"))
            elif getattr(bean, "is_rainbow", False):
                bean.score += 5
                floating_texts.append(FloatingText(player.rect.centerx, bean.rect.top, "+5 RAINBOW!"))
            elif getattr(bean, "is_legendary", False):
                bean.score += 10
                floating_texts.append(FloatingText(player.rect.centerx, bean.rect.top, "+10 LEGENDARY!"))
            else:
                bean.score += 1
                floating_texts.append(FloatingText(player.rect.centerx, bean.rect.top, "+1"))

            bean.is_gold = False
            bean.is_rainbow = False
            bean.is_trap = False
            bean.is_legendary = False

            save_data(bean, speed_level, auto_collect_owned, trap_reduction, trap_chance,
                      used_codes, current_world, water_unlocked, fire_unlocked, collected_beans, moon_unlocked)

            bean_visible = False
            bean_respawn_time = current_time + bean_delay

        if not bean_visible and pygame.time.get_ticks() >= bean_respawn_time:
            bean.rect.topleft = (random.randint(0, 1200), random.randint(0, 650))
            spawn_bean()
            bean_visible = True
            bean.triggered = False

        if bean.score < 0:
            bean.score = 0

        # Remember the highest we ever got, before the shop can spend it.
        # Push it to the board straight away -- waiting until quit/menu meant
        # a new player saw "NO SCORES YET" the whole time they were playing.
        if bean.score > peak_score:
            peak_score = bean.score
            set_best_score(peak_score)
            submit_score(get_player_name(), peak_score)

    screen.blit(BG, (0, 0))

    if bean.score in confetti_scores and not confetti_active:
        confetti_scores.remove(bean.score)
        confetti_active = True
        milestone_timer = 180

    if confetti_active:
        font = pygame.font.SysFont("slkscr", 75)
        text = font.render('MILESTONE!', False, (220, 220, 220))
        screen.blit(text, (screen_width // 2 - text.get_width() // 2, 100))
        milestone_timer -= 1
        if milestone_timer <= 0:
            confetti_active = False

    player_sprite.draw(screen)

    if bean_visible:
        bean.draw()

    bean.draw_score()

    for text in floating_texts:
        text.update()
        text.draw(screen)

    floating_texts = [t for t in floating_texts if t.alive()]

    hint_surf = hint_font.render("b = SHOP", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 30))

    hint_surf = hint_font.render("m = MENU", False, (220, 220, 220))
    screen.blit(hint_surf, (screen_width - hint_surf.get_width() - 12, screen_height - 50))

    if shop_open:
        shop_buttons = shop.draw(bean, speed_level, auto_collect_owned, trap_reduction)

    font = pygame.font.SysFont("slkscr", 25)
    fps = clock.get_fps()
    fps_text = font.render(f"FPS: {int(fps)}", False, (255, 255, 255))
    screen.blit(fps_text, (17, 675))

    pygame.display.flip()
    clock.tick(60)


