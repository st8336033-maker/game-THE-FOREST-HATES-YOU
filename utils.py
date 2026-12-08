"""Допоміжні функції: колізії, кольори, малювання."""
from settings import W, H, FONT


def overlap(a, b):
    """Перетин двох прямокутників (x, y, w, h)."""
    return (a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and
            a[1] < b[1] + b[3] and a[1] + a[3] > b[1])


def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_to_hex(rgb):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in rgb)


def shade(color, f):
    """f<1 — темніше, f>1 — світліше."""
    r, g, b = hex_to_rgb(color)
    if f <= 1:
        return rgb_to_hex((r * f, g * f, b * f))
    t = f - 1
    return rgb_to_hex((r + (255 - r) * t, g + (255 - g) * t, b + (255 - b) * t))


def lerp_color(a, b, t):
    ra, ga, ba = hex_to_rgb(a)
    rb, gb, bb = hex_to_rgb(b)
    return rgb_to_hex((ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t))


def draw_gradient(c, top, bottom, steps=16):
    bh = H / steps
    for i in range(steps):
        col = lerp_color(top, bottom, i / (steps - 1))
        c.create_rectangle(0, i * bh, W, i * bh + bh + 1, fill=col, outline="")


def draw_heart(c, x, y, size, color="#e53935"):
    """Піксельне серце. size ~ 10 -> маленьке (HUD/гра)."""
    import pixel_font
    pixel_font.draw_heart_px(c, x, y, max(2, round(size / 3.3)), color)


def shadow_text(c, x, y, text, size=18, color="white", anchor="center", bold=True):
    """Піксельний текст з темною обводкою. size — «звичайний» розмір шрифту, його
    перераховуємо в масштаб піксельного шрифту (11-16 -> 2, 18-22 -> 3, 24-28 -> 4 ...)."""
    import pixel_font
    scale = max(1, min(8, int(round(size / 6.5))))
    pixel_font.draw_text(c, x, y, text, scale, color, anchor)


def bevel_box(c, x0, y0, x1, y1, fill, light=None, dark=None, border="#0b0f0b", cut=3, bw=3):
    """Піксельна рамка з фаскою і зрізаними кутами (кнопки, панелі)."""
    light = light or shade(fill, 1.35)
    dark = dark or shade(fill, 0.6)
    pts = [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut),
           (x1 - cut, y1), (x0 + cut, y1), (x0, y1 - cut), (x0, y0 + cut)]
    c.create_polygon([v for p in pts for v in p], fill=border, outline="")
    ix0, iy0, ix1, iy1 = x0 + bw, y0 + bw, x1 - bw, y1 - bw
    c.create_rectangle(ix0, iy0, ix1, iy1, fill=fill, outline="")
    c.create_rectangle(ix0, iy0, ix1, iy0 + 3, fill=light, outline="")
    c.create_rectangle(ix0, iy0, ix0 + 3, iy1, fill=light, outline="")
    c.create_rectangle(ix0, iy1 - 3, ix1, iy1, fill=dark, outline="")
    c.create_rectangle(ix1 - 3, iy0, ix1, iy1, fill=dark, outline="")


def panel_box(c, x0, y0, x1, y1):
    """Велика панель (меню паузи / перемоги): темна, із золотою рамкою й «заклепками»."""
    bevel_box(c, x0, y0, x1, y1, "#16241b", "#26402f", "#0d1711", cut=6, bw=4)
    gold = "#d9b24c"
    c.create_rectangle(x0 + 10, y0 + 10, x1 - 10, y1 - 10, outline=gold, width=2)
    for px, py in ((x0 + 10, y0 + 10), (x1 - 10, y0 + 10), (x0 + 10, y1 - 10), (x1 - 10, y1 - 10)):
        c.create_rectangle(px - 4, py - 4, px + 4, py + 4, fill=gold, outline="#0b0f0b", width=1)
