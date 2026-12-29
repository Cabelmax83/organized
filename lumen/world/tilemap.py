"""Données d'une carte Tiled : sol, props et collisions (aucun rendu écran)."""
from dataclasses import dataclass
from pathlib import Path

import pygame
import pytmx


@dataclass(frozen=True)
class WorldSprite:
    image: pygame.Surface
    x: float
    y: float
    sort_y: float
    render_scale: float = 1.0


class Tilemap:
    def __init__(self, tmx_path):
        self.path = Path(tmx_path)
        self.tmx_data = pytmx.load_pygame(str(self.path))
        self.width = self.tmx_data.width * self.tmx_data.tilewidth
        self.height = self.tmx_data.height * self.tmx_data.tileheight
        self.ground_items = []
        self.sprites = []
        self.collisions = []
        self._load_layers()
        self._load_collisions()

    def _load_layers(self):
        tile_width = self.tmx_data.tilewidth
        tile_height = self.tmx_data.tileheight

        for layer in self.tmx_data.visible_layers:
            layer_name = layer.name.lower()

            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    if not gid:
                        continue
                    image = self.tmx_data.get_tile_image_by_gid(gid)
                    if image is None:
                        continue
                    px = x * tile_width
                    py = y * tile_height
                    if layer_name == "props":
                        self.sprites.append(
                            WorldSprite(image, px, py, sort_y=py + tile_height)
                        )
                    else:
                        self.ground_items.append((image, (px, py)))

            elif isinstance(layer, pytmx.TiledObjectGroup):
                if layer_name == "shadows":
                    for obj in layer:
                        if obj.image:
                            self.ground_items.append((obj.image, (obj.x, obj.y)))
                elif layer_name in {"props", "nature", "decals"}:
                    for obj in layer:
                        if not obj.image:
                            continue
                        image = obj.image
                        x = obj.x - image.get_width() / 2
                        y = obj.y - image.get_height()
                        self.sprites.append(WorldSprite(image, x, y, sort_y=obj.y))

    def _load_collisions(self):
        collision_layer = None
        for layer in self.tmx_data.layers:
            if (
                isinstance(layer, pytmx.TiledObjectGroup)
                and layer.name.lower() == "collisions"
            ):
                collision_layer = layer
                break
        if collision_layer is None:
            raise ValueError(f"Calque 'collisions' introuvable dans {self.path}")

        for obj in collision_layer:
            self.collisions.append(
                pygame.Rect(
                    round(obj.x),
                    round(obj.y),
                    round(obj.width),
                    round(obj.height),
                )
            )
