import math
from utils import draw_heart
from pixel_font import draw_coin_px


class Collectible:
    """Монетка (очки) або серце (+1 життя)."""

    def __init__(self, kind, x, y, uid):
        self.kind, self.x, self.y, self.id = kind, x, y, uid
        self.collected = False

    def rect(self):
        return (self.x - 11, self.y - 11, 22, 22)

    def draw(self, c, cam, t):
        sx = self.x - cam
        if self.collected or sx < -30 or sx > 990:
            return
        if self.kind == "coin":
            k = abs(math.cos(t * 4 + self.x * 0.05))
            draw_coin_px(c, sx, self.y, 2, 0 if k > 0.66 else (1 if k > 0.33 else 2))
        else:
            bob = math.sin(t * 3 + self.x) * 3
            draw_heart(c, sx, self.y + bob, 10)
