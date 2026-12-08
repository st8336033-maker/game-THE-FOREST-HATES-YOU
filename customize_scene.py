import math
from settings import W, H, FONT
from scene import Scene
from button import Button
from appearance import FIELDS, PRESETS
from character_renderer import CharacterRenderer
from utils import draw_gradient, shadow_text


class CustomizeScene(Scene):
    """Вибір готового персонажа + ручне налаштування зовнішності."""
    ROWS = [("face", "Обличчя", "cycle"), ("outfit", "Одяг", "cycle"),
            ("outfit_color", "Колір одягу", "swatch"), ("hat", "Головний убір", "cycle"),
            ("hat_color", "Колір убору", "swatch"), ("skin", "Шкіра", "swatch"),
            ("hair", "Волосся", "swatch"), ("glasses", "Окуляри", "cycle"),
            ("extra", "Спорядження", "cycle")]

    def on_enter(self):
        self.t = 0.0
        self.ap = self.game.appearance
        self.preset = 0
        self.buttons = [
            Button(40, 495, 200, 46, "Випадково", self.randomize, 18, "#6b4fa0"),
            Button(720, 495, 200, 46, "Готово", self.done, 20),
            Button(455, 70, 36, 34, "<", lambda: self.pick_preset(-1), 18, "#a07a2a"),
            Button(884, 70, 36, 34, ">", lambda: self.pick_preset(1), 18, "#a07a2a"),
        ]
        self.swatches = []
        self.row_y = {}
        for i, (field, label, kind) in enumerate(self.ROWS):
            y = 122 + i * 40
            self.row_y[field] = y
            if kind == "cycle":
                self.buttons.append(Button(620, y, 34, 30, "<", lambda f=field: self.step(f, -1), 16, "#3b5f8f"))
                self.buttons.append(Button(886, y, 34, 30, ">", lambda f=field: self.step(f, 1), 16, "#3b5f8f"))
            else:
                for k, col in enumerate(FIELDS[field]):
                    self.swatches.append((field, k, col, 636 + k * 31, y + 15))

    def pick_preset(self, d):
        self.preset = (self.preset + d) % len(PRESETS)
        self.ap.apply(PRESETS[self.preset][1])

    def step(self, field, d):
        self.ap.cycle(field, d)

    def randomize(self):
        self.ap.randomize()

    def done(self):
        self.game.save.data["appearance"] = self.ap.to_dict()
        self.game.save.save()
        from menu_scene import MenuScene
        self.game.change_scene(MenuScene(self.game))

    def on_key(self, key):
        if key == "escape":
            self.done()
        elif key == "left":
            self.pick_preset(-1)
        elif key == "right":
            self.pick_preset(1)

    def on_click(self, x, y):
        for field, k, col, sx, sy in self.swatches:
            if math.hypot(x - sx, y - sy) <= 13:
                setattr(self.ap, field, k)
                self.game.sound.play("click")
                return True
        return super().on_click(x, y)

    def update(self, dt):
        self.t += dt

    def draw(self, c):
        draw_gradient(c, "#1d2b4a", "#3a6a5a")
        shadow_text(c, W / 2, 28, "ВИБІР ПЕРСОНАЖА", 28, "#ffe066")
        # вітрина
        c.create_rectangle(40, 70, 430, 475, fill="#a8dcf0", outline="#0d1a0d", width=4)
        c.create_rectangle(44, 405, 426, 471, fill="#4fae3c", outline="")
        c.create_rectangle(44, 440, 426, 471, fill="#6b4a2b", outline="")
        mx = self.game.mouse[0]
        facing = 1 if mx > 235 else -1
        bob = abs(math.sin(self.t * 2.5)) * 5
        CharacterRenderer.draw(c, self.ap, 235, 445 - bob, 5.2, facing, None, 0.0)
        shadow_text(c, 235, 485, "Персонаж дивиться за мишкою", 11, "white")
        # готові персонажі
        shadow_text(c, 470, 62, "Готові персонажі:", 12, "#d8f0ff", "w")
        shadow_text(c, 688, 87, PRESETS[self.preset][0], 20, "#ffe066")
        # параметри
        for field, label, kind in self.ROWS:
            y = self.row_y[field]
            shadow_text(c, 470, y + 15, label, 12, "#d8f0ff", "w")
            if kind == "cycle":
                name = FIELDS[field][getattr(self.ap, field)][1]
                shadow_text(c, 753, y + 15, name, 14, "white")
        for field, k, col, sx, sy in self.swatches:
            sel = getattr(self.ap, field) == k
            c.create_oval(sx - 12, sy - 12, sx + 12, sy + 12, fill=col,
                          outline="#ffffff" if sel else "#222222", width=4 if sel else 2)
        self.draw_buttons(c)
