import json
import os


class SaveManager:
    """Зберігає зовнішність, пройдені рівні та рекорди у savegame.json."""
    FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "savegame.json")

    def __init__(self):
        self.data = {"unlocked": 1, "best": {}, "appearance": None}
        self.load()

    def load(self):
        try:
            with open(self.FILE, "r", encoding="utf-8") as f:
                self.data.update(json.load(f))
        except (OSError, ValueError):
            pass

    def save(self):
        try:
            with open(self.FILE, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
        except OSError:
            pass

    def best(self, level_index):
        return self.data["best"].get(str(level_index), 0)

    def record(self, level_index, score, total_levels):
        if score > self.best(level_index):
            self.data["best"][str(level_index)] = score
        self.data["unlocked"] = max(self.data["unlocked"], min(level_index + 2, total_levels))
        self.save()
