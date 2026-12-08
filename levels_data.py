"""Дані рівнів. Рівень складається із «зон» шириною 20 клітинок.
Кожні 2 зони автоматично ставиться чекпоінт.

Умовні позначки в зонах:
 #  земля        =  дошка-платформа   ^  шипи
 o  монетка      H  серце (+1 життя)
 P  старт        E  вихід
 T  дерево, що ходить          A  дерево-засідка (прикидається звичайним)
 K  дерево, що скидає гілку    R  підступні корені
"""


def zone(items=(), pits=()):
    """Зона 20x14 клітинок (рядки 0..13). items = (рядок, колонка, текст), pits = (від, до) колонок."""
    g = [["."] * 20 for _ in range(14)]
    g[12] = ["#"] * 20
    g[13] = ["#"] * 20
    for a, b in pits:
        for c in range(a, b):
            g[12][c] = "."
            g[13][c] = "."
    for row, col, text in items:
        assert 0 <= row < 14 and col + len(text) <= 20, (row, col, text)
        for k, ch in enumerate(text):
            g[row][col + k] = ch
    return ["".join(r) for r in g]


ZONES = {
    "start": zone([(11, 2, "P"), (11, 9, "ooo")]),
    "end": zone([(11, 6, "ooo"), (11, 14, "E")]),
    "plain": zone([(11, 6, "ooooo"), (11, 13, "o")]),
    "walker": zone([(11, 10, "T"), (9, 8, "oooo")]),
    "walkers2": zone([(11, 7, "T"), (11, 14, "T"), (9, 9, "ooo")]),
    "pit_small": zone([(9, 8, "ooo")], [(8, 11)]),
    "pit_wide": zone([(8, 7, "oooo")], [(6, 10)]),
    "spikes": zone([(11, 9, "^^"), (9, 8, "oooo")]),
    "spikes_long": zone([(11, 7, "^^^"), (9, 7, "ooo"), (11, 13, "^")]),
    "hill": zone([(11, 6, "########"), (10, 9, "##"), (9, 8, "oooo")]),
    "stairs": zone([(11, 5, "##########"), (10, 7, "######"), (9, 9, "##"), (8, 8, "oooo")]),
    "floating": zone([(11, 8, "=="), (10, 11, "=="), (9, 8, "oo")], [(6, 14)]),
    "ambush": zone([(11, 9, "A"), (11, 15, "A"), (11, 12, "ooo")]),
    "ambush_pit": zone([(11, 5, "A"), (9, 11, "ooo")], [(10, 13)]),
    "branch": zone([(11, 8, "K"), (11, 9, "oo"), (11, 15, "K"), (11, 16, "o")]),
    "roots": zone([(11, 7, "R"), (11, 11, "R"), (11, 15, "R"), (9, 6, "oooooooooo")]),
    "crusher": zone([(11, 5, "R"), (11, 8, "R"), (11, 11, "R"), (11, 14, "R"), (9, 5, "oooooooooo")]),
    "mix1": zone([(11, 6, "T"), (11, 17, "K"), (9, 10, "oo")], [(11, 14)]),
    "tower": zone([(10, 5, "==="), (8, 9, "==="), (7, 10, "H"), (10, 13, "==="),
                   (11, 10, "T"), (9, 14, "oo")]),
    "gauntlet": zone([(11, 11, "^"), (11, 14, "A"), (9, 5, "ooo")], [(5, 8)]),
    "double_pit": zone([(9, 4, "ooo"), (9, 10, "ooo")], [(4, 7), (10, 13)]),
    "spike_bridge": zone([(11, 6, "^^^^^^^^"), (10, 6, "=="), (10, 9, "=="), (10, 12, "=="),
                          (9, 7, "o"), (9, 10, "o"), (9, 13, "o")]),
    "forest_run": zone([(11, 5, "T"), (11, 10, "A"), (11, 15, "T"), (9, 12, "ooo")]),
    "bridge_branch": zone([(11, 4, "K"), (10, 7, "==="), (10, 11, "==="), (9, 8, "o"), (9, 12, "o")],
                          [(6, 14)]),
    "sky_heart": zone([(10, 4, "=="), (8, 7, "=="), (6, 10, "=="), (8, 13, "=="), (5, 10, "H"),
                       (11, 9, "T"), (11, 16, "T"), (7, 4, "o"), (5, 7, "o")]),
    "final_gauntlet": zone([(11, 9, "A"), (9, 5, "ooo"), (9, 12, "ooo"), (11, 16, "K"), (11, 18, "o")],
                           [(5, 8), (12, 15)]),
}

THEMES = {
    "forest": dict(sky_top="#6cc1ee", sky_bot="#d9f2d8", ground="#6b4a2b", grass="#4fae3c",
                   trunk="#6b4423", leaf="#2f9a3a", leaf2="#1f7030", bg1="#9ccfa6", bg2="#6bb07a", extra=None),
    "dusk": dict(sky_top="#5b4b8a", sky_bot="#f2a57a", ground="#5a3b2a", grass="#6b9a3a",
                 trunk="#4e3020", leaf="#3d7a35", leaf2="#2a5a2a", bg1="#9a7aa8", bg2="#6b5a85", extra=None),
    "autumn": dict(sky_top="#f0c27a", sky_bot="#fbe9c6", ground="#6b4224", grass="#c9822b",
                   trunk="#5a3820", leaf="#d9682a", leaf2="#a8431c", bg1="#e3b58a", bg2="#c98a5a", extra=None),
    "swamp": dict(sky_top="#6f8f6a", sky_bot="#c3d3a0", ground="#4a4a2a", grass="#6f8a2a",
                  trunk="#3d3a22", leaf="#4f7a2f", leaf2="#34561f", bg1="#8fa87a", bg2="#667f55", extra="fog"),
    "night": dict(sky_top="#0c1030", sky_bot="#2a3a6a", ground="#2a2438", grass="#2f6a4a",
                  trunk="#3a2a24", leaf="#1f4a3a", leaf2="#143828", bg1="#26355e", bg2="#1b2748", extra="stars"),
    "snow": dict(sky_top="#8fb8e0", sky_bot="#eef6ff", ground="#7d8aa0", grass="#f4f8ff",
                 trunk="#5a4a40", leaf="#3f7a6a", leaf2="#2a5a4f", bg1="#c9dcee", bg2="#a3bdd8", extra="snow"),
    "fire": dict(sky_top="#3a0d0d", sky_bot="#e0602a", ground="#3a1a14", grass="#8a2a1a",
                 trunk="#2a1410", leaf="#a8321c", leaf2="#701a10", bg1="#8a2a22", bg2="#5e1a16", extra="embers"),
    "heart": dict(sky_top="#1a0a2a", sky_bot="#6a2a6a", ground="#2a1a30", grass="#a83a8a",
                  trunk="#2a1a24", leaf="#6a2a7a", leaf2="#44195a", bg1="#4a2a6a", bg2="#321a4a", extra="stars"),
}

DECO_KINDS = {
    "forest": ["mushroom", "rock", "bush", "tuft"], "dusk": ["mushroom", "rock", "tuft"],
    "autumn": ["mushroom", "bush", "rock", "tuft"], "swamp": ["mushroom", "tuft", "rock"],
    "night": ["mushroom", "rock", "tuft", "bush"], "snow": ["rock", "bush", "tuft"],
    "fire": ["rock", "tuft"], "heart": ["mushroom", "rock", "tuft"],
}
for _k, _v in THEMES.items():
    _v["deco"] = DECO_KINDS[_k]
    _v["name"] = _k

LEVELS = [
    {"name": "Тихий ліс", "theme": "forest", "speed": 1.0,
     "zones": ["start", "plain", "walker", "pit_small", "hill", "spikes", "walker", "branch",
               "tower", "walkers2", "end"]},
    {"name": "Підступні корені", "theme": "dusk", "speed": 1.0,
     "zones": ["start", "plain", "roots", "walker", "floating", "roots", "spikes_long", "crusher",
               "pit_small", "tower", "roots", "end"]},
    {"name": "Осінній гай", "theme": "autumn", "speed": 1.05,
     "zones": ["start", "plain", "ambush", "walker", "hill", "ambush", "branch", "floating",
               "ambush_pit", "mix1", "stairs", "end"]},
    {"name": "Болото", "theme": "swamp", "speed": 1.1,
     "zones": ["start", "mix1", "spikes_long", "floating", "roots", "spike_bridge", "ambush",
               "double_pit", "branch", "stairs", "crusher", "gauntlet", "end"]},
    {"name": "Нічна пуща", "theme": "night", "speed": 1.15,
     "zones": ["start", "forest_run", "sky_heart", "gauntlet", "branch", "double_pit", "ambush_pit",
               "spike_bridge", "roots", "tower", "forest_run", "bridge_branch", "end"]},
    {"name": "Крижаний бор", "theme": "snow", "speed": 1.2,
     "zones": ["start", "walkers2", "pit_wide", "ambush", "bridge_branch", "spikes_long", "crusher",
               "stairs", "ambush_pit", "double_pit", "forest_run", "sky_heart", "mix1", "end"]},
    {"name": "Вогняні дерева", "theme": "fire", "speed": 1.3,
     "zones": ["start", "forest_run", "pit_wide", "crusher", "spike_bridge", "ambush", "gauntlet",
               "bridge_branch", "double_pit", "branch", "ambush_pit", "sky_heart", "crusher",
               "forest_run", "end"]},
    {"name": "Серце лісу", "theme": "heart", "speed": 1.4,
     "zones": ["start", "forest_run", "pit_wide", "crusher", "ambush", "spike_bridge", "bridge_branch",
               "gauntlet", "sky_heart", "double_pit", "ambush_pit", "branch", "crusher", "pit_wide",
               "final_gauntlet", "forest_run", "spike_bridge", "final_gauntlet", "end"]},
]
