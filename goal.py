import math


class Exit:
    """Портал-вихід з рівня."""

    def __init__(self, x, y):
        self.x, self.y, self.w, self.h = x, y, 40, 70

    def rect(self):
        return (self.x + 4, self.y, self.w - 8, self.h)

    def draw(self, c, cam, t):
        sx = self.x - cam
        if sx < -80 or sx > 1040:
            return
        pulse = 4 * math.sin(t * 4)
        c.create_oval(sx - 14 - pulse, self.y - 8 - pulse, sx + 54 + pulse, self.y + 78 + pulse,
                      fill="#f6e58d", outline="")
        c.create_rectangle(sx - 4, self.y + 14, sx + 44, self.y + 70, fill="#5b3a1e", outline="#2b1a0c", width=3)
        c.create_oval(sx - 4, self.y - 4, sx + 44, self.y + 34, fill="#5b3a1e", outline="#2b1a0c", width=3)
        c.create_oval(sx + 4, self.y + 4, sx + 36, self.y + 66, fill="#8e5bd6", outline="#d9c2ff", width=2)
        c.create_oval(sx + 12, self.y + 18, sx + 28, self.y + 54, fill="#e8d9ff", outline="")
