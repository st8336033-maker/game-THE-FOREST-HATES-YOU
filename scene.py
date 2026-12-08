class Scene:
    """Базовий клас екрана (меню, вибір рівня, гра...)."""

    def __init__(self, game):
        self.game = game
        self.buttons = []

    def on_enter(self):
        pass

    def update(self, dt):
        pass

    def draw(self, c):
        pass

    def on_key(self, key):
        pass

    def on_click(self, x, y):
        for b in self.buttons:
            if b.enabled and b.contains(x, y):
                self.game.sound.play("click")
                b.click()
                return True
        return False

    def draw_buttons(self, c):
        for b in self.buttons:
            b.draw(c, self.game.mouse)
