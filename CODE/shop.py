from settings import *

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
            {"name": "TRAP SHIELD", "desc": "Reduces trap chance per lvl", "cost": 45, "key": "trap"},
        ]

    def draw(self, bean, speed_level, auto_collect_owned, trap_reduction):
        overlay = pygame.Surface((self.width, self.height))
        overlay.set_alpha(210)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        panel_w, panel_h = 540, 500
        panel = pygame.Rect(self.width // 2 - panel_w // 2, 100, panel_w, panel_h)
        pygame.draw.rect(self.screen, (25, 38, 25), panel, border_radius=10)
        pygame.draw.rect(self.screen, (120, 200, 120), panel, 2, border_radius=10)

        title_surf = self.font_title.render("☕  BEAN SHOP  ☕", False, (255, 230, 100))
        self.screen.blit(title_surf, (self.width // 2 - title_surf.get_width() // 2, 115))

        score_surf = self.font_item.render(f"Beans: {bean.score}", False, (180, 255, 180))
        self.screen.blit(score_surf, (self.width // 2 - score_surf.get_width() // 2, 168))

        hint_surf = self.font_hint.render("Press B to close", False, (140, 140, 140))
        self.screen.blit(hint_surf, (self.width // 2 - hint_surf.get_width() // 2, 194))

        buttons = []
        for i, item in enumerate(self.items):
            row_y = 230 + i * 115
            row_rect = pygame.Rect(panel.x + 18, row_y, panel_w - 36, 100)
            pygame.draw.rect(self.screen, (40, 55, 40), row_rect, border_radius=7)
            pygame.draw.rect(self.screen, (80, 100, 80), row_rect, 1, border_radius=7)

            if item["key"] == "speed":
                owned_label = f"Level {speed_level}"
                already_own = False
            elif item["key"] == "auto":
                owned_label = "ACTIVE" if auto_collect_owned else "not owned"
                already_own = auto_collect_owned
            else:
                owned_label = f"Level {trap_reduction}"
                already_own = False

            name_surf = self.font_item.render(item["name"], False, (255, 255, 255))
            self.screen.blit(name_surf, (row_rect.x + 12, row_rect.y + 10))

            desc_surf = self.font_small.render(item["desc"], False, (160, 200, 160))
            self.screen.blit(desc_surf, (row_rect.x + 12, row_rect.y + 40))

            owned_color = (100, 220, 120) if (auto_collect_owned and item["key"] == "auto") else (180, 180, 180)
            owned_surf = self.font_small.render(owned_label, False, owned_color)
            self.screen.blit(owned_surf, (row_rect.x + 12, row_rect.y + 66))

            btn_rect = pygame.Rect(row_rect.right - 130, row_rect.y + 22, 118, 52)
            can_afford = bean.score >= item["cost"]

            if already_own:
                btn_col = (55, 55, 55)
                btn_label = "OWNED"
            elif can_afford:
                btn_col = (50, 130, 60)
                btn_label = f"BUY  {item['cost']}"
            else:
                btn_col = (100, 45, 45)
                btn_label = f"BUY  {item['cost']}"

            mouse_pos = pygame.mouse.get_pos()
            if btn_rect.collidepoint(mouse_pos) and can_afford and not already_own:
                btn_col = tuple(min(c + 35, 255) for c in btn_col)

            pygame.draw.rect(self.screen, btn_col, btn_rect, border_radius=6)
            pygame.draw.rect(self.screen, (200, 200, 200), btn_rect, 1, border_radius=6)

            btn_surf = self.font_small.render(btn_label, False, (255, 255, 255))
            self.screen.blit(btn_surf,
                (btn_rect.centerx - btn_surf.get_width() // 2,
                 btn_rect.centery - btn_surf.get_height() // 2))

            buttons.append((btn_rect, item["key"], item["cost"]))

        return buttons