import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

from lumen.config import (
    CAMERA_ZOOM,
    FPS,
    PLAYER_RENDER_SCALE,
    PROTOTYPE_MAP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPRITE_HEIGHT,
    SPRITE_WIDTH,
)
from lumen.graphics.camera import Camera
from lumen.input import read_intent
from lumen.modules.entities.player import Player
from lumen.world.renderer import Renderer
from lumen.world.tilemap import Tilemap

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

tilemap = Tilemap(PROTOTYPE_MAP)
camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT, CAMERA_ZOOM)
renderer = Renderer(tilemap)
hero = Player(SPRITE_WIDTH, SPRITE_HEIGHT)

gameRunning = True
while gameRunning:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    events = pygame.event.get()
    if any(event.type == pygame.QUIT for event in events):
        gameRunning = False

    intent = read_intent(events)
    if intent.toggle_lantern:
        hero.LanternEquiping()

    hero.UpdatePlayer(dt, tilemap.collisions, intent.move)

    target = pygame.Vector2(
        hero.x + hero.spriteWidth * PLAYER_RENDER_SCALE / 2,
        hero.y + hero.spriteHeight * PLAYER_RENDER_SCALE / 2,
    )
    camera.update(target, dt, (tilemap.width, tilemap.height))

    screen.fill((0, 0, 0))
    renderer.draw(screen, camera, [hero])
    # renderer.draw_collisions(screen, camera)

    pygame.display.flip()

pygame.quit()
