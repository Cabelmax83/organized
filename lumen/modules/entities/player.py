import pygame

from lumen.config import (
    ANIMATIONS_DIR,
    ANIMATION_SPECS,
    PLAYER_HITBOX_HEIGHT,
    PLAYER_HITBOX_OFFSET_X,
    PLAYER_HITBOX_OFFSET_Y,
    PLAYER_HITBOX_WIDTH,
    PLAYER_RENDER_SCALE,
    PLAYER_SPEED,
    PLAYER_START_X,
    PLAYER_START_Y,
)
from lumen.graphics.animation import load_animations
from lumen.world.collision import resolve_move


def _direction_from_move(move):
    if move.x == 0 and move.y == 0:
        return None
    horizontal = "east" if move.x > 0 else "west" if move.x < 0 else ""
    vertical = "south" if move.y > 0 else "north" if move.y < 0 else ""
    if horizontal and vertical:
        return f"{vertical}_{horizontal}"
    return horizontal or vertical


class Player():
    def __init__(self, spriteWidth, spriteHeight):
        self.animations = load_animations(
            ANIMATIONS_DIR, spriteWidth, spriteHeight, ANIMATION_SPECS
        )

        self.x = PLAYER_START_X
        self.y = PLAYER_START_Y
        self.speed = PLAYER_SPEED
        self.spriteWidth, self.spriteHeight = spriteWidth, spriteHeight
        self.render_scale = PLAYER_RENDER_SCALE
        self.rect = pygame.Rect(
            round(self.x + PLAYER_HITBOX_OFFSET_X),
            round(self.y + PLAYER_HITBOX_OFFSET_Y),
            PLAYER_HITBOX_WIDTH,
            PLAYER_HITBOX_HEIGHT,
        )
        self.currentAnimation = "idle"
        self.direction = "south"
        self.clip = self.animations["idle"][self.direction]
        self.image = self.clip.image
        self.isHoldingLantern = False

    def UpdatePlayer(self, dt, collisions, move):
        dx = move.x
        dy = move.y

        direction = _direction_from_move(move)
        if direction is not None:
            self.direction = direction
            self.currentAnimation = "run"
        elif self.isHoldingLantern:
            self.currentAnimation = "lantern_taking"
        else:
            self.currentAnimation = "idle"

        self.sort_y = self.y + self.spriteHeight * self.render_scale

        move_x = dx * self.speed * dt
        move_y = dy * self.speed * dt
        move_x, move_y = resolve_move(self.rect, move_x, move_y, collisions)

        self.x += move_x
        self.y += move_y
        self.rect.x = round(self.x + PLAYER_HITBOX_OFFSET_X)
        self.rect.y = round(self.y + PLAYER_HITBOX_OFFSET_Y)

        self.clip = self.animations[self.currentAnimation][self.direction]
        self.clip.update(dt)
        self.image = self.clip.image

    def LanternEquiping(self):
        self.isHoldingLantern = not self.isHoldingLantern
