import math


class Checkpoint:
    """Чекпоінт-прапорець: після смерті гравець повертається сюди."""

    def __init__(self, x, base_y):
        self.x, self.base_y = x, base_y
        self.active = False

    def rect(self):
        return (self.x + 8, self.base_y - 70, 24, 70)

    def draw(self, c, cam, t):
        sx = self.x + 20 - cam
        if sx < -60 or sx > 1020:
            return
        top = self.base_y - 64
        c.create_line(sx, self.base_y, sx, top, fill="#5b3a1e", width=5)
        color = "#4cd964" if self.active else "#b8b8b8"
        wave = math.sin(t * 5) * (4 if self.active else 1)
        c.create_polygon(sx + 2, top, sx + 34, top + 10 + wave, sx + 2, top + 22,
                         fill=color, outline="#1e1e1e", width=2)
        c.create_oval(sx - 5, top - 6, sx + 5, top + 4, fill="#ffd33d" if self.active else "#888", outline="")
