import time
import tkinter as tk
import pixel_font
from settings import W, H
from save_manager import SaveManager
from appearance import Appearance
from levels_data import LEVELS
from sound import SoundManager
from assets import Assets, set_instance

# Українська розкладка -> англійські клавіші керування
CYR = {"ф": "a", "в": "d", "ц": "w", "і": "s", "ы": "s", "з": "p", "к": "r"}


class Game:
    """Головний клас: вікно Tk, цикл гри, ввід та перемикання екранів."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Ліс тебе ненавидить")
        self.root.resizable(False, False)
        self.canvas = tk.Canvas(self.root, width=W, height=H, highlightthickness=0, bg="black")
        self.canvas.pack()
        self.save = SaveManager()
        self.appearance = Appearance.from_dict(self.save.data.get("appearance"))
        self.sound = SoundManager()
        self.assets = Assets()
        set_instance(self.assets)
        self.keys, self.pressed = set(), set()
        self.mouse = (W // 2, H // 2)
        self._release_jobs = {}
        self.scene = None

        self.root.bind("<KeyPress>", self._on_press)
        self.root.bind("<KeyRelease>", self._on_release)
        self.canvas.bind("<Button-1>", lambda e: self.scene.on_click(e.x, e.y))
        self.canvas.bind("<Motion>", self._on_motion)
        self.root.protocol("WM_DELETE_WINDOW", self.quit)

        from menu_scene import MenuScene
        self.change_scene(MenuScene(self))
        self.last = time.perf_counter()

    # ---- ввід ----
    def _key(self, ev):
        ch = ev.char.lower() if ev.char else ""
        if len(ch) == 1 and ch in CYR:
            return CYR[ch]
        return ev.keysym.lower()

    def _on_press(self, ev):
        k = self._key(ev)
        job = self._release_jobs.pop(k, None)
        if job:
            self.root.after_cancel(job)       # автоповтор клавіші — не відпускання
        if k == "m" and k not in self.keys:
            self.sound.toggle()
        if k not in self.keys:
            self.keys.add(k)
            self.pressed.add(k)
            self.scene.on_key(k)

    def _on_release(self, ev):
        k = self._key(ev)
        if k not in self._release_jobs:
            self._release_jobs[k] = self.root.after(30, lambda: self._finish_release(k))

    def _finish_release(self, k):
        self._release_jobs.pop(k, None)
        self.keys.discard(k)

    def _on_motion(self, ev):
        self.mouse = (ev.x, ev.y)

    # ---- цикл ----
    def change_scene(self, scene):
        self.scene = scene
        scene.on_enter()

    def tick(self):
        now = time.perf_counter()
        dt = min(now - self.last, 0.05)
        self.last = now
        self.scene.update(dt)
        self.pressed.clear()
        self.canvas.delete("all")
        pixel_font.trim_cache()
        self.scene.draw(self.canvas)
        self.root.after(16, self.tick)

    def run(self):
        self.root.focus_force()
        self.tick()
        self.root.mainloop()

    def quit(self):
        self.root.destroy()
