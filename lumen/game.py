"""Boucle de jeu LUMEN : assemble monde, joueur, caméra et rendu."""
import pygame

from lumen.config import (
    CAMERA_ZOOM,
    FPS,
    PROTOTYPE_MAP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)
from lumen.entities.player import Player
from lumen.graphics.camera import Camera
from lumen.input import read_intent
from lumen.world.renderer import Renderer
from lumen.world.tilemap import Tilemap


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("LUMEN")
        self.clock = pygame.time.Clock()
        self.tilemap = Tilemap(PROTOTYPE_MAP)
        self.camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT, CAMERA_ZOOM)
        self.renderer = Renderer(self.tilemap)
        self.hero = Player()
        self.running = False

    def run(self):
        self.running = True
        try:
            while self.running:
                dt = min(self.clock.tick(FPS) / 1000, 0.05)
                events = pygame.event.get()
                if any(event.type == pygame.QUIT for event in events):
                    self.running = False
                self.update(dt, read_intent(events))
                self.draw()
        finally:
            pygame.quit()

    def update(self, dt, intent):
        if intent.toggle_lantern:
            self.hero.toggle_lantern()
        self.hero.update(dt, self.tilemap.collisions, intent.move)
        self.camera.update(
            self.hero.center, dt, (self.tilemap.width, self.tilemap.height)
        )

    def draw(self):
        self.screen.fill((0, 0, 0))
        self.renderer.draw(self.screen, self.camera, [self.hero])
        # self.renderer.draw_collisions(self.screen, self.camera)
        pygame.display.flip()


def main():
    Game().run()
