from settings import W, H, FONT
from scene import Scene
from button import Button
from levels_data import LEVELS
from utils import draw_gradient, shadow_text


class LevelSelectScene(Scene):
    def on_enter(self):
        self.buttons = [Button(40, 490, 180, 50, "Назад", self.back, 18, "#8f3b3b")]
        unlocked = self.game.save.data["unlocked"]
        self.cards = []
        for i, lv in enumerate(LEVELS):
            x = 38 + (i % 4) * 225
            y = 120 + (i // 4) * 185
            ok = i < unlocked
            text = f"{i + 1}\n{lv['name']}" if ok else f"{i + 1}\nзаблоковано"
            self.buttons.append(Button(x, y, 208, 150, text, (lambda n=i: self.start(n)) if ok else None,
                                       20, "#3d7a3d" if ok else "#444444", ok))
            self.cards.append((x, y, i, ok))

    def start(self, i):
        from game_scene import GameScene
        self.game.change_scene(GameScene(self.game, i))

    def back(self):
        from menu_scene import MenuScene
        self.game.change_scene(MenuScene(self.game))

    def on_key(self, key):
        if key == "escape":
            self.back()

    def draw(self, c):
        draw_gradient(c, "#12263a", "#2f6a4a")
        shadow_text(c, W / 2, 55, "ОБЕРИ РІВЕНЬ", 34, "#ffe066")
        self.draw_buttons(c)
        for x, y, i, ok in self.cards:
            if ok:
                best = self.game.save.best(i)
                shadow_text(c, x + 104, y + 126, f"Рекорд: {best}", 12, "#ffe9a0")
