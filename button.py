import pixel_font
from utils import shade, bevel_box


class Button:
    """Піксельна кнопка, намальована на Canvas (клік мишкою). text може мати кілька рядків (\\n)."""

    def __init__(self, x, y, w, h, text, command, size=18, color="#3d7a3d", enabled=True):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.text, self.command, self.size = text, command, size
        self.color, self.enabled = color, enabled

    def contains(self, px, py):
        return self.x <= px <= self.x + self.w and self.y <= py <= self.y + self.h

    def click(self):
        if self.enabled and self.command:
            self.command()

    def draw(self, c, mouse):
        hover = self.enabled and self.contains(*mouse)
        fill = self.color if self.enabled else "#4a4f4a"
        if hover:
            fill = shade(fill, 1.18)
        bevel_box(c, self.x, self.y, self.x + self.w, self.y + self.h, fill)
        col = "#fff2a8" if hover else ("#ffffff" if self.enabled else "#8a8f8a")
        want = max(1, int(round(self.size / 6.5)))
        lines = self.text.split("\n")
        room = self.w - 14
        scales = []
        for i, ln in enumerate(lines):
            scales.append(pixel_font.fit_scale(ln, room, want + (3 if len(lines) > 1 and i == 0 else 0)))
        total = sum(7 * s for s in scales) + 8 * (len(lines) - 1)
        y = self.y + (self.h - total) / 2 + (1 if hover else 0)
        for ln, s in zip(lines, scales):
            pixel_font.draw_text(c, self.x + self.w / 2, y, ln, s, col, "n")
            y += 7 * s + 8
