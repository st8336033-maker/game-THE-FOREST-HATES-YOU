"""Вороже (і підступне) дерево: малювання та всі типи пасток."""
import math
from settings import TILE, H, GRAVITY
from utils import overlap


def draw_tree_art(c, cx, base, h, trunk, leaf, leaf2, face=None, sway=0.0):
    """Малює дерево. face=None — звичайне дерево, інакше обличчя з очима.
    face = {"look": (lx, ly), "mood": "angry"|"tired"|"surprised"}"""
    tw = h * 0.28
    c.create_rectangle(cx - tw / 2, base - h * 0.58, cx + tw / 2, base, fill=trunk, outline="")
    r = h * 0.30
    topy = base - h * 0.68
    c.create_oval(cx - r * 1.4 + sway, topy - r * 0.55, cx + r * 1.4 + sway, topy + r * 0.95,
                  fill=leaf2, outline="")
    c.create_oval(cx - r * 1.0 + sway, topy - r * 1.25, cx + r * 1.0 + sway, topy + r * 0.35,
                  fill=leaf, outline="")
    if face:
        draw_tree_face(c, cx, base, h, face, sway)


def draw_tree_face(c, cx, base, h, face, sway=0.0):
    """Очі, брови та рот на дереві (малюється і поверх спрайта)."""
    er = max(2.5, h * 0.075)
    ey = base - h * 0.50
    lx, ly = face.get("look", (0, 0))
    mood = face.get("mood", "angry")
    for sgn in (-1, 1):
        ex = cx + sgn * er * 1.6 + sway
        if mood == "tired":
            c.create_line(ex - er, ey, ex + er, ey, fill="#111", width=2)
            continue
        c.create_oval(ex - er, ey - er, ex + er, ey + er, fill="white", outline="#111")
        px, py = ex + lx * er * 0.45, ey + ly * er * 0.45
        pr = er * (0.35 if mood == "surprised" else 0.5)
        c.create_oval(px - pr, py - pr, px + pr, py + pr, fill="#b00000" if mood == "angry" else "#111",
                      outline="")
        if mood == "angry":
            c.create_line(ex - sgn * er * 1.1, ey - er * 1.5, ex + sgn * er * 1.0, ey - er * 0.6,
                          fill="#111", width=max(2, er * 0.45))
    my = ey + er * 2.6
    if mood == "tired":
        c.create_line(cx - er, my, cx + er, my, fill="#111", width=2)
    else:
        n, wd = 7, er * 2.2
        pts = []
        for i in range(n):
            pts += [cx + sway - wd + i * (2 * wd / (n - 1)), my + (er * 0.5 if i % 2 else -er * 0.3)]
        c.create_line(pts, fill="#111", width=max(2, er * 0.4))


SPRITE_H = {"s": 54, "m": 108, "l": 150}


def draw_tree(c, theme, cx, base, size, face=None, sway=0.0, flash=False, variant=0):
    """Малює дерево-спрайт (PNG) або, якщо картинки немає, фігурами."""
    from assets import get_instance
    inst = get_instance()
    img = None
    if inst and not flash:
        img = inst.get("tree_%s_%s_%d" % (theme.get("name", ""), size, variant if size == "m" else 0))
    h = SPRITE_H[size]
    if img is None:
        leaf = "#ffffff" if flash else theme["leaf"]
        draw_tree_art(c, cx, base, h if size != "m" else 92, theme["trunk"], leaf, theme["leaf2"], face, sway)
        return
    c.create_image(cx + sway, base, image=img, anchor="s")
    if face:
        draw_tree_face(c, cx, base, h, face, sway)


class Tree:
    """Базовий клас для всіх дерев-ворогів/пасток."""
    killable = False
    stompable = False

    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.alive = True

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def rect(self):
        return (self.x, self.y, self.w, self.h)

    def hit_rect(self):
        """Прямокутник, що шкодить гравцю (або None)."""
        return None

    def can_be_hit(self):
        return self.killable and self.alive

    def hit(self, dmg=1):
        return False

    def update(self, dt, level, player, mult):
        pass

    def draw(self, c, cam, theme, t):
        pass

    def visible(self, cam, width=960, margin=120):
        return -margin < self.x - cam < width + margin


class WalkingTree(Tree):
    """Дерево, що ходить туди-сюди. Б'ється сокирою або стрибком зверху."""
    killable = True
    stompable = True

    def __init__(self, col, row, mult=1.0):
        super().__init__(col * TILE + (TILE - 36) / 2, (row + 1) * TILE - 54, 36, 54)
        self.dir = -1
        self.vy = 0.0
        self.hp = 2
        self.speed = 70 * mult
        self.phase = 0.0
        self.flash = 0.0
        self.home = self.x
        self.range = TILE * 4

    def hit_rect(self):
        return self.rect() if self.alive else None

    def hit(self, dmg=1):
        self.hp -= dmg
        self.flash = 0.2
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(self, dt, level, player, mult):
        self.flash = max(0.0, self.flash - dt)
        self.vy = min(self.vy + GRAVITY * dt, 900)
        hit_x, landed, bonk = level.move(self, self.dir * self.speed * dt, self.vy * dt)
        if landed or bonk:
            self.vy = 0.0
        if hit_x or (landed and not level.ground_ahead(self, self.dir)):
            self.dir *= -1
        if abs(self.x - self.home) > self.range:
            self.dir = -1 if self.x > self.home else 1
        self.phase += dt * 9
        if self.y > H + 100:
            self.alive = False

    def draw(self, c, cam, theme, t):
        if not self.visible(cam):
            return
        cx = self.cx - cam
        base = self.y + self.h
        leg = math.sin(self.phase) * 4
        c.create_rectangle(cx - 11 + leg, base - 6, cx - 3 + leg, base, fill=theme["trunk"], outline="")
        c.create_rectangle(cx + 3 - leg, base - 6, cx + 11 - leg, base, fill=theme["trunk"], outline="")
        draw_tree(c, theme, cx, base - 4, "s", {"look": (self.dir, 0), "mood": "angry"},
                  flash=self.flash > 0)


class AmbushTree(Tree):
    """Виглядає як звичайне дерево, але коли підходиш — прокидається і женеться."""
    killable = True
    stompable = True

    def __init__(self, col, row, mult=1.0):
        super().__init__(col * TILE + 3, (row + 1) * TILE - 80, 34, 80)
        self.state = "idle"
        self.timer = 0.0
        self.cool = 0.0
        self.alert = 0.0
        self.vy = 0.0
        self.hp = 2
        self.dir = 1
        self.speed = 235 * mult
        self.flash = 0.0

    def awake(self):
        return self.state == "awake" and self.alert <= 0

    def hit_rect(self):
        return self.rect() if self.alive and self.awake() else None

    def can_be_hit(self):
        return self.alive and self.state == "awake"

    def hit(self, dmg=1):
        self.hp -= dmg
        self.flash = 0.2
        if self.hp <= 0:
            self.alive = False
            return True
        return False

    def update(self, dt, level, player, mult):
        self.flash = max(0.0, self.flash - dt)
        dx = player.cx - self.cx
        move = 0.0
        if self.state == "idle":
            self.cool -= dt
            if self.cool <= 0 and abs(dx) < 175 and abs(player.cy - self.cy) < 90:
                self.state, self.timer, self.alert = "awake", 3.4, 0.4
        elif self.state == "awake":
            self.timer -= dt
            if self.alert > 0:
                self.alert -= dt
            else:
                self.dir = 1 if dx > 0 else -1
                if level.ground_ahead(self, self.dir):
                    move = self.dir * self.speed * dt
            if self.timer <= 0:
                self.state, self.timer = "tired", 1.3
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.cool = "idle", 2.5
        self.vy = min(self.vy + GRAVITY * dt, 900)
        _, landed, bonk = level.move(self, move, self.vy * dt)
        if landed or bonk:
            self.vy = 0.0
        if self.y > H + 100:
            self.alive = False

    def draw(self, c, cam, theme, t):
        if not self.visible(cam):
            return
        cx, base = self.cx - cam, self.y + self.h
        face, sway = None, 0.0
        if self.state == "awake":
            face = {"look": (self.dir, 0), "mood": "angry"}
            if self.alert > 0:
                sway = math.sin(t * 60) * 3
                face["mood"] = "surprised"
        elif self.state == "tired":
            face = {"look": (0, 0), "mood": "tired"}
        draw_tree(c, theme, cx, base, "m", face, sway, self.flash > 0, 0)


class BranchTrap(Tree):
    """Дерево, з якого падає гілка просто на тебе, коли проходиш поруч."""

    def __init__(self, col, row, mult=1.0):
        super().__init__(col * TILE + 5, (row + 1) * TILE - 150, 30, 150)
        self.state = "idle"
        self.timer = 0.0
        self.bx = self.by = self.bvy = 0.0

    def hit_rect(self):
        if self.state == "drop":
            return (self.bx - 25, self.by, 50, 14)
        return None

    def update(self, dt, level, player, mult):
        if self.state == "idle":
            if abs(player.cx - self.cx) < 80 and abs(player.y + player.h - (self.y + self.h)) < 150:
                self.state, self.timer = "warn", 0.85
                self.bx = player.cx + player.vx * 0.55
                self.by = self.y + 8
        elif self.state == "warn":
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.bvy = "drop", 0.0
        elif self.state == "drop":
            self.bvy += GRAVITY * 0.8 * dt
            self.by += self.bvy * dt
            if (level.solid_at(self.bx - 20, self.by + 16) or level.solid_at(self.bx + 20, self.by + 16)
                    or self.by > H):
                self.state, self.timer = "cool", 1.8
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.state = "idle"

    def draw(self, c, cam, theme, t):
        if not self.visible(cam, margin=200):
            return
        cx, base = self.cx - cam, self.y + self.h
        face, sway = None, 0.0
        if self.state in ("warn", "drop"):
            face = {"look": (0, 1), "mood": "angry"}
            sway = math.sin(t * 50) * 2.5 if self.state == "warn" else 0
        draw_tree(c, theme, cx, base, "l", face, sway)
        if self.state in ("warn", "drop"):
            bx = self.bx - cam + (math.sin(t * 50) * 2 if self.state == "warn" else 0)
            c.create_rectangle(bx - 25, self.by, bx + 25, self.by + 14, fill=theme["trunk"], outline="#2b1a0c", width=2)
            c.create_oval(bx - 30, self.by - 8, bx - 8, self.by + 10, fill=theme["leaf"], outline="")
            c.create_oval(bx + 6, self.by - 8, bx + 30, self.by + 10, fill=theme["leaf2"], outline="")


class RootTrap(Tree):
    """Приховані корені: вилазять із землі, коли підходиш."""

    def __init__(self, col, row, mult=1.0):
        super().__init__(col * TILE + 8, (row + 1) * TILE - 44, 24, 44)
        self.state = "hidden"
        self.timer = 0.0

    def hit_rect(self):
        return self.rect() if self.state == "up" else None

    def update(self, dt, level, player, mult):
        if self.state == "hidden":
            if abs(player.cx - self.cx) < 75 and abs(player.y + player.h - (self.y + self.h)) < 60:
                self.state, self.timer = "warn", 0.3
        elif self.state == "warn":
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.timer = "up", 0.9
        elif self.state == "up":
            self.timer -= dt
            if self.timer <= 0:
                self.state, self.timer = "cool", 1.3
        else:
            self.timer -= dt
            if self.timer <= 0:
                self.state = "hidden"

    def draw(self, c, cam, theme, t):
        if not self.visible(cam):
            return
        cx, base = self.cx - cam, self.y + self.h
        if self.state in ("hidden", "cool", "warn"):
            shake = math.sin(t * 70) * 2 if self.state == "warn" else 0
            c.create_oval(cx - 14 + shake, base - 7, cx + 14 + shake, base + 3, fill=theme["ground"], outline="")
            c.create_oval(cx - 4 + shake, base - 5, cx + 4 + shake, base - 1, fill="#2b1a0c", outline="")
        else:
            for dx, hh in ((-9, 32), (0, 44), (9, 30)):
                c.create_polygon(cx + dx - 6, base, cx + dx + 6, base, cx + dx + 1, base - hh,
                                 fill="#5a3a1a", outline="#2b1a0c", width=2)
                c.create_oval(cx + dx - 2, base - hh - 1, cx + dx + 4, base - hh + 5, fill="#c62828", outline="")
