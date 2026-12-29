import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame

from lumen.config import (
    FPS,
    PROTOTYPE_MAP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPRITE_HEIGHT,
    SPRITE_WIDTH,
)
from lumen.graphics.camera import Camera
from lumen.input import read_intent
from lumen.modules.entities.player import Player
from lumen.modules.world.map import Map

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
clock = pygame.time.Clock()

camera = Camera(SCREEN_WIDTH, SCREEN_HEIGHT)
hero = Player(SPRITE_WIDTH, SPRITE_HEIGHT)
game_map = Map(PROTOTYPE_MAP)

gameRunning = True
while gameRunning:

    dt = min(clock.tick(FPS) / 1000, 0.05)

    events = pygame.event.get()
    if any(event.type == pygame.QUIT for event in events):
        gameRunning = False

    intent = read_intent(events)
    if intent.toggle_lantern:
        hero.LanternEquiping()

    screen.fill((0, 0, 0))

    # Update the player
    hero.UpdatePlayer(dt, game_map.tmxData, game_map.collisions, intent.move)

    # Update the camera
    camera.UpdateCamera(hero)

    # Draw the map
    game_map.DrawMap(screen, camera, hero)

    # Draw the map collisions for debug
    # game_map.DrawCollisions(screen, camera)

    # Draw the player
    hero.DrawPlayer(screen, camera)

    pygame.display.flip()

pygame.quit()