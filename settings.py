"""Константи гри."""
W, H = 960, 560          # розмір вікна
TILE = 40                # розмір однієї клітинки рівня
ROWS = H // TILE         # 14 рядків
ZONE_COLS = 20           # ширина однієї «зони» рівня в клітинках
PLANK_H = 18             # висота дощок-платформ

GRAVITY = 1800.0
MOVE_SPEED = 255.0
JUMP_SPEED = 640.0
STEP = 1 / 120           # крок фізики

START_LIVES = 5
MAX_LIVES = 7
FONT = "Arial"

JUMP_KEYS = {"w", "up", "space"}

# Вертикальні зміщення шарів паралакса (мають збігатися з tools/make_assets.py)
LAYER_Y0 = {"far": 140, "mid": 240, "near": 200}
LAYER_SPEED = {"far": 0.08, "mid": 0.2, "near": 0.4}
