import random
from settings import TILE, ROWS, H, ZONE_COLS, PLANK_H
from utils import overlap
from levels_data import LEVELS, ZONES, THEMES
from trees import WalkingTree, AmbushTree, BranchTrap, RootTrap
from collectible import Collectible
from checkpoint import Checkpoint
from goal import Exit

TREE_TYPES = {"T": WalkingTree, "A": AmbushTree, "K": BranchTrap, "R": RootTrap}


class Level:
    """Будує рівень із зон, відповідає за колізії з плитками."""

    def __init__(self, index):
        data = LEVELS[index]
        self.index = index
        self.name = data["name"]
        self.theme = dict(THEMES[data["theme"]], name=data["theme"])
        self.speed = data["speed"]
        self.grid = self._build_grid(data["zones"])
        self.cols = len(self.grid[0])
        self.width = self.cols * TILE
        self.start = (TILE, 0)
        self.spawns = []
        self.item_specs = []
        self.checkpoints = []
        self.exit = None
        self.total_coins = 0
        self._parse()
        self._make_deco()

    # ---------- побудова ----------
    def _build_grid(self, zone_names):
        rows = [""] * ROWS
        for i, name in enumerate(zone_names):
            z = ZONES[name]
            z = ["." * ZONE_COLS] * (ROWS - len(z)) + z
            if i > 0 and i % 2 == 0:             # чекпоінт кожні 2 зони
                line = list(z[11])
                line[1] = "C"
                z[11] = "".join(line)
            for r in range(ROWS):
                rows[r] += z[r]
        return rows

    def _parse(self):
        uid = 0
        for r, row in enumerate(self.grid):
            for c, ch in enumerate(row):
                if ch == "P":
                    self.start = (c * TILE + (TILE - 26) / 2, (r + 1) * TILE - 44)
                elif ch == "E":
                    self.exit = Exit(c * TILE, (r + 1) * TILE - 70)
                elif ch == "C":
                    self.checkpoints.append(Checkpoint(c * TILE, (r + 1) * TILE))
                elif ch in ("o", "H"):
                    self.item_specs.append(("coin" if ch == "o" else "heart",
                                            c * TILE + TILE / 2, r * TILE + TILE / 2, uid))
                    uid += 1
                    if ch == "o":
                        self.total_coins += 1
                elif ch in TREE_TYPES:
                    self.spawns.append((ch, c, r))

    def _make_deco(self):
        """Звичайні дерева на фоні. Виглядають так само, як дерева-засідки!"""
        rng = random.Random(1000 + self.index)
        blocked = set()
        for _, c, _ in self.spawns:
            blocked.update(range(c - 2, c + 3))
        for cp in self.checkpoints:
            blocked.update(range(int(cp.x // TILE) - 2, int(cp.x // TILE) + 3))
        blocked.update(range(0, 5))
        if self.exit:
            blocked.update(range(int(self.exit.x // TILE) - 2, int(self.exit.x // TILE) + 3))
        self.deco = []
        for c in range(2, self.cols - 2):
            if c in blocked:
                continue
            if self.tile(c, 12) == "#" and self.tile(c, 11) == "." and rng.random() < 0.12:
                self.deco.append((c * TILE + TILE / 2, rng.randint(80, 115)))
        self.deco_small = []
        for c in range(1, self.cols - 1):
            if self.tile(c, 12) == "#" and self.tile(c, 11) == "." and rng.random() < 0.3:
                self.deco_small.append((c * TILE + rng.randint(6, 34), rng.choice(self.theme["deco"])))

    def create_entities(self):
        trees = [TREE_TYPES[ch](c, r, self.speed) for ch, c, r in self.spawns]
        items = [Collectible(k, x, y, uid) for k, x, y, uid in self.item_specs]
        return trees, items

    # ---------- плитки ----------
    def tile(self, c, r):
        if r < 0 or r >= ROWS or c < 0 or c >= self.cols:
            return "."
        return self.grid[r][c]

    def solid_at(self, px, py):
        ch = self.tile(int(px // TILE), int(py // TILE))
        if ch == "#":
            return True
        if ch == "=":
            return py % TILE < PLANK_H
        return False

    def solid_rects(self, x, y, w, h):
        c0, c1 = int(x // TILE), int((x + w - 0.001) // TILE)
        r0, r1 = int(y // TILE), int((y + h - 0.001) // TILE)
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                ch = self.tile(c, r)
                if ch == "#":
                    yield (c * TILE, r * TILE, TILE, TILE)
                elif ch == "=":
                    yield (c * TILE, r * TILE, TILE, PLANK_H)

    def hazard_rects(self, x, y, w, h):
        c0, c1 = int(x // TILE), int((x + w) // TILE)
        r0, r1 = int(y // TILE), int((y + h) // TILE)
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                if self.tile(c, r) == "^":
                    yield (c * TILE + 5, r * TILE + 18, TILE - 10, 22)

    def ground_ahead(self, e, d):
        px = e.x + e.w / 2 + d * (e.w / 2 + 4)
        return self.solid_at(px, e.y + e.h + 6)

    def move(self, e, dx, dy):
        """Рухає об'єкт з урахуванням стін/підлоги. Повертає (стіна, приземлився, вдарився головою)."""
        hit_x = landed = bonk = False
        e.x += dx
        for rect in list(self.solid_rects(e.x, e.y, e.w, e.h)):
            if overlap((e.x, e.y, e.w, e.h), rect):
                if dx > 0:
                    e.x = rect[0] - e.w
                    hit_x = True
                elif dx < 0:
                    e.x = rect[0] + rect[2]
                    hit_x = True
        e.y += dy
        for rect in list(self.solid_rects(e.x, e.y, e.w, e.h)):
            if overlap((e.x, e.y, e.w, e.h), rect):
                if dy > 0:
                    e.y = rect[1] - e.h
                    landed = True
                elif dy < 0:
                    e.y = rect[1] + rect[3]
                    bonk = True
        return hit_x, landed, bonk
