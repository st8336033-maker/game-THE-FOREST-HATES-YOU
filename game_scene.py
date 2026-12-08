import math
import random
from settings import W, H, TILE, FONT, START_LIVES, MAX_LIVES, STEP, LAYER_Y0, LAYER_SPEED
from scene import Scene
from button import Button
from level import Level
from levels_data import LEVELS
from player import Player
from projectile import Axe
from trees import draw_tree_art, draw_tree
import pixel_font
from pixel_font import draw_coin_px
from utils import overlap, draw_gradient, draw_heart, shadow_text, shade, panel_box

EMPTY = frozenset()


class GameScene(Scene):
    """Сам геймплей: рівень, гравець, вороги, чекпоінти, HUD, меню паузи."""

    def __init__(self, game, level_index):
        super().__init__(game)
        self.level_index = level_index
        self.level = Level(level_index)
        self.reset()

    # ---------- старт / перезапуск ----------
    def reset(self):
        lv = self.level
        self.lives = START_LIVES
        self.score = 0
        self.coins_got = 0
        self.time = 0.0
        self.t = 0.0
        self.deaths = 0
        self.collected = set()
        self.cp_pos = lv.start
        self.cp_score = 0
        self.cp_coins = 0
        self.cp_collected = set()
        for cp in lv.checkpoints:
            cp.active = False
        self.spawn_entities()
        self.player = Player(self.game.appearance, *lv.start)
        self.axes = []
        self.particles = []
        self.state = "play"
        self.state_timer = 0.0
        self.toast, self.toast_t = "", 0.0
        self.cam_x = 0.0
        self.overlay_buttons = []
        self.overlay_title = ""
        self.overlay_lines = []

    def spawn_entities(self):
        self.trees, self.items = self.level.create_entities()
        for it in self.items:
            if it.id in self.collected:
                it.collected = True

    def respawn(self):
        self.collected = set(self.cp_collected)
        self.score, self.coins_got = self.cp_score, self.cp_coins
        self.spawn_entities()
        self.player = Player(self.game.appearance, *self.cp_pos)
        self.player.invuln = 1.3
        self.axes = []
        self.state = "play"
        self.cam_x = self._target_cam()

    # ---------- події ----------
    def on_key(self, key):
        if key in ("escape", "p"):
            if self.state == "play":
                self.show_overlay("paused")
            elif self.state == "paused":
                self.state = "play"
        elif key == "return" and self.state == "won" and self.level_index + 1 < len(LEVELS):
            self.next_level()
        elif key == "r" and self.state in ("lost", "paused"):
            self.reset()

    def on_click(self, x, y):
        if self.state in ("paused", "won", "lost"):
            for b in self.overlay_buttons:
                if b.contains(x, y):
                    b.click()
                    return True
            return False
        if self.state == "play":
            p = self.player
            if p.axe_cd <= 0:
                sx, sy = p.cx, p.y + 16
                dx, dy = x + self.cam_x - sx, y - sy
                d = math.hypot(dx, dy) or 1.0
                self.axes.append(Axe(sx, sy, dx / d * 640, dy / d * 640 - 60))
                self.game.sound.play("throw")
                p.axe_cd = 0.45
                p.facing = 1 if dx >= 0 else -1
        return True

    def show_overlay(self, kind):
        """Збирає вміст панелі: заголовок, рядки статистики та кнопки."""
        self.state = kind
        rows, buttons, title, color = [], [], "", "#ffd75a"
        total_coins = self.level.total_coins
        if kind == "paused":
            title = "ПАУЗА"
            buttons = [("Продовжити", self.resume, "#3d7a3d"),
                       ("Спочатку", self.reset, "#a07a2a"),
                       ("В меню", self.to_menu, "#8f3b3b")]
        elif kind == "lost":
            title, color = "ПОРАЗКА", "#ff7a6a"
            rows = [("Очки", self.score), ("Монети", f"{self.coins_got}/{total_coins}")]
            buttons = [("Ще раз", self.reset, "#3d7a3d"), ("В меню", self.to_menu, "#8f3b3b")]
        elif kind == "won":
            title = "РІВЕНЬ ПРОЙДЕНО!"
            rows = [("Очки", self.score), ("Рекорд", self.game.save.best(self.level_index)),
                    ("Монети", f"{self.coins_got}/{total_coins}"), ("Життя", self.lives),
                    ("Смертей", self.deaths)]
            if self.level_index + 1 < len(LEVELS):
                buttons.append(("Далі", self.next_level, "#3d7a3d"))
            buttons += [("Ще раз", self.reset, "#a07a2a"), ("В меню", self.to_menu, "#8f3b3b")]
        self.overlay_title, self.overlay_color, self.overlay_rows = title, color, rows
        pw = 460
        total = 30 + 28 + 26 + len(rows) * 30 + (12 if rows else 0) + len(buttons) * 52 + 14
        self.panel = (W / 2 - pw / 2, (H - total) / 2, W / 2 + pw / 2, (H + total) / 2)
        y = self.panel[1] + 30 + 28 + 26 + len(rows) * 30 + (12 if rows else 0)
        self.overlay_buttons = []
        for text, cmd, col in buttons:
            self.overlay_buttons.append(Button(W / 2 - 170, y, 340, 44, text.upper(), cmd, 20, col))
            y += 52

    def resume(self):
        self.state = "play"

    def to_menu(self):
        from level_select_scene import LevelSelectScene
        self.game.change_scene(LevelSelectScene(self.game))

    def next_level(self):
        self.game.change_scene(GameScene(self.game, self.level_index + 1))

    # ---------- логіка ----------
    def update(self, dt):
        self.t += dt
        self.toast_t = max(0.0, self.toast_t - dt)
        self._update_particles(dt)
        if self.state == "play":
            self.time += dt
            n = max(1, math.ceil(dt / STEP))
            h = dt / n
            for i in range(n):
                self.step(h, self.game.pressed if i == 0 else EMPTY)
                if self.state != "play":
                    break
            self.cam_x += (self._target_cam() - self.cam_x) * min(1.0, 6 * dt)
        elif self.state == "dying":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.respawn()

    def _target_cam(self):
        p = self.player
        target = p.cx - W / 2 + p.facing * 60
        return max(0.0, min(self.level.width - W, target))

    def step(self, h, pressed):
        p, lv = self.player, self.level
        p.update(h, self.game.keys, pressed, lv)
        if p.jumped:
            p.jumped = False
            self.game.sound.play("jump")
        if p.y > H + 80:
            self.kill_player()
            return
        hb = (p.x + 4, p.y + 6, p.w - 8, p.h - 6)
        for r in lv.hazard_rects(*hb):
            if overlap(hb, r):
                self.kill_player()
                return

        for t in self.trees:
            t.update(h, lv, p, lv.speed)
        for a in self.axes:
            res = a.update(h, lv, self.trees)
            if res:
                tree, killed = res
                self.burst(a.x, a.y, "#cfd8dc", 6)
                self.game.sound.play("chop")
                if killed:
                    self.score += 50
                    self.burst(tree.cx, tree.cy, lv.theme["leaf"], 14)
        self.axes = [a for a in self.axes if a.alive]
        self.trees = [t for t in self.trees if t.alive]

        prect = p.rect()
        for t in self.trees:
            hr = t.hit_rect()
            if hr and overlap(prect, hr):
                if t.stompable and p.vy > 80 and (p.y + p.h) - hr[1] < 24:
                    self.game.sound.play("stomp")
                    if t.hit(2):
                        self.score += 50
                        self.burst(t.cx, t.cy, lv.theme["leaf"], 14)
                    p.vy, p.on_ground = -470, False
                else:
                    self.hurt_player(hr[0] + hr[2] / 2)
                    if self.state != "play":
                        return
                    break

        for it in self.items:
            if not it.collected and overlap(prect, it.rect()):
                it.collected = True
                self.collected.add(it.id)
                self.game.sound.play("coin" if it.kind == "coin" else "heart")
                if it.kind == "coin":
                    self.score += 10
                    self.coins_got += 1
                else:
                    self.lives = min(MAX_LIVES, self.lives + 1)
                    self.say("+1 життя!")
        for cp in lv.checkpoints:
            if not cp.active and overlap(prect, cp.rect()):
                for o in lv.checkpoints:
                    o.active = False
                cp.active = True
                self.cp_pos = (cp.x + (TILE - p.w) / 2, cp.base_y - p.h)
                self.cp_score, self.cp_coins = self.score, self.coins_got
                self.cp_collected = set(self.collected)
                self.say("Чекпоінт збережено!")
                self.game.sound.play("checkpoint")
        if lv.exit and overlap(prect, lv.exit.rect()):
            self.win()

    def hurt_player(self, source_x):
        p = self.player
        if p.invuln > 0:
            return
        self.lives -= 1
        self.burst(p.cx, p.cy, "#e53935", 8)
        if self.lives <= 0:
            self.game.sound.play("lose")
            self.show_overlay("lost")
            return
        self.game.sound.play("hurt")
        p.invuln, p.hurt = 1.6, 0.5
        p.vy = -330
        p.vx = 330 if p.cx > source_x else -330

    def kill_player(self):
        p = self.player
        self.lives -= 1
        self.deaths += 1
        self.burst(p.cx, min(p.cy, H - 20), "#e53935", 16)
        if self.lives <= 0:
            self.game.sound.play("lose")
            self.show_overlay("lost")
        else:
            self.game.sound.play("death")
            self.state, self.state_timer = "dying", 0.9

    def win(self):
        self.score += self.lives * 100 + max(0, int(240 - self.time)) * 2
        self.game.save.record(self.level_index, self.score, len(LEVELS))
        self.game.sound.play("win")
        self.show_overlay("won")

    def say(self, text):
        self.toast, self.toast_t = text, 2.0

    def burst(self, x, y, color, n):
        for _ in range(n):
            a = random.uniform(0, math.tau)
            sp = random.uniform(60, 260)
            self.particles.append([x, y, math.cos(a) * sp, math.sin(a) * sp - 80,
                                   random.uniform(0.4, 0.9), color, random.uniform(3, 6)])

    def _update_particles(self, dt):
        for q in self.particles:
            q[0] += q[2] * dt
            q[1] += q[3] * dt
            q[3] += 700 * dt
            q[4] -= dt
        self.particles = [q for q in self.particles if q[4] > 0]

    # ---------- малювання ----------
    def draw(self, c):
        lv, cam = self.level, self.cam_x
        th = lv.theme
        self.draw_background(c)
        assets = self.game.assets
        for x, kind in lv.deco_small:
            img = assets.get("deco_%s_%s" % (th["name"], kind))
            if img and -60 < x - cam < W + 60:
                c.create_image(x - cam, 12 * TILE + 2, image=img, anchor="s")
        for x, h in lv.deco:
            if -80 < x - cam < W + 80:
                draw_tree(c, th, x - cam, 12 * TILE, "m", None, 0.0, False, int(x // TILE) % 2)
        self.draw_tiles(c)
        for cp in lv.checkpoints:
            cp.draw(c, cam, self.t)
        if lv.exit:
            lv.exit.draw(c, cam, self.t)
        for it in self.items:
            it.draw(c, cam, self.t)
        for tr in self.trees:
            tr.draw(c, cam, th, self.t)
        if self.state != "dying":
            self.player.draw(c, cam)
            p = self.player
            if p.axe_cd > 0:
                c.create_rectangle(p.cx - cam - 14, p.y - 12, p.cx - cam - 14 + 28 * (1 - p.axe_cd / 0.45),
                                   p.y - 9, fill="#cfd8dc", outline="")
        for a in self.axes:
            a.draw(c, cam)
        for q in self.particles:
            c.create_oval(q[0] - cam - q[6] / 2, q[1] - q[6] / 2, q[0] - cam + q[6] / 2, q[1] + q[6] / 2,
                          fill=q[5], outline="")
        self.draw_hud(c)
        if self.state in ("paused", "won", "lost"):
            self.draw_overlay(c)

    def draw_background(self, c):
        th, cam = self.level.theme, self.cam_x
        assets = self.game.assets
        name = th["name"]
        sky = assets.get("sky_" + name)
        if sky:                                   # картинки: небо + 3 шари паралакса
            c.create_image(0, 0, image=sky, anchor="nw")
            for layer in ("far", "mid", "near"):
                img = assets.get("%s_%s" % (layer, name))
                if img:
                    off = -int((cam * LAYER_SPEED[layer]) % W)
                    y0 = LAYER_Y0[layer]
                    c.create_image(off, y0, image=img, anchor="nw")
                    c.create_image(off + W, y0, image=img, anchor="nw")
        else:                                     # запасний варіант: фігурами
            self.draw_background_shapes(c)
        extra = th["extra"]
        if extra == "snow":
            for i in range(60):
                x = (i * 131 + self.t * 25 * (1 + i % 3)) % W
                y = (i * 89 + self.t * 55 * (1 + i % 3)) % H
                c.create_oval(x, y, x + 3, y + 3, fill="white", outline="")
        elif extra == "embers":
            for i in range(40):
                x = (i * 157 + math.sin(self.t + i) * 20) % W
                y = H - ((i * 71 + self.t * 40 * (1 + i % 3)) % H)
                c.create_oval(x, y, x + 3, y + 3, fill="#ffb03a", outline="")

    def draw_background_shapes(self, c):
        th, cam = self.level.theme, self.cam_x
        draw_gradient(c, th["sky_top"], th["sky_bot"])
        if th["extra"] == "stars":
            for i in range(50):
                sx, sy = (i * 173) % W, (i * 61) % 280
                c.create_oval(sx, sy, sx + 2, sy + 2, fill="white", outline="")
            c.create_oval(790, 50, 850, 110, fill="#f4f1d0", outline="")
        for f, spacing, col, hmin, base_off in ((0.25, 170, th["bg1"], 150, 90), (0.5, 130, th["bg2"], 110, 60)):
            k0 = int(cam * f // spacing)
            for k in range(k0 - 1, k0 + W // spacing + 3):
                x = k * spacing - cam * f
                hh = hmin + (k * 7919) % 50
                base = H - base_off
                c.create_polygon(x - 38, base + 80, x + 38, base + 80, x, base - hh, fill=col, outline="")

    def draw_tiles(self, c):
        lv, cam, th = self.level, self.cam_x, self.level.theme
        assets, name = self.game.assets, th["name"]
        ci = int(cam)
        c0 = max(0, int(cam // TILE) - 1)
        c1 = min(lv.cols, c0 + W // TILE + 3)
        plank = assets.get("plank")
        dark = shade(th["ground"], 0.78)
        light = shade(th["ground"], 1.18)
        for r in range(8, 14):
            for col in range(c0, c1):
                ch = lv.tile(col, r)
                x, y = col * TILE - ci, r * TILE
                if ch == "#":
                    top = lv.tile(col, r - 1) != "#"
                    v = (col * 7 + r * 3) % 2
                    img = assets.get("tile_%s_%s_%d" % (name, "top" if top else "dirt", v))
                    if img:
                        c.create_image(x, y, image=img, anchor="nw")
                        continue
                    fill = th["ground"] if (r + col) % 2 == 0 else shade(th["ground"], 0.94)
                    c.create_rectangle(x, y, x + TILE + 1, y + TILE, fill=fill, outline="")
                    for k in range(3):
                        sx = x + 6 + ((col * 13 + r * 7 + k * 17) % 28)
                        sy = y + 14 + ((col * 5 + r * 11 + k * 9) % 22)
                        c.create_oval(sx, sy, sx + 5, sy + 3, fill=dark if k % 2 else light, outline="")
                    if top:
                        c.create_rectangle(x, y, x + TILE + 1, y + 10, fill=th["grass"], outline="")
                        c.create_rectangle(x, y + 8, x + TILE + 1, y + 12, fill=shade(th["grass"], 0.75), outline="")
                elif ch == "=":
                    if plank:
                        c.create_image(x, y, image=plank, anchor="nw")
                    else:
                        c.create_rectangle(x, y, x + TILE, y + 18, fill="#9a6a35", outline="#4a2f14", width=2)
                elif ch == "^":
                    for k in range(3):
                        xx = x + 3 + k * 12
                        c.create_polygon(xx, y + 40, xx + 12, y + 40, xx + 6, y + 16,
                                         fill="#cfd8dc", outline="#37474f", width=2)
                        c.create_line(xx + 6, y + 18, xx + 3, y + 38, fill="#ffffff")

    def draw_hud(self, c):
        for i in range(self.lives):
            draw_heart(c, 26 + i * 32, 26, 10)
        draw_coin_px(c, 26, 62, 2)
        shadow_text(c, 44, 62, f"{self.coins_got}/{self.level.total_coins}", 15, "#ffffff", "w")
        shadow_text(c, 16, 90, f"Очки: {self.score}", 15, "#ffe9a0", "w")
        shadow_text(c, W / 2, 20, f"{self.level_index + 1}. {self.level.name}", 16)
        shadow_text(c, W - 14, 20, f"Час: {int(self.time)}", 14, "#ffffff", "e")
        shadow_text(c, W - 14, 44, f"Смертей: {self.deaths}", 13, "#ffb0b0", "e")
        if self.toast_t > 0:
            shadow_text(c, W / 2, 74, self.toast, 20, "#9cffb0")
        if self.time < 7 and self.state == "play":
            shadow_text(c, W / 2, H - 44, "A/D або стрілки - рух   W/Пробіл - стрибок", 13, "#ffffff")
            shadow_text(c, W / 2, H - 22, "ЛКМ - кинути сокиру   Esc - пауза", 13, "#ffffff")

    def draw_overlay(self, c):
        x0, y0, x1, y1 = self.panel
        panel_box(c, x0, y0, x1, y1)
        shadow_text(c, W / 2, y0 + 44, self.overlay_title, 26, self.overlay_color)
        y = y0 + 30 + 28 + 26 + 12
        for label, value in self.overlay_rows:
            lw = pixel_font.text_size(label, 3)[0]
            vw = pixel_font.text_size(str(value), 3)[0]
            lx, rx = x0 + 40, x1 - 40
            pixel_font.draw_text(c, lx, y + 10, label, 3, "#cfe8c8", "w")
            pixel_font.draw_text(c, rx, y + 10, str(value), 3, "#ffffff", "e")
            for dx in range(int(lx + lw + 12), int(rx - vw - 10), 9):       # крапки-«лідери»
                c.create_rectangle(dx, y + 17, dx + 3, y + 20, fill="#4a6a54", outline="")
            y += 30
        for b in self.overlay_buttons:
            b.draw(c, self.game.mouse)
