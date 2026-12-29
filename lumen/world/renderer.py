"""Rendu du monde : sol pré-rendu, props et entités triés par Y."""
import pygame


class Renderer:
    def __init__(self, tilemap):
        self.tilemap = tilemap
        self._ground = pygame.Surface(
            (tilemap.width, tilemap.height), pygame.SRCALPHA
        )
        for image, (x, y) in tilemap.ground_items:
            self._ground.blit(image, (round(x), round(y)))
        self._ground_scaled = None
        self._ground_zoom = None
        self._scaled_images = {}

    def draw(self, screen, camera, entities=()):
        self._draw_ground(screen, camera)

        drawables = list(self.tilemap.sprites) + list(entities)
        drawables.sort(key=lambda item: item.sort_y)

        for item in drawables:
            scale = item.render_scale * camera.zoom
            image = self._scaled_image(item.image, scale)
            position = camera.world_to_screen((item.x, item.y))
            screen.blit(image, (round(position.x), round(position.y)))

    def _draw_ground(self, screen, camera):
        if self._ground_scaled is None or self._ground_zoom != camera.zoom:
            size = (
                max(1, round(self._ground.get_width() * camera.zoom)),
                max(1, round(self._ground.get_height() * camera.zoom)),
            )
            self._ground_scaled = pygame.transform.scale(self._ground, size)
            self._ground_zoom = camera.zoom

        position = camera.world_to_screen((0, 0))
        screen.blit(self._ground_scaled, (round(position.x), round(position.y)))

    def _scaled_image(self, image, scale):
        width = max(1, round(image.get_width() * scale))
        height = max(1, round(image.get_height() * scale))
        key = (image, width, height)
        if key not in self._scaled_images:
            self._scaled_images[key] = pygame.transform.scale(image, (width, height))
        return self._scaled_images[key]

    def draw_collisions(self, screen, camera):
        for rect in self.tilemap.collisions:
            pygame.draw.rect(screen, (0, 0, 255), camera.rect_to_screen(rect), 2)
