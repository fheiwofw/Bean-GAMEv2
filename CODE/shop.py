import polish

from settings import *
from upgrades import MAX_LEVELS

PANEL_W = 1100
PANEL_H = 590
PANEL_Y = 70

SIDE_PAD = 20
ROW_W = 520
ROW_GAP = 6
ROW_H_MAX = 66
COLUMN_GAP = 20
PER_COLUMN = 6

COLUMN_TITLES = ("BEANS & SURVIVAL", "COMBAT")
ACCENTS = ((124, 204, 124), (118, 170, 226))


class Shop:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.font_title = pygame.font.SysFont("slkscr", 55)
        self.font_item = pygame.font.SysFont("slkscr", 26)
        self.font_chip = pygame.font.SysFont("slkscr", 20)
        self.font_desc = pygame.font.SysFont("slkscr", 18)
        self.font_hint = pygame.font.SysFont("slkscr", 18)

        self.items = [
            {"name": "SPEED BOOST", "desc": "+1 speed per level", "cost": 25, "key": "speed"},
            {"name": "AUTO COLLECT", "desc": "Beans drift to you", "cost": 75, "key": "auto"},
            {"name": "MAGNET", "desc": "Beans drift in faster", "cost": 120,
             "key": "magnet", "level": "magnet_level"},
            {"name": "TRAP SHIELD", "desc": "Fewer traps per level", "cost": 45, "key": "trap"},
            {"name": "EXTRA HEART", "desc": "+1 heart, filled on buy", "cost": 250,
             "key": "hearts", "level": "heart_level"},
            {"name": "GRENADE BELT", "desc": "+1 grenade you can hold", "cost": 150,
             "key": "grenades", "level": "grenade_level"},

            {"name": "FIRE RATE", "desc": "Shoot faster, up to 30/sec", "cost": 200,
             "key": "fire", "level": "fire_level"},
            {"name": "BULLET DAMAGE", "desc": "+1 damage per bullet", "cost": 300,
             "key": "damage", "level": "damage_level"},
            {"name": "EXTRA GUNS", "desc": "+1 barrel, no limit", "cost": 400,
             "key": "guns", "level": "gun_level"},
            {"name": "AUTO SHOOT", "desc": "Fires by itself, all round", "cost": 1200,
             "key": "autoshoot", "level": "autoshoot_level"},
            {"name": "ABILITIES", "desc": "Super kill, freeze, shield", "cost": 2000,
             "key": "abilities", "level": "ability_level"},
        ]

        self.panel = pygame.Rect(self.width // 2 - PANEL_W // 2, PANEL_Y, PANEL_W, PANEL_H)
        self.hover = polish.Hover()
        self.measure()

    def measure(self):
        self.title_y = self.panel.y + 14
        title_h = self.font_title.size("BEAN SHOP")[1]

        self.rule_y = self.title_y + title_h + 6
        self.column_title_y = self.rule_y + 12
        self.rows_top = self.column_title_y + self.font_chip.size("X")[1] + 14

        spare = self.panel.bottom - 20 - self.rows_top
        self.row_h = min(ROW_H_MAX, (spare - (PER_COLUMN - 1) * ROW_GAP) // PER_COLUMN)

    def column_x(self, column):
        return self.panel.x + SIDE_PAD + column * (ROW_W + COLUMN_GAP)

    def draw(self, bean, speed_level, auto_collect_owned, trap_reduction, upgrades):
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(215)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        pygame.draw.rect(self.screen, (24, 36, 24), self.panel, border_radius=10)
        pygame.draw.rect(self.screen, (52, 78, 52), self.panel.inflate(-12, -12), 1,
                         border_radius=8)
        pygame.draw.rect(self.screen, (124, 204, 124), self.panel, 2, border_radius=10)

        self.draw_header(bean)

        buttons = []

        for index, item in enumerate(self.items):
            column, row = divmod(index, PER_COLUMN)
            row_rect = pygame.Rect(self.column_x(column),
                                   self.rows_top + row * (self.row_h + ROW_GAP),
                                   ROW_W, self.row_h)
            buttons.append(self.draw_row(row_rect, item, column, bean, upgrades,
                                         speed_level, auto_collect_owned, trap_reduction))

        hint = self.font_hint.render("PRESS  B  TO CLOSE", False, (135, 150, 135))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, self.panel.bottom + 16))

        return buttons

    def draw_header(self, bean):
        title = self.font_title.render("BEAN SHOP", False, (255, 230, 100))
        title_x = self.width // 2 - title.get_width() // 2
        self.screen.blit(title, (title_x, self.title_y))

        pygame.draw.line(self.screen, (168, 142, 56),
                         (title_x - 26, self.rule_y),
                         (title_x + title.get_width() + 26, self.rule_y), 2)

        beans = self.font_item.render(f"{bean.score} BEANS", False, (180, 255, 180))
        self.screen.blit(beans, (self.panel.right - SIDE_PAD - beans.get_width(),
                                 self.title_y + 14))

        for column, name in enumerate(COLUMN_TITLES):
            x = self.column_x(column)
            label = self.font_chip.render(name, False, ACCENTS[column])
            self.screen.blit(label, (x + 6, self.column_title_y))
            pygame.draw.line(self.screen, ACCENTS[column],
                             (x + 6, self.rows_top - 8), (x + ROW_W, self.rows_top - 8), 1)

    def row_state(self, item, upgrades, speed_level, auto_collect_owned, trap_reduction):
        level_key = item.get("level")

        if level_key:
            level = upgrades[level_key]
            cap = MAX_LEVELS[level_key]

            if cap is None:
                return f"LV {level}", False, item["cost"] * (level + 1)

            if cap == 1:
                return ("ON" if level else "OFF"), level >= 1, item["cost"]

            return f"{level}/{cap}", level >= cap, item["cost"] * (level + 1)

        if item["key"] == "speed":
            return f"LV {speed_level}", False, item["cost"]

        if item["key"] == "auto":
            return ("ON" if auto_collect_owned else "OFF"), auto_collect_owned, item["cost"]

        return f"LV {trap_reduction}", False, item["cost"]

    def draw_row(self, row_rect, item, column, bean, upgrades,
                 speed_level, auto_collect_owned, trap_reduction):

        chip, locked, cost = self.row_state(item, upgrades, speed_level,
                                            auto_collect_owned, trap_reduction)
        can_afford = bean.score >= cost
        dim = not can_afford and not locked

        live = can_afford and not locked
        amount = self.hover.update(item["key"], live and row_rect.collidepoint(
            pygame.mouse.get_pos()))
        shift = int(3 * amount)

        body = (30, 34, 30) if dim else polish.mix((37, 50, 37), (56, 76, 54), amount)
        accent = (84, 104, 84) if dim else polish.mix(
            ACCENTS[column], (255, 255, 255), amount * 0.5)

        pygame.draw.rect(self.screen, body, row_rect, border_radius=6)
        pygame.draw.rect(self.screen, polish.mix((62, 80, 62), ACCENTS[column], amount),
                         row_rect, 1, border_radius=6)
        pygame.draw.rect(self.screen, accent,
                         (row_rect.x + 2, row_rect.y + 8 - shift // 2,
                          4 + shift // 2, row_rect.height - 16 + shift))

        btn_rect = pygame.Rect(row_rect.right - 154, row_rect.y + 10,
                               142, row_rect.height - 20)

        name = self.font_item.render(item["name"], False,
                                     (150, 160, 150) if dim else (255, 255, 255))
        self.screen.blit(name, (row_rect.x + 18 + shift, row_rect.y + 5))

        desc = self.font_desc.render(item["desc"], False,
                                     (112, 134, 112) if dim else
                                     polish.mix((150, 185, 150), (205, 230, 205), amount))
        self.screen.blit(desc, (row_rect.x + 18 + shift,
                                row_rect.bottom - 6 - desc.get_height()))

        chip_surf = self.font_chip.render(chip, False,
                                          (120, 225, 140) if locked else (195, 208, 195))
        self.screen.blit(chip_surf, (btn_rect.x - 16 - chip_surf.get_width(),
                                     row_rect.centery - chip_surf.get_height() // 2))

        self.draw_button(btn_rect, item, locked, cost, can_afford, amount)

        return btn_rect, item["key"], cost

    def draw_button(self, btn_rect, item, locked, cost, can_afford, amount=0.0):
        if locked:
            body = (46, 52, 46)
            edge = (96, 112, 96)
            label = "MAX" if item.get("level") else "OWNED"
        elif can_afford:
            body = polish.mix((48, 126, 58), (88, 188, 100), amount)
            edge = polish.mix((142, 226, 150), (228, 255, 232), amount)
            label = f"BUY  {cost}"
        else:
            body = (74, 40, 40)
            edge = (150, 96, 96)
            label = f"{cost}"

        box = polish.lift(btn_rect, amount, rise=2, grow=4)

        if amount > 0.02:
            polish.drop(self.screen, box, (16, 26, 16), 3, 5)

        polish.plate(self.screen, box, body, edge, radius=5, width=1,
                     sheen=can_afford and not locked)

        text = self.font_chip.render(label, False, (255, 255, 255) if not locked
                                     else (170, 180, 170))
        self.screen.blit(text, (box.centerx - text.get_width() // 2,
                                box.centery - text.get_height() // 2))
