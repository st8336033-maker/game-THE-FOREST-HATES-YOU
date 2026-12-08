import math
from settings import GRAVITY, MOVE_SPEED, JUMP_SPEED, JUMP_KEYS
from character_renderer import CharacterRenderer


class Player:
    def __init__(self, appearance, x, y):
        self.appearance = appearance
        self.x, self.y = x, y
        self.w, self.h = 26, 44
        self.vx = self.vy = 0.0
        self.on_ground = False
        self.facing = 1
        self.coyote = 0.0
        self.jump_buf = 0.0
        self.invuln = 0.0
        self.hurt = 0.0
        self.phase = 0.0
        self.axe_cd = 0.0
        self.jumped = False

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def rect(self):
        return (self.x, self.y, self.w, self.h)

    def update(self, dt, keys, pressed, level):
        left = bool(keys & {"a", "left"})
        right = bool(keys & {"d", "right"})
        move = (1 if right else 0) - (1 if left else 0)
        rate = 16 if self.on_ground else 9
        if self.hurt > 0:
            rate = 1.5
        self.vx += (move * MOVE_SPEED - self.vx) * min(1.0, rate * dt)
        if move and self.hurt <= 0:
            self.facing = move

        if pressed & JUMP_KEYS:
            self.jump_buf = 0.13
        self.coyote = 0.1 if self.on_ground else self.coyote - dt
        self.jump_buf -= dt
        if self.jump_buf > 0 and self.coyote > 0:
            self.vy = -JUMP_SPEED
            self.jump_buf = self.coyote = 0.0
            self.on_ground = False
            self.jumped = True
        if self.vy < 0 and not (keys & JUMP_KEYS):
            self.vy += GRAVITY * 1.5 * dt        # змінна висота стрибка
        self.vy = min(self.vy + GRAVITY * dt, 900)

        hit_x, landed, bonk = level.move(self, self.vx * dt, self.vy * dt)
        if hit_x:
            self.vx = 0.0
        self.on_ground = landed
        if landed or bonk:
            self.vy = 0.0
        if self.x < 0:
            self.x, self.vx = 0.0, 0.0
        if self.x > level.width - self.w:
            self.x, self.vx = level.width - self.w, 0.0

        if self.on_ground:
            self.phase += abs(self.vx) * dt * 0.06
        self.invuln = max(0.0, self.invuln - dt)
        self.hurt = max(0.0, self.hurt - dt)
        self.axe_cd = max(0.0, self.axe_cd - dt)

    def draw(self, c, cam):
        if self.invuln > 0 and int(self.invuln * 14) % 2 == 0:
            return
        face = "surprised" if self.hurt > 0 else None
        pose = "air" if not self.on_ground else ("walk" if abs(self.vx) > 25 else "idle")
        CharacterRenderer.draw(c, self.appearance, self.cx - cam, self.y + self.h, 1.0,
                               self.facing, face, self.phase, pose)
