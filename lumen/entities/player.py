"""Le joueur : position, déplacement, collisions et animation."""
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
    SPRITE_HEIGHT,
    SPRITE_WIDTH,
)
from lumen.entities.lantern import Lantern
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


class Player:
    def __init__(self, sprite_width=SPRITE_WIDTH, sprite_height=SPRITE_HEIGHT):
        self.animations = load_animations(
            ANIMATIONS_DIR, sprite_width, sprite_height, ANIMATION_SPECS
        )
        self.lantern = Lantern()

        self.x = PLAYER_START_X
        self.y = PLAYER_START_Y
        self.speed = PLAYER_SPEED
        self.sprite_width = sprite_width
        self.sprite_height = sprite_height
        self.render_scale = PLAYER_RENDER_SCALE
        self.rect = pygame.Rect(
            round(self.x + PLAYER_HITBOX_OFFSET_X),
            round(self.y + PLAYER_HITBOX_OFFSET_Y),
            PLAYER_HITBOX_WIDTH,
            PLAYER_HITBOX_HEIGHT,
        )
        self.current_animation = "idle"
        self.direction = "south"
        self.clip = self.animations["idle"][self.direction]
        self.image = self.clip.image

    @property
    def center(self) -> pygame.Vector2:
        """Point monde sur lequel la caméra se centre."""
        return pygame.Vector2(
            self.x + self.sprite_width * self.render_scale / 2,
            self.y + self.sprite_height * self.render_scale / 2,
        )

    @property
    def sort_y(self) -> float:
        """Ordonne le joueur parmi les props (bas du sprite en monde)."""
        return self.y + self.sprite_height * self.render_scale

    def update(self, dt, collisions, move):
        direction = _direction_from_move(move)
        if direction is not None:
            self.direction = direction
            self.current_animation = "run"
        elif self.lantern.equipped:
            self.current_animation = "lantern_taking"
        else:
            self.current_animation = "idle"

        move_x = move.x * self.speed * dt
        move_y = move.y * self.speed * dt
        move_x, move_y = resolve_move(self.rect, move_x, move_y, collisions)

        self.x += move_x
        self.y += move_y
        self.rect.x = round(self.x + PLAYER_HITBOX_OFFSET_X)
        self.rect.y = round(self.y + PLAYER_HITBOX_OFFSET_Y)

        self.clip = self.animations[self.current_animation][self.direction]
        self.clip.update(dt)
        self.image = self.clip.image

    def toggle_lantern(self):
        """Prend ou range la lanterne ; rejoue la prise si on la reprend."""
        if self.lantern.toggle():
            for clip in self.animations["lantern_taking"].values():
                clip.reset()
