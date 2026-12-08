"""Генератор картинок для гри (потрібен Pillow: pip install pillow).
Запуск:  python tools/make_assets.py
Створює PNG в assets/images/: небо, 3 шари паралакса, тайли землі, дерева, декор.
Самій грі Pillow НЕ потрібен — вона просто читає готові PNG."""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from levels_data import THEMES  # noqa: E402
from utils import shade, hex_to_rgb  # noqa: E402

OUT = os.path.join(ROOT, "assets", "images")
os.makedirs(OUT, exist_ok=True)
W, H, SS = 960, 560, 2
LAYER_Y0 = {"far": 140, "mid": 240, "near": 200}


def rgb(h, a=255):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, a)


# ---------------------------------------------------------------- палітри фону
BG = {
    "forest": dict(sky=("#5db0ec", "#e3f4ee"), orb=("#fff3b0", 770, 100, 42), stars=False, clouds=True,
                   far=("#a9c8e6", None, "hills"), mid=("#7fb2d6", None, "hills"), near=("#2f7048", "round")),
    "dusk": dict(sky=("#3e2f78", "#ff9d6b"), orb=("#ffd9a0", 700, 250, 58), stars=False, clouds=False,
                 far=("#7a5aa0", None, "peaks"), mid=("#553a84", None, "hills"), near=("#2c1f4e", "pine")),
    "autumn": dict(sky=("#f2b36a", "#fdeccc"), orb=("#fff0c0", 250, 110, 40), stars=False, clouds=True,
                   far=("#e6b88a", None, "hills"), mid=("#cf8a52", None, "hills"), near=("#a8431c", "round")),
    "swamp": dict(sky=("#6f8f6a", "#cfdba8"), orb=None, stars=False, clouds=False,
                  far=("#98ad80", None, "hills"), mid=("#728a5a", None, "hills"), near=("#3d4a2a", "pine")),
    "night": dict(sky=("#050a24", "#26386e"), orb=("#f6f0c4", 800, 90, 36), stars=True, clouds=False,
                  far=("#4a5a9a", "#c4d0f6", "peaks"), mid=("#34437f", "#8d9bd6", "peaks"), near=("#0f1a40", "pine")),
    "snow": dict(sky=("#8fb8e0", "#f2f8ff"), orb=("#ffffff", 200, 100, 38), stars=False, clouds=True,
                 far=("#9db6d6", "#ffffff", "peaks"), mid=("#7f9ec4", "#f0f6ff", "peaks"), near=("#2f5a58", "pine")),
    "fire": dict(sky=("#2a0808", "#e0602a"), orb=("#ffcf70", 480, 250, 72), stars=False, clouds=False,
                 far=("#5a1a16", "#ff7a2a", "peaks"), mid=("#3a100f", "#c0401c", "peaks"), near=("#1a0707", "pine")),
    "heart": dict(sky=("#14062a", "#7a2a7a"), orb=("#ffd0f0", 700, 100, 50), stars=True, clouds=False,
                  far=("#5a2a8a", "#d29cf0", "peaks"), mid=("#3d1a66", "#a070d0", "peaks"), near=("#1f0e38", "pine")),
}


def new_canvas(w=W, h=H, color=(0, 0, 0, 0)):
    return Image.new("RGBA", (w * SS, h * SS), color)


def S(pts):
    return [(x * SS, y * SS) for x, y in pts]


def finish(img, w=W, h=H):
    return img.resize((w, h), Image.LANCZOS)


# ---------------------------------------------------------------- небо
def make_sky(name, p):
    top, bot = hex_to_rgb(p["sky"][0]), hex_to_rgb(p["sky"][1])
    img = Image.new("RGBA", (W * SS, H * SS))
    d = ImageDraw.Draw(img)
    for y in range(H * SS):
        t = y / (H * SS - 1)
        d.line([(0, y), (W * SS, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    rnd = random.Random(hash(name) % 1000)
    if p["stars"]:
        for _ in range(130):
            x, y = rnd.randint(0, W), rnd.randint(0, 300)
            r = rnd.choice((0.7, 0.9, 1.2, 1.6))
            a = rnd.randint(130, 255)
            d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=(255, 255, 255, a))
    if p["orb"]:
        col, ox, oy, r = p["orb"]
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        gd = ImageDraw.Draw(glow)
        for k in range(70, 0, -1):
            rr = r * (1 + k * 0.04)
            gd.ellipse([(ox - rr) * SS, (oy - rr) * SS, (ox + rr) * SS, (oy + rr) * SS], fill=rgb(col, 3))
        img = Image.alpha_composite(img, glow)
        d = ImageDraw.Draw(img)
        d.ellipse([(ox - r) * SS, (oy - r) * SS, (ox + r) * SS, (oy + r) * SS], fill=rgb(col))
    if p["clouds"]:
        cl = Image.new("RGBA", img.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(cl)
        for i in range(7):
            cx, cy = rnd.randint(0, W), rnd.randint(40, 200)
            for dx, dy, r in ((0, 0, 34), (34, 8, 28), (-34, 10, 26), (62, 14, 20), (-60, 14, 18)):
                cd.ellipse([(cx + dx - r) * SS, (cy + dy - r * 0.55) * SS, (cx + dx + r) * SS, (cy + dy + r * 0.55) * SS],
                           fill=(255, 255, 255, 190))
        img = Image.alpha_composite(img, cl)
    return finish(img)


# ---------------------------------------------------------------- шари
def wrapped(draw_fn):
    for off in (-W, 0, W):
        draw_fn(off)


def mountains(d, body, cap, base, hmin, hmax, seed, n):
    rnd = random.Random(seed)
    peaks = []
    for i in range(n):
        px = (i + rnd.uniform(0.1, 0.9)) * W / n
        peaks.append((px, rnd.uniform(hmin, hmax), rnd.uniform(130, 210)))
    peaks.sort(key=lambda p: p[1])

    def one(off):
        for px, h, wd in peaks:
            px += off
            d.polygon(S([(px - wd, base), (px - wd * 0.12, base - h * 0.9), (px, base - h),
                         (px + wd * 0.2, base - h * 0.8), (px + wd, base)]), fill=rgb(body))
            if cap:
                cy = h * 0.4
                lw_ = wd * (cy / h)
                zig = [(px - lw_ * 1.02, base - h + cy)]
                steps = 7
                for k in range(1, steps):
                    zig.append((px - lw_ + 2 * lw_ * k / steps, base - h + cy + (14 if k % 2 else -6)))
                zig.append((px + lw_ * 0.96, base - h + cy * 0.95))
                d.polygon(S(zig + [(px + wd * 0.2 * 0.9, base - h * 0.8), (px, base - h),
                                   (px - wd * 0.12 * 0.9, base - h * 0.9)]), fill=rgb(cap))
    wrapped(one)
    d.rectangle([0, base * SS, W * SS, H * SS], fill=rgb(body))


def hills(d, body, base, amp, seed):
    rnd = random.Random(seed)
    comps = [(k, rnd.uniform(0, math.tau), a) for k, a in ((1, 1.0), (2, 0.6), (3, 0.4), (5, 0.18))]
    pts = []
    for x in range(0, W + 1, 4):
        v = sum(a * math.sin(math.tau * k * x / W + ph) for k, ph, a in comps) / 2.2
        pts.append((x, base - amp * (0.5 + 0.5 * v)))
    d.polygon(S(pts + [(W, H), (0, H)]), fill=rgb(body))


def pine(d, cx, base, h, col, tiers=5, snow=None):
    tw = h * 0.05
    d.rectangle([(cx - tw) * SS, (base - h * 0.12) * SS, (cx + tw) * SS, base * SS], fill=rgb(col))
    for i in range(tiers):
        t0 = i / tiers
        top = base - h + h * 0.88 * t0 * 0.9
        bottom = base - h * 0.1 - h * 0.74 * (1 - (i + 1) / tiers) * 0.0
        wid = h * (0.12 + 0.30 * (i + 1) / tiers)
        yb = base - h * 0.12 - h * 0.76 * (1 - (i + 1) / tiers) * 0.0 - (tiers - 1 - i) * h * 0.0
        yb = top + h * 0.34
        d.polygon(S([(cx, top), (cx - wid, yb), (cx + wid, yb)]), fill=rgb(col))


def round_tree(d, cx, base, h, col):
    tw = h * 0.03
    d.rectangle([(cx - tw) * SS, (base - h * 0.75) * SS, (cx + tw) * SS, base * SS], fill=rgb(col))
    r = h * 0.17
    for dx, dy, rr in ((0, -0.8, 1.0), (-0.9, -0.72, 0.75), (0.9, -0.72, 0.75), (0, -0.95, 0.8)):
        d.ellipse([(cx + dx * r - r * rr) * SS, (base + dy * h - r * rr) * SS,
                   (cx + dx * r + r * rr) * SS, (base + dy * h + r * rr) * SS], fill=rgb(col))


def tree_row(d, style, col, base, hmin, hmax, n, seed, snow=None):
    rnd = random.Random(seed)
    items = [((i + rnd.uniform(0.1, 0.9)) * W / n, rnd.uniform(hmin, hmax)) for i in range(n)]

    def one(off):
        for x, h in items:
            if style == "round":
                round_tree(d, x + off, base, h, col)
            else:
                pine(d, x + off, base, h, col)
    wrapped(one)


def make_layers(name, p):
    seed = sum(ord(c) for c in name)
    # far
    img = new_canvas(); d = ImageDraw.Draw(img)
    body, cap, kind = p["far"]
    if kind == "peaks":
        mountains(d, body, cap, 410, 150, 255, seed, 4)
    else:
        hills(d, body, 400, 190, seed)
    save_layer("far", name, img)
    # mid
    img = new_canvas(); d = ImageDraw.Draw(img)
    body, cap, kind = p["mid"]
    if kind == "peaks":
        mountains(d, body, cap, 440, 90, 160, seed + 5, 5)
    else:
        hills(d, body, 400, 130, seed + 5)
    tree_row(d, "pine", body, 470, 70, 105, 16, seed + 9)
    save_layer("mid", name, img)
    # near
    img = new_canvas(); d = ImageDraw.Draw(img)
    style = p["near"][1]
    tree_row(d, style, p["near"][0], 640, 300, 380, 7 if style == "round" else 9, seed + 3)
    save_layer("near", name, img)


def save_layer(kind, name, img):
    img = finish(img)
    y0 = LAYER_Y0[kind]
    bbox = img.getchannel("A").getbbox()
    assert bbox and bbox[1] >= y0, f"{kind}_{name}: верх шару {bbox} вище за y0={y0}"
    img.crop((0, y0, W, H)).save(os.path.join(OUT, f"{kind}_{name}.png"))


# ---------------------------------------------------------------- тайли (піксель-арт)
def cobble(px_img, base, seed):
    d = ImageDraw.Draw(px_img)
    dark = rgb(shade(base, 0.55))
    mid = rgb(base)
    hi = rgb(shade(base, 1.22))
    d.rectangle([0, 0, 19, 19], fill=dark)
    rnd = random.Random(seed)
    y = -2
    row = 0
    while y < 20:
        x = -3 + (row % 2) * 4 + rnd.randint(0, 1)
        while x < 20:
            w = rnd.randint(6, 8)
            h = rnd.randint(5, 6)
            d.rounded_rectangle([x, y, x + w - 2, y + h - 1], radius=2, fill=mid)
            d.point((x + 1, y + 1), fill=hi)
            d.point((x + 2, y + 1), fill=hi)
            x += w
        y += 6
        row += 1


def make_tiles(name, th):
    for v in (0, 1):
        t = Image.new("RGBA", (20, 20))
        cobble(t, th["ground"], 11 + v * 7 + len(name))
        t.resize((40, 40), Image.NEAREST).save(os.path.join(OUT, f"tile_{name}_dirt_{v}.png"))
        top = t.copy()
        d = ImageDraw.Draw(top)
        g, gl, gd = rgb(th["grass"]), rgb(shade(th["grass"], 1.25)), rgb(shade(th["grass"], 0.7))
        rnd = random.Random(40 + v + len(name))
        for x in range(20):
            depth = 5 + rnd.randint(0, 2) + (1 if x % 5 == 2 else 0)
            for y in range(depth):
                d.point((x, y), fill=g)
            d.point((x, depth), fill=gd)
            if rnd.random() < 0.35:
                d.point((x, rnd.randint(0, 1)), fill=gl)
        top.resize((40, 40), Image.NEAREST).save(os.path.join(OUT, f"tile_{name}_top_{v}.png"))


def make_plank():
    t = Image.new("RGBA", (20, 9))
    d = ImageDraw.Draw(t)
    d.rectangle([0, 0, 19, 8], fill=rgb("#4a2f14"))
    d.rectangle([1, 1, 18, 7], fill=rgb("#9a6a35"))
    d.rectangle([1, 1, 18, 2], fill=rgb("#c08a4c"))
    for x in (6, 13):
        d.line([(x, 3), (x, 7)], fill=rgb("#6e4724"))
    t.resize((40, 18), Image.NEAREST).save(os.path.join(OUT, "plank.png"))


# ---------------------------------------------------------------- дерева-спрайти (піксель-арт)
def gen_tree(lw, lh, up, th, seed):
    rnd = random.Random(seed)
    leaf, leaf2 = rgb(th["leaf"]), rgb(th["leaf2"])
    hi = rgb(shade(th["leaf"], 1.3))
    edge = rgb(shade(th["leaf2"], 0.45))
    trunk, tdk, thi = rgb(th["trunk"]), rgb(shade(th["trunk"], 0.55)), rgb(shade(th["trunk"], 1.35))
    img = Image.new("RGBA", (lw, lh), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = lw / 2
    ch = lh * 0.66
    tw = max(2, lw // 7)
    # гілки і стовбур (спочатку контур, потім заливка)
    br = [((cx, ch * 1.05), (cx - lw * 0.28, ch * 0.45)), ((cx, ch * 0.95), (cx + lw * 0.27, ch * 0.5))]
    for col, extra in ((tdk, 2), (trunk, 0)):
        d.polygon([(cx - tw / 2 - extra, lh), (cx + tw / 2 + extra, lh),
                   (cx + tw * 0.3 + extra, ch * 0.8), (cx - tw * 0.3 - extra, ch * 0.8)], fill=col)
        for a, b in br:
            d.line([a, b], fill=col, width=1 + (2 if extra == 0 else 4) // 2 + 1)
    d.line([(cx - 1, lh), (cx - 1, ch)], fill=thi, width=1)
    # крона
    mask = Image.new("L", (lw, lh), 0)
    md = ImageDraw.Draw(mask)
    for i in range(7):
        bx = cx + rnd.uniform(-lw * 0.28, lw * 0.28)
        by = ch * 0.56 + rnd.uniform(-ch * 0.12, ch * 0.12)
        r = rnd.uniform(ch * 0.2, ch * 0.3)
        md.ellipse([bx - r, by - r, bx + r, by + r], fill=255)
    md.ellipse([cx - lw * 0.3, ch * 0.3, cx + lw * 0.3, ch * 0.9], fill=255)
    big = mask.filter(ImageFilter.MaxFilter(3))
    mp, bp, ip = mask.load(), big.load(), img.load()
    for y in range(lh):
        for x in range(lw):
            if bp[x, y] and not mp[x, y]:
                ip[x, y] = edge
    for y in range(lh):
        for x in range(lw):
            if mp[x, y]:
                col = leaf
                if y > ch * 0.62 + rnd.uniform(-1.5, 1.5):
                    col = leaf2
                r = rnd.random()
                if r < 0.13:
                    col = hi
                elif r < 0.22:
                    col = leaf2
                ip[x, y] = col
    return img.resize((lw * up, lh * up), Image.NEAREST)


def make_trees(name, th):
    gen_tree(18, 27, 2, th, 1).save(os.path.join(OUT, f"tree_{name}_s_0.png"))
    for v in (0, 1):
        gen_tree(34, 36, 3, th, 10 + v * 5).save(os.path.join(OUT, f"tree_{name}_m_{v}.png"))
    gen_tree(40, 50, 3, th, 33).save(os.path.join(OUT, f"tree_{name}_l_0.png"))


# ---------------------------------------------------------------- дрібний декор
MUSH = {"forest": "#c8323a", "dusk": "#6a8ae0", "autumn": "#e07a2a", "swamp": "#8a4aa8",
        "night": "#4ad0e0", "snow": "#d0507a", "fire": "#ff9a2a", "heart": "#f060c0"}


def make_deco(name, th):
    def save(img, kind, up=3):
        img.resize((img.width * up, img.height * up), Image.NEAREST).save(os.path.join(OUT, f"deco_{name}_{kind}.png"))
    ink = rgb("#1b1b1b")
    # гриби
    t = Image.new("RGBA", (16, 10)); d = ImageDraw.Draw(t)
    for cx, h, r in ((4, 5, 3), (9, 7, 4), (13, 4, 2)):
        d.rectangle([cx - 1, 9 - h + 2, cx, 9], fill=rgb("#f1e4c4"))
        d.ellipse([cx - r - 1, 9 - h - 1, cx + r, 9 - h + 3], fill=rgb(MUSH[name]), outline=ink)
        d.point((cx, 9 - h), fill=rgb("#ffffff"))
        d.point((cx - 2, 9 - h + 1), fill=rgb("#ffffff"))
    save(t, "mushroom")
    # камінь
    t = Image.new("RGBA", (14, 8)); d = ImageDraw.Draw(t)
    d.ellipse([0, 1, 13, 8], fill=rgb("#8a929c"), outline=ink)
    d.ellipse([2, 2, 7, 4], fill=rgb("#b8c0c8"))
    save(t, "rock")
    # кущ
    t = Image.new("RGBA", (18, 10)); d = ImageDraw.Draw(t)
    for cx, cy, r in ((5, 6, 4), (10, 5, 5), (14, 7, 3)):
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(th["leaf"]), outline=rgb(shade(th["leaf2"], 0.5)))
    d.point((9, 3), fill=rgb(shade(th["leaf"], 1.4)))
    d.point((6, 4), fill=rgb(shade(th["leaf"], 1.4)))
    save(t, "bush")
    # трава
    t = Image.new("RGBA", (12, 8)); d = ImageDraw.Draw(t)
    g, gl = rgb(shade(th["grass"], 0.9)), rgb(shade(th["grass"], 1.3))
    for x, h in ((2, 4), (4, 6), (6, 5), (8, 7), (10, 4)):
        d.line([(x, 7), (x + (1 if x % 4 == 0 else -1), 7 - h)], fill=g)
        d.point((x, 7 - h + 1), fill=gl)
    save(t, "tuft")


def main():
    for name, p in BG.items():
        th = THEMES[name]
        make_sky(name, p)
        img = make_sky(name, p)
        img.save(os.path.join(OUT, f"sky_{name}.png"))
        make_layers(name, p)
        make_tiles(name, th)
        make_trees(name, th)
        make_deco(name, th)
        print("готово:", name)
    make_plank()
    # фон меню: нічний ліс
    sky = Image.open(os.path.join(OUT, "sky_night.png")).convert("RGBA")
    for kind in ("far", "mid", "near"):
        lay = Image.open(os.path.join(OUT, f"{kind}_night.png"))
        sky.alpha_composite(lay, (0, LAYER_Y0[kind]))
    sky.convert("RGB").save(os.path.join(OUT, "menu_bg.png"))
    print("menu_bg.png готово")


if __name__ == "__main__":
    main()
