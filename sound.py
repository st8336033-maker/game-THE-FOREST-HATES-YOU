"""Звуки гри. Файли .wav генеруються самі в assets/sounds/ (якщо їх там немає).
Хочеш свої звуки — просто поклади .wav з такою ж назвою в assets/sounds/."""
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import wave

RATE = 22050
BASE = os.path.dirname(os.path.abspath(__file__))
SOUND_DIR = os.path.join(BASE, "assets", "sounds")

# (частота_початок, частота_кінець, тривалість, форма, гучність)
RECIPES = {
    "jump": [(280, 720, 0.16, "square", 0.25)],
    "coin": [(988, 988, 0.06, "square", 0.22), (1319, 1319, 0.14, "square", 0.22)],
    "heart": [(523, 523, 0.08, "sine", 0.35), (659, 659, 0.08, "sine", 0.35),
              (784, 784, 0.08, "sine", 0.35), (1047, 1047, 0.18, "sine", 0.35)],
    "hurt": [(300, 90, 0.28, "square", 0.3), (0, 0, 0.1, "noise", 0.25)],
    "death": [(520, 70, 0.7, "square", 0.3)],
    "throw": [(0, 0, 0.14, "noise", 0.18)],
    "chop": [(0, 0, 0.06, "noise", 0.35), (160, 90, 0.1, "square", 0.3)],
    "stomp": [(220, 520, 0.12, "square", 0.3)],
    "checkpoint": [(523, 523, 0.1, "sine", 0.35), (659, 659, 0.1, "sine", 0.35),
                   (784, 784, 0.2, "sine", 0.35)],
    "win": [(523, 523, 0.12, "sine", 0.35), (659, 659, 0.12, "sine", 0.35),
            (784, 784, 0.12, "sine", 0.35), (1047, 1047, 0.4, "sine", 0.35)],
    "lose": [(392, 392, 0.22, "square", 0.25), (330, 330, 0.22, "square", 0.25),
             (262, 262, 0.22, "square", 0.25), (196, 196, 0.5, "square", 0.25)],
    "click": [(800, 600, 0.04, "square", 0.2)],
}


def _render(segments):
    data = []
    phase = 0.0
    for f0, f1, dur, shape, vol in segments:
        n = int(RATE * dur)
        for i in range(n):
            t = i / max(1, n - 1)
            f = f0 + (f1 - f0) * t
            phase += 2 * math.pi * f / RATE
            if shape == "sine":
                v = math.sin(phase)
            elif shape == "square":
                v = 1.0 if math.sin(phase) >= 0 else -1.0
                v *= 0.6
            else:
                v = random.uniform(-1, 1)
            env = min(1.0, i / 80) * (1 - t) ** 0.7        # коротка атака + згасання
            data.append(int(max(-1, min(1, v * vol * env)) * 32767))
    return data


def _write_wav(path, samples):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", s) for s in samples))


class SoundManager:
    def __init__(self):
        self.enabled = True
        self.paths = {}
        try:
            os.makedirs(SOUND_DIR, exist_ok=True)
            for name, rec in RECIPES.items():
                path = os.path.join(SOUND_DIR, name + ".wav")
                if not os.path.exists(path):
                    _write_wav(path, _render(rec))
                self.paths[name] = path
        except OSError:
            self.enabled = False

    def toggle(self):
        self.enabled = not self.enabled
        return self.enabled

    def play(self, name):
        path = self.paths.get(name)
        if not self.enabled or not path:
            return
        try:
            if sys.platform.startswith("win"):
                import winsound
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys.platform == "darwin":
                subprocess.Popen(["afplay", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                for player in ("paplay", "aplay"):
                    if shutil.which(player):
                        subprocess.Popen([player, path], stdout=subprocess.DEVNULL,
                                         stderr=subprocess.DEVNULL)
                        break
        except Exception:
            pass
