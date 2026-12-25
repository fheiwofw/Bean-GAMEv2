from settings import *

import gear
import polish
import weapons


CARD_W = 283
CARD_H = 404
CARD_GAP = 18
CARDS_Y = 186

TAB_W = 220
TAB_H = 46
TAB_GAP = 16
TAB_Y = 108

ART_BOX = (CARD_W - 44, 150)
ART_TOP = 64

TABS = [
    {"slot": "gun", "label": "GUNS", "unit": "SHOTS", "accent": (118, 170, 226)},
    {"slot": "melee", "label": "MELEE", "unit": "SWINGS", "accent": (230, 172, 82)},
    {"slot": "shield", "label": "SHIELDS", "unit": "BLOCKS", "accent": (108, 206, 190)},
]


class EquipmentScreen:
    def __init__(self, screen, bean, weapon_state, gear_state):
        self.screen = screen
        self.bean = bean
        self.weapon_state = weapon_state
        self.gear_state = gear_state
        self.width, self.height = screen.get_size()
        self.clock = pygame.time.Clock()
        self.tab = 0
        self.notice = 0
        self.hover = polish.Hover()
        self.bars = {}
        self.marker = polish.Slider(0.0, speed=0.2)

        self.font_title = pygame.font.SysFont("slkscr", 48)
        self.font_tab = pygame.font.SysFont("slkscr", 26)
        self.font_name = pygame.font.SysFont("slkscr", 28)
        self.font_body = pygame.font.SysFont("slkscr", 20)
        self.font_small = pygame.font.SysFont("slkscr", 16)
        self.font_status = pygame.font.SysFont("slkscr", 22)

        self.tabs = [pygame.Rect(self.tab_origin() + index * (TAB_W + TAB_GAP),
                                 TAB_Y, TAB_W, TAB_H)
                     for index in range(len(TABS))]
        self.back = pygame.Rect(46, 622, 170, 48)

    def tab_origin(self):
        span = len(TABS) * TAB_W + (len(TABS) - 1) * TAB_GAP
        return self.width // 2 - span // 2

    def slot(self):
        return TABS[self.tab]["slot"]

    def accent(self):
        return TABS[self.tab]["accent"]

    def table(self):
        if self.slot() == "gun":
            return weapons.WEAPONS

        return gear.SLOTS[self.slot()]["table"]

    def folder(self):
        if self.slot() == "gun":
            return weapons.ART_FOLDER

        return gear.SLOTS[self.slot()]["folder"]

    def cap(self, item):
        return item["shots"] if self.slot() == "gun" else item["uses"]

    def owned(self, item):
        if self.slot() == "gun":
            return weapons.owns(self.weapon_state, item["key"])

        return gear.owns(self.gear_state, self.slot(), item["key"])

    def equipped(self, item):
        if self.slot() == "gun":
            return self.weapon_state["weapon"] == item["key"]

        return self.gear_state["equipped"][self.slot()] == item["key"]

    def left(self, item):
        if self.slot() == "gun":
            return weapons.shots_left(self.weapon_state, item["key"])

        return gear.uses_left(self.gear_state, self.slot(), item["key"])

    def cards(self):
        items = self.table()
        span = len(items) * CARD_W + (len(items) - 1) * CARD_GAP
        start = self.width // 2 - span // 2

        return [(pygame.Rect(start + index * (CARD_W + CARD_GAP), CARDS_Y, CARD_W, CARD_H), item)
                for index, item in enumerate(items)]

    def pick(self, item):
        self.hover.press((self.slot(), item["key"]))

        if self.owned(item):
            click_sound.play()

            if self.slot() == "gun":
                weapons.equip(self.weapon_state, item["key"])
            else:
                gear.equip(self.gear_state, self.slot(), item["key"])

            return

        if self.bean.score < item["cost"]:
            self.notice = 90
            return

        click_sound.play()
        self.bean.score -= item["cost"]

        if self.slot() == "gun":
            weapons.buy(self.weapon_state, item["key"])
        else:
            gear.buy(self.gear_state, self.slot(), item["key"])

    def run(self):
        while True:
            self.draw()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return self.weapon_state, self.gear_state

                    if event.key in (pygame.K_RIGHT, pygame.K_e):
                        click_sound.play()
                        self.tab = (self.tab + 1) % len(TABS)

                    if event.key in (pygame.K_LEFT, pygame.K_q):
                        click_sound.play()
                        self.tab = (self.tab - 1) % len(TABS)

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.back.collidepoint(event.pos):
                        click_sound.play()
                        return self.weapon_state, self.gear_state

                    for index, rect in enumerate(self.tabs):
                        if rect.collidepoint(event.pos) and index != self.tab:
                            click_sound.play()
                            self.tab = index

                    for rect, item in self.cards():
                        if rect.collidepoint(event.pos):
                            self.pick(item)

            pygame.display.flip()
            self.clock.tick(60)

    def draw(self):
        self.screen.fill((27, 29, 38))

        title = self.font_title.render("EQUIPMENT", False, (255, 255, 255))
        self.screen.blit(title, (self.width // 2 - title.get_width() // 2, 32))

        beans = self.font_body.render(f"{self.bean.score} BEANS", False, (180, 255, 180))
        self.screen.blit(beans, (self.width - 46 - beans.get_width(), 44))

        mouse = pygame.mouse.get_pos()

        for index, rect in enumerate(self.tabs):
            self.draw_tab(rect, index, mouse)

        self.draw_tab_marker()

        for rect, item in self.cards():
            self.draw_card(rect, item, mouse)

        self.draw_back(mouse)

        hint = self.font_small.render(
            "CLICK A CARD TO BUY OR EQUIP        LEFT / RIGHT CHANGES TAB        ESC TO LEAVE",
            False, (120, 126, 142))
        self.screen.blit(hint, (self.width // 2 - hint.get_width() // 2, 684))

        if self.notice > 0:
            self.notice -= 1
            warn = self.font_body.render("NOT ENOUGH BEANS", False, (250, 170, 170))
            self.screen.blit(warn, (self.width // 2 - warn.get_width() // 2, 596))

    def draw_tab(self, rect, index, mouse):
        info = TABS[index]
        active = index == self.tab
        amount = self.hover.update(("tab", index), rect.collidepoint(mouse) and not active)

        base = tuple(c // 3 for c in info["accent"]) if active else (38, 41, 52)
        body = polish.mix(base, (56, 60, 74), amount)
        box = rect if active else polish.lift(rect, amount, rise=2, grow=4)

        polish.plate(self.screen, box, body,
                     polish.mix((70, 75, 90), info["accent"], max(amount, 1.0 if active else 0.0)),
                     radius=8, width=2, sheen=active)

        label = self.font_tab.render(info["label"], False,
                                     (255, 255, 255) if active
                                     else polish.mix((160, 168, 186), (225, 230, 240), amount))
        self.screen.blit(label, (box.centerx - label.get_width() // 2,
                                 box.centery - label.get_height() // 2))

    def draw_tab_marker(self):
        spot = self.marker.to(float(self.tab))
        low = max(0, min(len(TABS) - 1, int(spot)))
        high = min(len(TABS) - 1, low + 1)
        blend = spot - low

        x = int(self.tabs[low].x + (self.tabs[high].x - self.tabs[low].x) * blend)
        accent = polish.mix(TABS[low]["accent"], TABS[high]["accent"], blend)

        pygame.draw.rect(self.screen, accent,
                         (x + 16, self.tabs[0].bottom + 7, TAB_W - 32, 4), border_radius=2)

    def draw_back(self, mouse):
        amount = self.hover.update("back", self.back.collidepoint(mouse))
        box = polish.lift(self.back, amount, rise=3, grow=6)

        polish.drop(self.screen, box, (16, 17, 24), 5 - int(2 * amount), 10)
        polish.plate(self.screen, box, polish.mix((42, 45, 56), (66, 71, 86), amount),
                     polish.mix((150, 158, 176), (235, 240, 250), amount), radius=10)

        label = self.font_body.render("BACK", False, (235, 238, 245))
        self.screen.blit(label, (box.centerx - label.get_width() // 2,
                                 box.centery - label.get_height() // 2))

    def draw_card(self, rect, item, mouse):
        accent = self.accent()
        equipped = self.equipped(item)
        owned = self.owned(item)
        key = (self.slot(), item["key"])

        amount = self.hover.update(key, rect.collidepoint(mouse))
        box = polish.lift(rect, max(0.0, amount - self.hover.squash(key)), rise=6, grow=10)

        if equipped:
            body = tuple(c // 4 + 18 for c in accent)
        elif owned:
            body = (44, 48, 60)
        else:
            body = (36, 38, 48)

        body = polish.mix(body, tuple(min(c // 2 + 40, 255) for c in accent), amount * 0.45)

        polish.drop(self.screen, box, (14, 15, 22), 8 - int(4 * amount), 14)
        polish.plate(self.screen, box, body,
                     polish.mix(accent if equipped else (76, 82, 98), accent, amount),
                     radius=14, width=3 if equipped else 2, sheen=False)

        name = self.font_name.render(item["name"], False, (255, 255, 255))
        self.screen.blit(name, (box.centerx - name.get_width() // 2, box.y + 18))

        art = gear.fit_sprite(self.folder(), item["art"], *ART_BOX)
        self.screen.blit(art, art.get_rect(center=(box.centerx,
                                                   box.y + ART_TOP + ART_BOX[1] // 2
                                                   - int(4 * amount))))

        perk = self.font_body.render(item["perk"], False, accent)
        self.screen.blit(perk, (box.centerx - perk.get_width() // 2, box.y + 228))

        blurb = self.font_small.render(item["blurb"], False, (176, 184, 202))
        self.screen.blit(blurb, (box.centerx - blurb.get_width() // 2, box.y + 258))

        self.draw_durability(box, item, owned, key)
        self.draw_status(box, item, equipped, owned)

    def draw_durability(self, rect, item, owned, key):
        cap = self.cap(item)
        unit = TABS[self.tab]["unit"]

        if cap is None:
            label = self.font_small.render("NEVER BREAKS", False, (150, 200, 165))
            self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 292))
            return

        if not owned:
            label = self.font_small.render(f"{cap} {unit} PER BUY", False, (186, 182, 164))
            self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 292))
            return

        left = self.left(item)

        if left is None:
            left = cap

        share = max(0.0, min(1.0, left / cap))

        if key not in self.bars:
            self.bars[key] = polish.Slider(share)

        shown = self.bars[key].to(share)

        if share <= 0.1:
            fill = (225, 85, 80)
        elif share <= 0.33:
            fill = (235, 175, 75)
        else:
            fill = (120, 210, 125)

        label = self.font_small.render(f"{left} / {cap} {unit}", False, fill)
        self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.y + 292))

        track = pygame.Rect(rect.x + 34, rect.y + 314, rect.width - 68, 12)
        pygame.draw.rect(self.screen, (24, 26, 34), track, border_radius=6)

        if shown > 0:
            pygame.draw.rect(self.screen, fill,
                             (track.x, track.y, max(4, int(track.width * shown)), track.height),
                             border_radius=6)

        pygame.draw.rect(self.screen, (150, 158, 176), track, 2, border_radius=6)

    def draw_status(self, rect, item, equipped, owned):
        if equipped:
            text, color = "EQUIPPED", (170, 255, 180)
        elif owned:
            text, color = "CLICK TO EQUIP", (210, 218, 236)
        elif self.bean.score >= item["cost"]:
            text, color = f"BUY  {item['cost']}", (255, 215, 150)
        else:
            text, color = f"NEED  {item['cost']}", (210, 140, 140)

        label = self.font_status.render(text, False, color)
        self.screen.blit(label, (rect.centerx - label.get_width() // 2, rect.bottom - 48))


def run_equipment_screen(screen, bean, weapon_state, gear_state):
    return EquipmentScreen(screen, bean, weapon_state, gear_state).run()
