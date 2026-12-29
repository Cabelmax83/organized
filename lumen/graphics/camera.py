"""Caméra : suivi lissé, bornes du monde et conversion monde → écran."""
import math

import pygame


class Camera:
    def __init__(self, width, height, zoom, smoothing=6.3):
        self.width = width
        self.height = height
        self.zoom = zoom
        self.smoothing = smoothing
        self.offset = pygame.Vector2(0.0, 0.0)

    def update(self, target, dt, world_size=None):
        """Centre la caméra sur target (point monde) et la borne au monde."""
        view_width = self.width / self.zoom
        view_height = self.height / self.zoom

        target_x = target.x - view_width / 2
        target_y = target.y - view_height / 2

        max_x = 0.0
        max_y = 0.0
        if world_size is not None:
            max_x = max(0.0, world_size[0] - view_width)
            max_y = max(0.0, world_size[1] - view_height)
            target_x = min(max(target_x, 0.0), max_x)
            target_y = min(max(target_y, 0.0), max_y)

        blend = 1.0 - math.exp(-self.smoothing * dt)
        self.offset.x += (target_x - self.offset.x) * blend
        self.offset.y += (target_y - self.offset.y) * blend

        if world_size is not None:
            self.offset.x = min(max(self.offset.x, 0.0), max_x)
            self.offset.y = min(max(self.offset.y, 0.0), max_y)

    def world_to_screen(self, position):
        """Convertit un point monde en coordonnées écran (sans redimensionner)."""
        return (pygame.Vector2(position) - self.offset) * self.zoom

    def rect_to_screen(self, rect):
        """Convertit un rectangle monde en rectangle écran."""
        position = self.world_to_screen(rect.topleft)
        return pygame.Rect(
            round(position.x),
            round(position.y),
            max(1, round(rect.width * self.zoom)),
            max(1, round(rect.height * self.zoom)),
        )
