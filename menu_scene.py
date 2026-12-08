import glob
import os
import random
import tkinter as tk
from settings import W, H
from scene import Scene
from button import Button
from trees import draw_tree_art
from character_renderer import CharacterRenderer
from utils import draw_gradient, shadow_text

VIDEO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "menu_video")
VIDEO_FPS = 10          # має збігатися з FPS у tools/make_menu_video.py


class MenuScene(Scene):
    """Головний екран: зациклене відео на фоні, кнопки та персонаж.
    Tkinter не грає відео, тому відео — це послідовність PNG-кадрів (assets/menu_video)."""

    def on_enter(self):
        self.t = 0.0
        self.buttons = [
            Button(360, 255, 240, 56, "ГРАТИ", self.play, 24),
            Button(360, 325, 240, 56, "ПЕРСОНАЖ", self.customize, 24, "#3b5f8f"),
            Button(360, 395, 240, 56, "ВИХІД", self.game.quit, 24, "#8f3b3b"),
        ]
        self.frames = sorted(glob.glob(os.path.join(VIDEO_DIR, "frame_*.png")))
        self.idx = -1
        self.img = None
        self.pending = {}
        rng = random.Random(7)                      # запасний фон, якщо кадрів немає
        self.trees = [(x, rng.randint(230, 340)) for x in (40, 175, 300, 500, 650, 790, 915)]

    # ---- відео ----
    def _load(self, i):
        try:
            return tk.PhotoImage(file=self.frames[i])
        except tk.TclError:
            return None

    def _advance_video(self):
        n = len(self.frames)
        idx = int(self.t * VIDEO_FPS) % n
        if idx != self.idx:                          # настав час нового кадру
            self.idx = idx
            self.img = self.pending.pop(idx, None) or self._load(idx)
            self.pending.clear()
        else:                                        # решту часу готуємо наступний кадр
            nxt = (idx + 1) % n
            if nxt not in self.pending:
                self.pending[nxt] = self._load(nxt)

    def play(self):
        from level_select_scene import LevelSelectScene
        self.game.change_scene(LevelSelectScene(self.game))

    def customize(self):
        from customize_scene import CustomizeScene
        self.game.change_scene(CustomizeScene(self.game))

    def update(self, dt):
        self.t += dt
        if self.frames:
            self._advance_video()

    def draw(self, c):
        mx, my = self.game.mouse
        if self.frames and self.img:
            c.create_image(0, 0, image=self.img, anchor="nw")
        else:
            self._draw_fallback(c, mx, my)
        self.draw_buttons(c)
        face_dir = 1 if mx > 150 else -1
        CharacterRenderer.draw(c, self.game.appearance, 150, H - 20, 3.2, face_dir)
        shadow_text(c, W - 15, H - 12, "M — вимкнути/увімкнути звук", 11, "#bfe0b8", "e", False)

    def _draw_fallback(self, c, mx, my):
        """Старий фон (без відео): дерева, що стежать за мишкою, і заголовок."""
        draw_gradient(c, "#0b1a14", "#23503a")
        for x, h in self.trees:
            look = (max(-1, min(1, (mx - x) / 200)), max(-1, min(1, (my - (H - h * 0.5)) / 200)))
            draw_tree_art(c, x, H - 25, h, "#2a1a10", "#1f6b34", "#154a24", {"look": look, "mood": "angry"})
        c.create_rectangle(0, H - 30, W, H, fill="#1a3a22", outline="")
        c.create_rectangle(0, H - 30, W, H - 24, fill="#3f9a3a", outline="")
        shadow_text(c, W / 2, 95, "ЛІС ТЕБЕ", 56, "#ffe066")
        shadow_text(c, W / 2, 160, "НЕНАВИДИТЬ", 56, "#ff6a5a")
