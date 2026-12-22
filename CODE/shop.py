from settings import *
from upgrades import MAX_LEVELS

PANEL_W = 1100
PANEL_H = 580
PANEL_Y = 80

ROW_W = 520
ROW_H = 72
ROW_GAP = 4
ROWS_TOP = 205
COLUMN_GAP = 16
PER_COLUMN = 6


class Shop:
    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.font_title = pygame.font.SysFont("slkscr", 55)
        self.font_item = pygame.font.SysFont("slkscr", 26)
        self.font_small = pygame.font.SysFont("slkscr", 20)
        self.font_hint = pygame.font.SysFont("slkscr", 18)

        self.items = [
            {"name": "SPEED BOOST", "desc": "+1 speed per level", "cost": 25, "key": "speed"},
            {"name": "AUTO COLLECT", "desc": "Beans drift to you", "cost": 75, "key": "auto"},
            {"name": "MAGNET", "desc": "Beans drift in faster", "cost": 120,
             "key": "magnet", "level": "magnet_level"},
            {"name": "TRAP SHIELD", "desc": "Reduces trap chance per lvl", "cost": 45, "key": "trap"},
            {"name": "EXTRA HEART", "desc": "+1 heart, filled on buy", "cost": 250,
             "key": "hearts", "level": "heart_level"},
            {"name": "FIRE RATE", "desc": "Shoot faster, up to 30 a sec", "cost": 200,
             "key": "fire", "level": "fire_level"},
            {"name": "BULLET DAMAGE", "desc": "+1 damage per bullet", "cost": 300,
             "key": "damage", "level": "damage_level"},
            {"name": "EXTRA GUNS", "desc": "+1 barrel, no limit", "cost": 400,
             "key": "guns", "level": "gun_level"},
            {"name": "GRENADE BELT", "desc": "+1 grenade you can carry", "cost": 150,
             "key": "grenades", "level": "grenade_level"},
            {"name": "AUTO SHOOT", "desc": "Fires all round by itself", "cost": 1200,
             "key": "autoshoot", "level": "autoshoot_level"},
            {"name": "ABILITIES", "desc": "Super kill, freeze, shield", "cost": 2000,
             "key": "abilities", "level": "ability_level"},
        ]

    def draw(self, bean, speed_level, auto_collect_owned, trap_reduction, upgrades):
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(210)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(self.width // 2 - PANEL_W // 2, PANEL_Y, PANEL_W, PANEL_H)
        pygame.draw.rect(self.screen, (25, 38, 25), panel, border_radius=10)
        pygame.draw.rect(self.screen, (120, 200, 120), panel, 2, border_radius=10)

        title_surf = self.font_title.render("☕  BEAN SHOP  ☕", False, (255, 230, 100))
        self.screen.blit(title_surf, (self.width // 2 - title_surf.get_width() // 2, 110))

        score_surf = self.font_item.render(f"Beans: {bean.score}", False, (180, 255, 180))
        self.screen.blit(score_surf, (self.width // 2 - score_surf.get_width() // 2, 165))

        hint_surf = self.font_hint.render("Press B to close", False, (140, 140, 140))
        self.screen.blit(hint_surf, (self.width // 2 - hint_surf.get_width() // 2, 193))

        buttons = []

        for index, item in enumerate(self.items):
            column, row = divmod(index, PER_COLUMN)

            row_rect = pygame.Rect(
                panel.x + 18 + column * (ROW_W + COLUMN_GAP),
                ROWS_TOP + row * (ROW_H + ROW_GAP),
                ROW_W,
                ROW_H
            )

            buttons.append(self.draw_row(row_rect, item, bean, upgrades,
                                         speed_level, auto_collect_owned, trap_reduction))

        return buttons

    def row_state(self, item, upgrades, speed_level, auto_collect_owned, trap_reduction):
        """Returns the owned label, whether it is unbuyable, and the live cost."""
        level_key = item.get("level")

        if level_key:
            level = upgrades[level_key]
            cap = MAX_LEVELS[level_key]
            cost = item["cost"] * (level + 1)

            if cap is None:
                return f"Level {level}  (no limit)", False, cost

            if cap == 1:
                return ("ACTIVE" if level else "not owned"), level >= 1, item["cost"]

            return f"Level {level} / {cap}", level >= cap, cost

        if item["key"] == "speed":
            return f"Level {speed_level}", False, item["cost"]

        if item["key"] == "auto":
            owned = auto_collect_owned
            return ("ACTIVE" if owned else "not owned"), owned, item["cost"]

        return f"Level {trap_reduction}", False, item["cost"]

    def draw_row(self, row_rect, item, bean, upgrades,
                 speed_level, auto_collect_owned, trap_reduction):

        owned_label, locked, cost = self.row_state(
            item, upgrades, speed_level, auto_collect_owned, trap_reduction)

        pygame.draw.rect(self.screen, (40, 55, 40), row_rect, border_radius=7)
        pygame.draw.rect(self.screen, (80, 100, 80), row_rect, 1, border_radius=7)

        name_surf = self.font_item.render(item["name"], False, (255, 255, 255))
        self.screen.blit(name_surf, (row_rect.x + 12, row_rect.y + 4))

        desc_surf = self.font_small.render(item["desc"], False, (160, 200, 160))
        self.screen.blit(desc_surf, (row_rect.x + 12, row_rect.y + 30))

        owned_color = (100, 220, 120) if locked else (180, 180, 180)
        owned_surf = self.font_small.render(owned_label, False, owned_color)
        self.screen.blit(owned_surf, (row_rect.x + 12, row_rect.y + 50))

        btn_rect = pygame.Rect(row_rect.right - 142, row_rect.y + 13, 130, 46)
        can_afford = bean.score >= cost

        if locked:
            btn_col = (55, 55, 55)
            btn_label = "MAX" if item.get("level") else "OWNED"
        elif can_afford:
            btn_col = (50, 130, 60)
            btn_label = f"BUY  {cost}"
        else:
            btn_col = (100, 45, 45)
            btn_label = f"BUY  {cost}"

        if btn_rect.collidepoint(pygame.mouse.get_pos()) and can_afford and not locked:
            btn_col = tuple(min(c + 35, 255) for c in btn_col)

        pygame.draw.rect(self.screen, btn_col, btn_rect, border_radius=6)
        pygame.draw.rect(self.screen, (200, 200, 200), btn_rect, 1, border_radius=6)

        btn_surf = self.font_small.render(btn_label, False, (255, 255, 255))
        self.screen.blit(
            btn_surf,
            (btn_rect.centerx - btn_surf.get_width() // 2,
             btn_rect.centery - btn_surf.get_height() // 2)
        )

        return btn_rect, item["key"], cost