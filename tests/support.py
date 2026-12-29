"""Aides communes aux tests : Pygame sans fenêtre et faux clavier."""
import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame


class FakeKeys:
    """Remplace pygame.key.get_pressed() dans les tests."""

    def __init__(self, *pressed):
        self.pressed = set(pressed)

    def __getitem__(self, key):
        return key in self.pressed


def ensure_display(size=(800, 600)):
    """Initialise Pygame et une surface d'affichage (factice en test)."""
    if not pygame.get_init():
        pygame.init()
    surface = pygame.display.get_surface()
    if surface is None or surface.get_size() != size:
        pygame.display.set_mode(size)
