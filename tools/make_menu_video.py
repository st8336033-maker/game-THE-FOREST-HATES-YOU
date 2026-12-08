"""Перетворює відео для меню на послідовність PNG-кадрів (Tkinter не вміє грати відео).
Потрібні: ffmpeg у PATH, Pillow, numpy.
Запуск:  python tools/make_menu_video.py [шлях_до_відео.mp4]
Кадри йдуть в assets/menu_video/frame_000.png ...
Кінець відео плавно «розчиняється» в початок, щоб петля не смикалась."""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "source", "menu_video.mp4")
OUT = os.path.join(ROOT, "assets", "menu_video")
FPS = 10          # кадрів на секунду (у грі теж має бути 10, див. menu_scene.py)
FADE = 15         # скільки кадрів триває плавний перехід кінця в початок
W, H = 960, 560

tmp = tempfile.mkdtemp()
raw, blend = os.path.join(tmp, "raw"), os.path.join(tmp, "blend")
os.makedirs(raw), os.makedirs(blend)
subprocess.check_call(["ffmpeg", "-v", "error", "-i", SRC, "-vf", f"fps={FPS},scale=-2:{H},crop={W}:{H}",
                       os.path.join(raw, "r_%03d.png")])
files = sorted(glob.glob(os.path.join(raw, "r_*.png")))
frames = [np.asarray(Image.open(f).convert("RGB")).astype(np.float32) for f in files]
T = len(frames)
out = []
for k in range(FADE):                                   # кінець -> початок
    a = (k + 1) / (FADE + 1)
    out.append(frames[T - FADE + k] * (1 - a) + frames[k] * a)
out += frames[FADE:T - FADE]
for i, fr in enumerate(out):
    Image.fromarray(fr.clip(0, 255).astype(np.uint8)).save(os.path.join(blend, f"b_{i:03d}.png"))
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)
vf = "split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4"
subprocess.check_call(["ffmpeg", "-v", "error", "-framerate", str(FPS), "-i", os.path.join(blend, "b_%03d.png"),
                       "-vf", vf, os.path.join(OUT, "frame_%03d.png"), "-start_number", "0"])
shutil.rmtree(tmp)
print("кадрів:", len(out))
