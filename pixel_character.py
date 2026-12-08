"""Піксельний персонаж. Спрайт 24x34 «пікселі», складається з шарів (тіло, одяг,
волосся, обличчя, окуляри, убір, спорядження). Кольори беруться з Appearance.
Малюється прямокутниками Canvas, тому ніяких зовнішніх бібліотек не треба."""
from appearance import FACES, OUTFITS, HATS, SKINS, OUTFIT_COLORS, HAT_COLORS, HAIRS, GLASSES, EXTRAS
from utils import shade

GW, GH = 24, 34          # розмір сітки
_cache = {}


def _palette(ap):
    skin, oc, hc, hair = SKINS[ap.skin], OUTFIT_COLORS[ap.outfit_color], HAT_COLORS[ap.hat_color], HAIRS[ap.hair]
    return {
        "o": "#1b1b2a", "s": skin, "d": shade(skin, 0.8), "w": "#ffffff", "k": "#161616",
        "1": oc, "2": shade(oc, 0.7), "3": shade(oc, 1.3),
        "h": hair, "H": shade(hair, 0.65),
        "a": hc, "A": shade(hc, 0.72), "b": shade(hc, 1.35), "m": hc, "M": "#ffffff", "W": "#f1e4c4",
        "p": "#4a5368", "P": "#363d4e", "q": "#7a5430", "Q": "#3a2814",
        "g": "#f2c230", "r": "#e53935", "e": "#2e9a3a",
        "v": "#8a5a2c", "V": "#5e3a18", "y": "#ff5fa2", "Y": "#ffd0e6", "B": "#6b4423", "N": "#9a6a35",
        "x": "#9aa3ad", "X": "#6f7882", "R": "#ff9a9a", "c": "#6ec6ff", "G": "#6a6a80", "z": "#8fd1ff",
    }


def _paint(grid, items):
    for row, col, text in items:
        for i, ch in enumerate(text):
            if ch != "." and 0 <= row < GH and 0 <= col + i < GW:
                grid[row][col + i] = ch


def _repeat(rows, col, text):
    return [(r, col, text) for r in rows]


# ----------------------------------------------------------------- шари
def _legs(pose):
    def left_down():
        return [(30, 7, "oppo"), (31, 7, "oppo"), (32, 6, "oqqqo"), (33, 6, "ooooo")]

    def right_down():
        return [(30, 13, "oppo"), (31, 13, "oppo"), (32, 13, "oqqqo"), (33, 13, "ooooo")]

    def left_up():
        return [(30, 7, "oppo"), (31, 6, "oqqqo"), (32, 6, "ooooo")]

    def right_up():
        return [(30, 13, "oppo"), (31, 13, "oqqqo"), (32, 13, "ooooo")]
    if pose == "stepL":
        return left_up() + right_down()
    if pose == "stepR":
        return left_down() + right_up()
    if pose == "jump":
        return left_up() + right_up()
    return left_down() + right_down()


def _torso(fill, sleeve):
    items = [(23, 6, "oo" + fill * 8 + "oo")]
    items += _repeat(range(24, 29), 6, "o" + fill * 10 + "o")
    items += [(29, 6, "oooooooooooo")]
    for r in range(24, 28):
        items += [(r, 4, "o" + sleeve), (r, 18, sleeve + "o")]
    items += [(28, 4, "os"), (28, 18, "so"), (29, 4, "oo"), (29, 18, "oo")]
    return items


def _outfit(outfit):
    if outfit == "armor":
        base = _torso("x", "x")
        base += [(28, 7, "1111111111"), (25, 11, "11"), (26, 11, "11"), (27, 11, "XX"),
                 (23, 3, "ooo"), (24, 3, "o11"), (25, 3, "o11"), (23, 18, "ooo"), (24, 18, "11o"), (25, 18, "11o")]
        return base
    if outfit == "cape":
        return _torso("3", "3") + [(23, 11, "gg")]
    base = _torso("1", "1")
    if outfit == "tshirt":
        base += [(26, 5, "s"), (27, 5, "s"), (26, 18, "s"), (27, 18, "s"), (23, 10, "ssss"), (24, 11, "ss")]
    elif outfit == "hoodie":
        base += [(22, 6, "o2"), (22, 16, "2o"), (23, 8, "22222222"), (24, 10, "w"), (25, 10, "w"),
                 (24, 13, "w"), (25, 13, "w"), (26, 9, "333333"), (27, 9, "o3333o")]
    elif outfit == "stripes":
        base += [(24, 7, "wwwwwwwwww"), (26, 7, "wwwwwwwwww"), (28, 7, "wwwwwwwwww")]
    elif outfit == "lumberjack":
        base += [(22, 6, "o2"), (22, 16, "2o"), (23, 8, "22222222")]
        base += _repeat(range(24, 29), 7, "vvvv") + _repeat(range(24, 29), 13, "vvvv")
        base += _repeat(range(24, 29), 11, "w")
        base += [(26, 8, "VV"), (27, 8, "VV"), (26, 14, "VV"), (27, 14, "VV")]
    return base


def _head():
    items = [(12, 6, ".oooooooooo."), (21, 6, ".osssssssso."), (22, 6, "..oooooooo..")]
    items += _repeat(range(13, 21), 6, "osssssssssso")
    items += [(16, 4, "od"), (17, 4, "od"), (16, 18, "do"), (17, 18, "do")]
    return items


def _hair():
    return [(11, 9, "oHhhHo"), (13, 7, "hhhhhhhhhh"), (14, 7, "hhhhhhhhhh"), (15, 7, "hh"), (15, 15, "hh"),
            (16, 7, "h"), (16, 16, "h"), (13, 6, "H"), (14, 6, "H"), (15, 6, "H"),
            (13, 17, "H"), (14, 17, "H"), (15, 17, "H")]


def _face(face):
    eyes = [(16, 8, "wk"), (17, 8, "wk"), (16, 14, "wk"), (17, 14, "wk")]
    smile = [(19, 9, "kwwwwk"), (20, 10, "kkkk")]
    frown = [(19, 10, "kkkk"), (20, 9, "k"), (20, 14, "k")]
    if face == "happy":
        return eyes + [(15, 8, "HH"), (15, 14, "HH")] + smile + [(18, 7, "RR"), (18, 15, "RR")]
    if face == "wink":
        return [(16, 8, "ss"), (17, 8, "kk"), (16, 14, "wk"), (17, 14, "wk"), (15, 8, "HH"), (15, 14, "HH")] \
            + smile + [(18, 7, "RR"), (18, 15, "RR")]
    if face == "angry":
        return eyes + [(14, 8, "H"), (15, 9, "H"), (15, 14, "H"), (14, 15, "H")] + frown
    if face == "sad":
        return eyes + [(15, 8, "H"), (14, 9, "H"), (14, 14, "H"), (15, 15, "H"), (18, 8, "c"), (19, 8, "c")] + frown
    if face == "surprised":
        return [(15, 8, "ww"), (16, 8, "ww"), (17, 8, "wk"), (15, 14, "ww"), (16, 14, "ww"), (17, 14, "wk"),
                (14, 8, "HH"), (14, 14, "HH"), (19, 11, "kk"), (20, 11, "kk")]
    if face == "cool":
        return _shades() + [(19, 10, "kkkk"), (18, 14, "k")]
    return eyes


def _shades():
    return [(16, 7, "kkkkkkkkkk"), (17, 7, "kkkk..kkkk"), (16, 8, "z")]


def _glasses(kind, face):
    if kind == "round":
        ring = lambda c: [(15, c, "GG"), (16, c - 1, "G"), (16, c + 2, "G"), (17, c - 1, "G"),
                          (17, c + 2, "G"), (18, c, "GG")]
        return ring(8) + ring(14) + [(16, 11, "GG")]
    if kind == "shades" and face != "cool":
        return _shades()
    return []


HATS_GRID = {
    "cap": [(9, 7, "oooooooooo"), (10, 6, "oaaaaaaaaaao"), (11, 5, "oaaabaaaaaaaao"), (12, 5, "oAAAAAAAAAAAAo"),
            (13, 13, "oAAAAAAAAo"), (14, 14, "oooooooo")],
    "captree": [(9, 7, "oooooooooo"), (10, 6, "oaaaaaaaaaao"), (11, 5, "oaaabaaaaaaaao"), (12, 5, "oAAAAAAAAAAAAo"),
                (13, 13, "oAAAAAAAAo"), (14, 14, "oooooooo"), (10, 11, "ee"), (11, 10, "eeee")],
    "beanie": [(6, 10, "oooo"), (7, 9, "owwwwo"), (8, 10, "oooo"), (9, 8, "oooooooo"), (10, 7, "oaaabaaaao"),
               (11, 6, "oaaaaaaaaaao"), (12, 5, "oAAAAAAAAAAAAo"), (13, 6, "oAAAAAAAAAAo")],
    "wizard": [(0, 11, "oo"), (1, 10, "oaao"), (2, 10, "oaao"), (3, 9, "oaaaao"), (4, 9, "oabaao"),
               (5, 8, "oaaaaaao"), (6, 8, "oaaaaaao"), (7, 7, "oaaagaaaao"), (8, 7, "oaaaaaaaao"),
               (9, 6, "oaaaaaaaaaao"), (10, 6, "oaaaaaaaaaao"), (11, 3, "oAAAAAAAAAAAAAAAAo"),
               (12, 4, "oooooooooooooooo")],
    "helmet": [(6, 11, "rr"), (7, 11, "rr"), (8, 8, "oooooooo"), (9, 7, "oaabaaaaao"), (10, 6, "oaaaaaaaaaao"),
               (11, 6, "oaaaaaaaaaao"), (12, 5, "oAAAAAAAAAAAAo"), (13, 6, "oAAAAAAAAAAo"),
               (14, 10, "oAAo"), (15, 10, "oAAo"), (16, 10, "oAAo"), (17, 10, "oAAo")],
    "crown": [(8, 7, "o..oggo..o"), (9, 7, "ogooggoogo"), (10, 7, "oggggggggo"), (11, 6, "ogggrggrgggo"),
              (12, 6, "oooooooooooo")],
    "mushroom": [(4, 8, "oooooooo"), (5, 6, "ommMmmmmmMmo"), (6, 5, "ommmMmmmmmmMmo"), (7, 5, "oAAmmmmmmmmAAo"),
                 (8, 6, "oooooooooooo"), (9, 9, "oWWWWo"), (10, 9, "oWWWWo"), (11, 9, "oWWWWo")],
}


def _backpack():
    return [(22, 3, "oooo"), (23, 2, "ovvvvo"), (24, 2, "ovvvvo"), (25, 2, "ovVVvo"), (26, 2, "ovVVvo"),
            (27, 2, "ovvvvo"), (28, 2, "ovvvvo"), (29, 3, "oooo")]


def _axe():
    items = [(18, 20, "oooo"), (19, 20, "oYyo"), (20, 20, "oyyo"), (21, 20, "oyyo"), (22, 20, "oooo")]
    items += _repeat(range(23, 32), 20, "NB")
    items += [(28, 18, "ss")]
    return items


def build_runs(ap, pose="idle", facing=1, face=None):
    key = (ap.face, ap.outfit, ap.outfit_color, ap.hat, ap.hat_color, ap.skin, ap.hair, ap.glasses, ap.extra,
           pose, facing, face)
    if key in _cache:
        return _cache[key]
    face = face or FACES[ap.face][0]
    outfit, hat = OUTFITS[ap.outfit][0], HATS[ap.hat][0]
    glasses, extra = GLASSES[ap.glasses][0], EXTRAS[ap.extra][0]
    grid = [["."] * GW for _ in range(GH)]
    if extra in ("backpack", "both"):
        _paint(grid, _backpack())
    if outfit == "cape":
        _paint(grid, [(23, 3, "o" + "2" * 16 + "o")] + _repeat(range(24, 31), 3, "o" + "2" * 16 + "o")
               + [(31, 3, "o" * 18)])
    _paint(grid, _legs(pose))
    _paint(grid, _outfit(outfit))
    if extra in ("backpack", "both") and outfit == "lumberjack":
        _paint(grid, [(24, 8, "V"), (25, 8, "V"), (26, 9, "V")])
    _paint(grid, _head())
    _paint(grid, _hair())
    _paint(grid, _face(face))
    _paint(grid, _glasses(glasses, face))
    if hat in HATS_GRID:
        _paint(grid, HATS_GRID[hat])
    if extra in ("axe", "both"):
        _paint(grid, _axe())
    if facing < 0:
        grid = [row[::-1] for row in grid]
    pal = _palette(ap)
    runs = []
    for r, row in enumerate(grid):
        c = 0
        while c < GW:
            ch = row[c]
            if ch == ".":
                c += 1
                continue
            e = c
            while e + 1 < GW and row[e + 1] == ch:
                e += 1
            runs.append((c, r, e + 1, r + 1, pal[ch]))
            c = e + 1
    _cache[key] = runs
    return runs


def draw_pixel_character(c, ap, x, y, scale=1.0, facing=1, face=None, pose="idle"):
    """(x, y) — центр ніг на землі. scale 1.0 = зріст ≈ 44 px."""
    z = max(1, int(round(scale * 2)))
    ox, oy = int(round(x - GW / 2 * z)), int(round(y - GH * z))
    c.create_oval(ox + 5 * z, oy + (GH - 1) * z, ox + (GW - 5) * z, oy + (GH + 1) * z + 1,
                  fill="#2f3b2a", outline="")
    for c0, r0, c1, r1, col in build_runs(ap, pose, facing, face):
        c.create_rectangle(ox + c0 * z, oy + r0 * z, ox + c1 * z, oy + r1 * z, fill=col, outline="")
