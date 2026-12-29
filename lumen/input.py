"""Traduction des entrées clavier en intentions de jeu."""
from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class Intent:
    move: pygame.Vector2
    toggle_lantern: bool = False


def movement_from_keys(keys) -> pygame.Vector2:
    dx = int(keys[pygame.K_d]) - int(keys[pygame.K_q])
    dy = int(keys[pygame.K_s]) - int(keys[pygame.K_z])
    move = pygame.Vector2(dx, dy)
    if move.length_squared() > 0:
        move = move.normalize()
    return move


def read_intent(events) -> Intent:
    toggle_lantern = any(
        event.type == pygame.KEYDOWN and event.key == pygame.K_f
        for event in events
    )
    return Intent(
        move=movement_from_keys(pygame.key.get_pressed()),
        toggle_lantern=toggle_lantern,
    )