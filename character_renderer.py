"""Піксельний персонаж. Спрайт малюється в маленьку сітку пікселів (29x34),
перетворюється на PhotoImage і збільшується без згладжування (zoom) — виходить справжній піксель-арт."""
from collections import OrderedDict

from appearance import FACES, OUTFITS, HATS, SKINS, OUTFIT_COLORS, HAT_COLORS, HAIRS, GLASSES, EXTRAS
from utils import shade
from pixel_character import draw_pixel_character

STYLE = "pixel"        # "pixel" — піксель-арт, "vector" — стара версія фігурами

CW, CH = 29, 36            # розмір сітки спрайта
OY = 2                     # запас зверху для капелюхів
INK = "#1b1b24"            # колір контуру
BOOT, PANTS = "#6b4a2b", "#3a4252"


# ------------------------------------------------------------------ маленька «піксельна» графіка
class Grid:
    def __init__(self):
        self.px = {}

    def set(self, x, y, color):
        y += OY
        if 0 <= x < CW and 0 <= y < CH:
            self.px[(x, y)] = color


def rect(x0, y0, x1, y1):
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)}


def ellipse(x0, y0, x1, y1):
    cx, cy = x0 + (x1 - x0 + 1) / 2, y0 + (y1 - y0 + 1) / 2
    rx, ry = (x1 - x0 + 1) / 2, (y1 - y0 + 1) / 2
    return {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}


def line(x0, y0, x1, y1):
    pts, dx, dy = set(), abs(x1 - x0), abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx - dy
    while True:
        pts.add((x0, y0))
        if (x0, y0) == (x1, y1):
            return pts
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy


def shift(mask, dx=0, dy=0):
    return {(x + dx, y + dy) for x, y in mask}


def part(g, mask, color, outline=True, bevel=True):
    """Заливає форму кольором, додає світлу/темну кромку (об'єм) і темний контур."""
    if outline:
        for x, y in mask:
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if (nx, ny) not in mask:
                    g.set(nx, ny, INK)
    for x, y in mask:
        col = color
        if bevel:
            if (x + 1, y) not in mask or (x, y + 1) not in mask:
                col = shade(color, 0.72)
            elif (x - 1, y) not in mask or (x, y - 1) not in mask:
                col = shade(color, 1.22)
        g.set(x, y, col)


def dots(g, pts, color):
    for x, y in pts:
        g.set(x, y, color)


# ------------------------------------------------------------------ збирання персонажа
def build_grid(ap, facing, face=None, pose="idle", frame=0):
    g = Grid()
    skin, oc, hc, hair = SKINS[ap.skin], OUTFIT_COLORS[ap.outfit_color], HAT_COLORS[ap.hat_color], HAIRS[ap.hair]
    outfit, hat = OUTFITS[ap.outfit][0], HATS[ap.hat][0]
    glasses, extra = GLASSES[ap.glasses][0], EXTRAS[ap.extra][0]
    face = face or FACES[ap.face][0]

    # анімація
    by = 1 if (pose == "walk" and frame in (1, 2)) else 0          # тіло трохи підстрибує
    arm_l = arm_r = 0
    leg_l = leg_r = (0, 0)                                          # (підйом, зсув вперед)
    if pose == "walk" and frame == 1:
        leg_l, arm_l, arm_r = (2, 1), 1, -1
    elif pose == "walk" and frame == 2:
        leg_r, arm_l, arm_r = (2, 1), -1, 1
    elif pose == "air":
        leg_l, leg_r, arm_l, arm_r, by = (2, 1), (1, -1), -2, -2, 0

    # --- рюкзак і плащ (ззаду)
    if extra in ("backpack", "both"):
        part(g, rect(4, 19 + by, 8, 27 + by), "#7a4a22")
        dots(g, [(5, 21 + by), (6, 21 + by), (7, 21 + by)], "#b07a3a")
    if outfit == "cape":
        part(g, rect(5, 19 + by, 10, 28) | rect(4, 26, 10, 30), shade(oc, 0.8))

    # --- ноги й черевики
    for (lift, fw), x0 in ((leg_l, 10), (leg_r, 15)):
        part(g, rect(x0 + fw, 26, x0 + 3 + fw, 30 - lift), PANTS)
        part(g, rect(x0 + fw, 31 - lift, x0 + 3 + fw, 32 - lift), BOOT)
        dots(g, [(x0 + fw + 1, 31 - lift), (x0 + fw + 2, 31 - lift)], "#e6d3b0")

    # --- капюшон (за головою)
    if outfit in ("hoodie", "lumberjack"):
        part(g, ellipse(8, 17 + by, 20, 22 + by), shade(oc, 0.75))

    # --- тулуб
    body = "#9aa3ad" if outfit == "armor" else (shade(oc, 1.1) if outfit == "cape" else oc)
    part(g, rect(10, 19 + by, 18, 25 + by), body)
    if outfit == "tshirt":
        dots(g, [(13, 19 + by), (14, 19 + by), (15, 19 + by)], skin)
    elif outfit == "hoodie":
        part(g, rect(12, 23 + by, 16, 24 + by), shade(oc, 1.2), outline=False, bevel=False)
        dots(g, [(13, 20 + by), (13, 21 + by), (15, 20 + by), (15, 21 + by)], "#f4f4f4")
    elif outfit == "stripes":
        for yy in (20, 22, 24):
            dots(g, [(x, yy + by) for x in range(11, 18)], "#ffffff")
    elif outfit == "armor":
        dots(g, [(x, 24 + by) for x in range(11, 18)], oc)
        dots(g, [(13, 21 + by), (14, 21 + by), (15, 21 + by), (14, 22 + by)], oc)
    elif outfit == "cape":
        dots(g, [(14, 19 + by), (15, 19 + by)], "#ffd54a")
    elif outfit == "lumberjack":
        vest, vd = "#8a5a2c", "#5e3a18"
        part(g, rect(11, 19 + by, 12, 25 + by), vest, outline=False)
        part(g, rect(16, 19 + by, 17, 25 + by), vest, outline=False)
        dots(g, [(11, 23 + by), (12, 23 + by), (16, 23 + by), (17, 23 + by)], vd)
        dots(g, [(13, 20 + by), (13, 21 + by), (15, 20 + by), (15, 21 + by)], "#f4f4f4")
        if extra in ("backpack", "both"):
            dots(g, [(11, 20 + by), (11, 21 + by)], "#3a2410")

    # --- руки
    sleeve = skin if outfit == "tshirt" else ("#9aa3ad" if outfit == "armor" else oc)
    for x0, ay in ((8, arm_l), (19, arm_r)):
        part(g, rect(x0, 19 + by + ay, x0 + 1, 23 + by + ay), sleeve)
        part(g, rect(x0, 24 + by + ay, x0 + 1, 25 + by + ay), skin)
        if outfit == "tshirt":
            dots(g, [(x0, 19 + by + ay), (x0 + 1, 19 + by + ay), (x0, 20 + by + ay), (x0 + 1, 20 + by + ay)], oc)
        if outfit == "armor":
            dots(g, [(x0, 19 + by + ay), (x0 + 1, 19 + by + ay)], oc)

    # --- сокира
    if extra in ("axe", "both"):
        ay = arm_r
        part(g, line(21, 24 + by + ay, 24, 20 + by + ay), "#7a4a22", bevel=False)
        blade = rect(24, 15 + by + ay, 27, 19 + by + ay) - {(24, 15 + by + ay), (24, 19 + by + ay)}
        part(g, blade, "#ff5fa2")
        dots(g, [(27, 16 + by + ay), (27, 17 + by + ay), (27, 18 + by + ay)], "#ffd0e6")

    # --- голова (13x12, виступає за плечі — «чібі»)
    part(g, rect(7, 12 + by, 21, 14 + by) & {(x, y) for x in (7, 21) for y in range(12 + by, 15 + by)}, skin)
    head = ellipse(8, 7 + by, 20, 18 + by)
    part(g, head, skin)
    # волосся
    part(g, {p for p in head if p[1] <= 9 + by}, hair, outline=False, bevel=False)
    part(g, {p for p in head if p[1] in range(10 + by, 14 + by) and (p[0] <= 9 or p[0] >= 19)},
         hair, outline=False, bevel=False)
    part(g, rect(15, 6 + by, 19, 7 + by), hair)

    # --- обличчя (дивиться вправо)
    wl, wr = 11, 16
    ey = 13 + by
    pup = "#1b1b24"
    if face == "cool" or glasses == "shades":
        dots(g, [(x, y) for x in range(wl - 1, wr + 3) for y in (ey, ey + 1)], "#15151c")
        dots(g, [(wl, ey), (wr, ey)], "#8fd1ff")
    else:
        for ex in (wl, wr):
            if face == "wink" and ex == wl:
                dots(g, [(ex, ey + 1), (ex + 1, ey + 1)], pup)
                continue
            if face == "surprised":
                dots(g, [(ex + i, ey - 1 + j) for i in (0, 1) for j in (0, 1, 2)], "#ffffff")
                dots(g, [(ex + 1, ey), (ex + 1, ey + 1)], pup)
            elif glasses == "round":
                dots(g, [(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)], "#ffffff")
                dots(g, [(ex + 1, ey + 1)], pup)
            else:
                dots(g, [(ex, ey), (ex + 1, ey), (ex, ey + 1), (ex + 1, ey + 1)], "#ffffff")
                dots(g, [(ex + 1, ey), (ex + 1, ey + 1)], pup)
        if glasses == "round":
            for ex in (wl, wr):
                ring = rect(ex - 1, ey - 1, ex + 2, ey + 2) - rect(ex, ey, ex + 1, ey + 1)
                dots(g, ring, "#4a3a2a")
            dots(g, [(wl + 2, ey)], "#4a3a2a")
        if face == "angry":
            dots(g, [(wl - 1, ey - 3), (wl, ey - 3), (wl + 1, ey - 2), (wr, ey - 2), (wr + 1, ey - 3), (wr + 2, ey - 3)], INK)
        elif face == "sad":
            dots(g, [(wl - 1, ey - 2), (wl, ey - 3), (wl + 1, ey - 3), (wr, ey - 3), (wr + 1, ey - 3), (wr + 2, ey - 2)], INK)
            dots(g, [(wl - 1, ey + 2), (wl - 1, ey + 3)], "#6ec6ff")
        elif glasses != "round":
            br = shade(hair, 0.8)
            dots(g, [(wl, ey - 2), (wl + 1, ey - 2), (wr, ey - 2), (wr + 1, ey - 2)], br)
    my = 16 + by
    if face in ("happy", "wink"):
        dots(g, [(13, my), (17, my)], INK)
        dots(g, [(14, my), (15, my), (16, my)], "#ffffff")
        dots(g, [(14, my + 1), (15, my + 1), (16, my + 1)], INK)
        dots(g, [(10, my - 1), (19, my - 1)], "#ff9a9a")
    elif face in ("angry", "sad"):
        dots(g, [(13, my + 1), (14, my), (15, my), (16, my), (17, my + 1)], INK)
    elif face == "surprised":
        dots(g, [(14, my), (15, my), (14, my + 1), (15, my + 1)], "#8a2a2a")
    elif face == "cool":
        dots(g, [(14, my + 1), (15, my + 1), (16, my + 1), (17, my)], INK)
    dots(g, [(14, 15 + by)], shade(skin, 0.75))                       # ніс

    # --- головні убори (верх голови = рядок 7)
    hb = by
    if hat == "cap" or hat == "captree":
        part(g, ellipse(7, 2 + hb, 21, 8 + hb), hc)
        part(g, rect(15, 7 + hb, 24, 8 + hb), "#2a4a6a" if hat == "captree" else shade(hc, 0.8))
        if hat == "captree":
            dots(g, [(14, 3 + hb), (13, 4 + hb), (14, 4 + hb), (15, 4 + hb), (14, 5 + hb)], "#2e9a3a")
    elif hat == "beanie":
        part(g, ellipse(7, 1 + hb, 21, 8 + hb), hc)
        part(g, rect(7, 6 + hb, 21, 7 + hb), shade(hc, 0.75), outline=False)
        part(g, ellipse(13, -2 + hb, 16, 1 + hb), "#ffffff")
    elif hat == "wizard":
        rows = {0: (14, 15), 1: (13, 16), 2: (13, 17), 3: (12, 17), 4: (12, 18), 5: (11, 19), 6: (10, 20), 7: (10, 21)}
        part(g, {(x, y - 2 + hb) for y, (a_, b_) in rows.items() for x in range(a_, b_ + 1)}, hc)
        part(g, rect(5, 6 + hb, 23, 7 + hb), shade(hc, 0.75))
        dots(g, [(15, 1 + hb), (13, 3 + hb), (17, 3 + hb)], "#ffe066")
    elif hat == "helmet":
        part(g, ellipse(7, 1 + hb, 21, 8 + hb), hc)
        part(g, rect(7, 6 + hb, 21, 7 + hb), shade(hc, 0.75), outline=False)
        part(g, rect(14, 7 + hb, 15, 11 + hb), shade(hc, 0.75))
        part(g, rect(14, -2 + hb, 15, 0 + hb), "#d94a4a")
    elif hat == "crown":
        part(g, rect(9, 4 + hb, 19, 7 + hb) | {(9, 3 + hb), (12, 3 + hb), (14, 2 + hb), (16, 3 + hb), (19, 3 + hb)}, hc)
        dots(g, [(14, 5 + hb)], "#e53935")
        dots(g, [(11, 5 + hb), (17, 5 + hb)], "#3d7be0")
    elif hat == "mushroom":
        part(g, rect(13, 3 + hb, 15, 7 + hb), "#f4ead2")
        part(g, ellipse(6, -2 + hb, 22, 4 + hb), hc)
        dots(g, [(10, 1 + hb), (11, 1 + hb), (15, 0 + hb), (16, 0 + hb), (18, 2 + hb)], "#ffffff")
    return g


# ------------------------------------------------------------------ у PhotoImage + кеш
_cache = OrderedDict()


def _photo(g, zoom):
    import tkinter as tk
    img = tk.PhotoImage(width=CW, height=CH)
    for (x, y), col in g.px.items():
        img.put(col, to=(x, y))
    return img.zoom(zoom, zoom) if zoom > 1 else img


class CharacterRenderer:
    """Малює піксельного персонажа. (x, y) — центр ніг на землі. scale=1 — розмір у грі."""

    @staticmethod
    def draw(c, ap, x, y, scale=1.0, facing=1, face=None, phase=0.0, pose=None, moving=False):
        zoom = max(1, round(scale * 1.6))
        if pose is None:
            pose = "walk" if moving else "idle"
        frame = (0, 1, 0, 2)[int(phase / 1.9) % 4] if pose == "walk" else 0
        face_id = face or FACES[ap.face][0]
        key = (tuple(ap.to_dict().values()), facing, face_id, pose, frame, zoom)
        img = _cache.get(key)
        if img is None:
            g = build_grid(ap, 1, face_id, pose, frame)
            if facing < 0:                               # дзеркало
                g.px = {(CW - 1 - px, py): col for (px, py), col in g.px.items()}
            img = _photo(g, zoom)
            _cache[key] = img
            while len(_cache) > 300:
                _cache.popitem(last=False)
        c.create_image(x, y + zoom, image=img, anchor="s")

    @staticmethod
    def draw(c, ap, x, y, scale=1.0, facing=1, face=None, phase=0.0, pose="idle"):
        if STYLE == "pixel":
            draw_pixel_character(c, ap, x, y, scale, facing, face, pose)
        else:
            CharacterRenderer.draw_vector(c, ap, x, y, scale, facing, face, phase)
