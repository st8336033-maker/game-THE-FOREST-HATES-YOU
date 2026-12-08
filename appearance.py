import random

FACES = [("happy", "Щасливий"), ("angry", "Злий"), ("sad", "Сумний"),
         ("surprised", "Здивований"), ("cool", "Крутий"), ("wink", "Підморгує")]
OUTFITS = [("tshirt", "Футболка"), ("hoodie", "Худі"), ("stripes", "Тільняшка"),
           ("armor", "Броня"), ("cape", "Плащ"), ("lumberjack", "Лісоруб")]
HATS = [("none", "Без убору"), ("cap", "Кепка"), ("beanie", "Шапка"),
        ("wizard", "Чарівник"), ("helmet", "Шолом"), ("crown", "Корона"),
        ("captree", "Кепка-ялинка"), ("mushroom", "Гриб")]
SKINS = ["#ffdbac", "#f1c27d", "#e0ac69", "#c68642", "#8d5524", "#9bd18a", "#a9c6ff"]
OUTFIT_COLORS = ["#d94a4a", "#3d7be0", "#3fae5a", "#e8c93a", "#8e5bd6",
                 "#ee8a2b", "#e86aa8", "#39414d", "#eceff1", "#29a3f0"]
HAT_COLORS = ["#f2c230", "#d94a4a", "#3d7be0", "#3fae5a", "#8e5bd6",
              "#ee8a2b", "#39414d", "#eceff1", "#d8c7a0"]
HAIRS = ["#6b3f1d", "#1a1a1a", "#e8c25a", "#b8452a", "#9a9a9a", "#4a6fe0"]
GLASSES = [("none", "Без окулярів"), ("round", "Круглі"), ("shades", "Темні")]
EXTRAS = [("none", "Нічого"), ("backpack", "Рюкзак"), ("axe", "Сокира"), ("both", "Рюкзак + сокира")]

FIELDS = {"face": FACES, "outfit": OUTFITS, "outfit_color": OUTFIT_COLORS,
          "hat": HATS, "hat_color": HAT_COLORS, "skin": SKINS, "hair": HAIRS,
          "glasses": GLASSES, "extra": EXTRAS}

# Готові персонажі (індекси зі списків вище)
PRESETS = [
    ("Гравець", dict(face=0, outfit=5, outfit_color=9, hat=6, hat_color=8, skin=1, hair=0, glasses=1, extra=3)),
    ("Грибник", dict(face=5, outfit=5, outfit_color=9, hat=7, hat_color=1, skin=1, hair=0, glasses=1, extra=3)),
    ("Лицар", dict(face=1, outfit=3, outfit_color=0, hat=4, hat_color=7, skin=2, hair=1, glasses=0, extra=2)),
    ("Чарівник", dict(face=3, outfit=4, outfit_color=4, hat=3, hat_color=4, skin=0, hair=4, glasses=0, extra=0)),
    ("Король", dict(face=4, outfit=4, outfit_color=0, hat=5, hat_color=0, skin=3, hair=2, glasses=0, extra=0)),
    ("Хіпстер", dict(face=0, outfit=1, outfit_color=5, hat=2, hat_color=6, skin=0, hair=3, glasses=2, extra=1)),
]


class Appearance:
    """Дані про зовнішність персонажа (індекси в списках вище)."""

    def __init__(self):
        self.apply(PRESETS[0][1])

    def apply(self, d):
        for k in FIELDS:
            setattr(self, k, d.get(k, 0))

    def cycle(self, field, step):
        n = len(FIELDS[field])
        setattr(self, field, (getattr(self, field) + step) % n)

    def randomize(self):
        for field, options in FIELDS.items():
            setattr(self, field, random.randrange(len(options)))

    def to_dict(self):
        return {k: getattr(self, k) for k in FIELDS}

    @classmethod
    def from_dict(cls, data):
        ap = cls()
        if isinstance(data, dict):
            for k, options in FIELDS.items():
                v = data.get(k)
                if isinstance(v, int) and 0 <= v < len(options):
                    setattr(ap, k, v)
        return ap
