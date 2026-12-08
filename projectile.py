import math
from utils import overlap
from settings import H


class Axe:
    """Сокира, яку кидаєш кліком миші."""

    def __init__(self, x, y, vx, vy):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.angle = 0.0
        self.life = 1.1
        self.alive = True

    def update(self, dt, level, trees):
        self.vy += 700 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += 18 * dt
        self.life -= dt
        if self.life <= 0 or self.y > H + 50 or level.solid_at(self.x, self.y):
            self.alive = False
            return None
        box = (self.x - 9, self.y - 9, 18, 18)
        for t in trees:
            if t.can_be_hit() and overlap(box, t.rect()):
                self.alive = False
                return t, t.hit(1)
        return None

    def draw(self, c, cam):
        x, y, a = self.x - cam, self.y, self.angle
        ca, sa = math.cos(a), math.sin(a)
        c.create_line(x - ca * 10, y - sa * 10, x + ca * 10, y + sa * 10, fill="#8b5a2b", width=3)
        px, py = -sa, ca
        c.create_polygon(x + ca * 10, y + sa * 10, x + ca * 4 + px * 9, y + sa * 4 + py * 9,
                         x + ca * 4 - px * 3, y + sa * 4 - py * 3, fill="#cfd8dc", outline="#37474f")
