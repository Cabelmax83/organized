import pygame

from lumen.config import ANIMATIONS_DIR, ANIMATION_SPECS
from lumen.graphics.animation import load_animations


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

        # Manage the player variables
        self.x = 100
        self.y = 200
        self.speed = 350
        self.spriteWidth, self.spriteHeight = spriteWidth, spriteHeight
        self.spriteWidthAdjusted, self.spriteHeightAdjusted = 32, 18
        self.rect = pygame.Rect(
            self.x + 26,
            self.y + 56,
            self.spriteWidthAdjusted,
            self.spriteHeightAdjusted
        )
        self.currentAnimation = "idle"
        self.direction = "south"
        self.clip = self.animations["idle"][self.direction]
        self.image = self.clip.image
        self.isHoldingLantern = False

    def UpdatePlayer(self, dt, tmxData, collisions, move):
        self.dx = move.x
        self.dy = move.y

        # Update player direction and animation state
        direction = _direction_from_move(move)
        if direction is not None:
            self.direction = direction
            self.currentAnimation = "run"
        elif self.isHoldingLantern:
            self.currentAnimation = "lantern_taking"
        else:
            self.currentAnimation = "idle"

        # Update the player Y-sorting
        self.sort_y = self.y + self.spriteHeight

        # Verifying the player collisions
        self.moveX = self.dx * self.speed * dt
        self.moveY = self.dy * self.speed * dt
        predictedRect = self.rect.copy()
        predictedRect.x += round(self.moveX)

        for rect in collisions:
            if predictedRect.colliderect(rect):
                self.moveX = 0
                break

        predictedRect = self.rect.copy()
        predictedRect.y += round(self.moveY)

        for rect in collisions:
            if predictedRect.colliderect(rect):
                self.moveY = 0
                break

        # Update the player position
        self.x += self.moveX
        self.y += self.moveY

        self.rect.x = round(self.x + 26)
        self.rect.y = round(self.y + 56)

        # Advance the current animation and pick its frame
        self.clip = self.animations[self.currentAnimation][self.direction]
        self.clip.update(dt)
        self.image = self.clip.image

    def LanternEquiping(self):
        # Catch when the player wants to take the lantern
        self.isHoldingLantern = not self.isHoldingLantern

    def DrawPlayer(self, screen, camera):
        self.image, self.position = camera.Apply((self.x, self.y), self.image)
        screen.blit(self.image, self.position)