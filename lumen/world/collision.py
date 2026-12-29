"""Résolution des collisions AABB, axe par axe (sans entité ni rendu)."""
import pygame


def resolve_move(rect, dx, dy, obstacles):
    """Retourne le déplacement (dx, dy) autorisé par les obstacles."""
    allowed_x = dx
    allowed_y = dy

    if allowed_x != 0:
        probe = rect.copy()
        probe.x += round(allowed_x)
        for obstacle in obstacles:
            if probe.colliderect(obstacle):
                allowed_x = 0.0
                break

    if allowed_y != 0:
        probe = rect.copy()
        probe.y += round(allowed_y)
        for obstacle in obstacles:
            if probe.colliderect(obstacle):
                allowed_y = 0.0
                break

    return allowed_x, allowed_y
