import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import pygame

from tests.support import ensure_display
from lumen.config import PROTOTYPE_MAP
from lumen.graphics.camera import Camera
from lumen.world.collision import resolve_move
from lumen.world.renderer import Renderer
from lumen.world.tilemap import Tilemap, WorldSprite

TMX_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<map version="1.10" tiledversion="1.12.2" orientation="orthogonal" renderorder="right-down" width="4" height="3" tilewidth="16" tileheight="16" infinite="0" nextlayerid="2" nextobjectid="2">
 <objectgroup id="1" name="{layer_name}">
  <object id="1" x="16" y="32" width="24" height="12"/>
 </objectgroup>
</map>
"""


def setUpModule():
    ensure_display()


class CollisionTests(unittest.TestCase):
    def setUp(self):
        self.rect = pygame.Rect(0, 0, 10, 10)

    def test_free_move_is_allowed(self):
        self.assertEqual(resolve_move(self.rect, 5.0, -3.0, []), (5.0, -3.0))

    def test_blocked_axis_is_zeroed(self):
        obstacle = pygame.Rect(12, 0, 10, 10)
        self.assertEqual(
            resolve_move(self.rect, 5.0, 0.0, [obstacle]), (0.0, 0.0)
        )

    def test_moves_slide_along_obstacle(self):
        obstacle = pygame.Rect(12, 0, 10, 10)
        self.assertEqual(
            resolve_move(self.rect, 5.0, 5.0, [obstacle]), (0.0, 5.0)
        )

    def test_stops_before_obstacle_not_inside(self):
        obstacle = pygame.Rect(63, 100, 10, 20)
        rect = pygame.Rect(50, 102, 13, 7)
        for _ in range(120):
            dx, dy = resolve_move(rect, 2.0, 0.0, [obstacle])
            rect.x += round(dx)
            rect.y += round(dy)
        self.assertLessEqual(rect.right, obstacle.left)


class TilemapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tilemap = Tilemap(PROTOTYPE_MAP)

    def test_dimensions_and_counts(self):
        self.assertEqual(
            (self.tilemap.width, self.tilemap.height), (560, 464)
        )
        self.assertEqual(len(self.tilemap.ground_items), 1015)
        self.assertEqual(len(self.tilemap.sprites), 168)
        self.assertEqual(len(self.tilemap.collisions), 11)

    def test_sprites_expose_sort_y_and_image(self):
        for sprite in self.tilemap.sprites:
            self.assertIsInstance(sprite, WorldSprite)
            self.assertIsInstance(sprite.sort_y, (int, float))
            self.assertIsInstance(sprite.image, pygame.Surface)
            self.assertEqual(sprite.render_scale, 1.0)

    def test_collisions_are_rects(self):
        for rect in self.tilemap.collisions:
            self.assertIsInstance(rect, pygame.Rect)
            self.assertGreater(rect.width, 0)
            self.assertGreater(rect.height, 0)

    def test_collision_layer_is_case_insensitive(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "carte.tmx"
            path.write_text(TMX_TEMPLATE.format(layer_name="Collisions"), "utf-8")
            tilemap = Tilemap(path)

        self.assertEqual((tilemap.width, tilemap.height), (64, 48))
        self.assertEqual(tilemap.collisions, [pygame.Rect(16, 32, 24, 12)])

    def test_missing_collision_layer_raises(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "carte.tmx"
            path.write_text(TMX_TEMPLATE.format(layer_name="Sol"), "utf-8")
            with self.assertRaises(ValueError):
                Tilemap(path)


class RecordingScreen:
    """Écran factice qui retient l'ordre et la position des blits."""

    def __init__(self):
        self.blits = []

    def blit(self, image, position):
        self.blits.append((image, tuple(position)))


def _solid(color, size=(10, 10)):
    surface = pygame.Surface(size)
    surface.fill(color)
    return surface


class RendererTests(unittest.TestCase):
    def make_tilemap(self, sprites=()):
        return SimpleNamespace(
            width=20,
            height=20,
            ground_items=[],
            sprites=list(sprites),
            collisions=[],
        )

    def test_draw_sorts_props_and_entities_by_sort_y(self):
        red, green, blue = _solid((255, 0, 0)), _solid((0, 255, 0)), _solid((0, 0, 255))
        tilemap = self.make_tilemap(
            [
                WorldSprite(green, 0, 0, sort_y=30),
                WorldSprite(red, 0, 0, sort_y=10),
            ]
        )
        renderer = Renderer(tilemap)
        camera = Camera(200, 200, zoom=1.0)
        entity = WorldSprite(blue, 0, 0, sort_y=20)
        screen = RecordingScreen()

        renderer.draw(screen, camera, [entity])

        drawn_colors = [image.get_at((5, 5))[:3] for image, _ in screen.blits]
        # Premier blit : le sol pré-rendu ; ensuite props + entité triés.
        self.assertEqual(len(drawn_colors), 4)
        self.assertEqual(drawn_colors[1:], [(255, 0, 0), (0, 0, 255), (0, 255, 0)])

    def test_draw_applies_camera_zoom_and_render_scale(self):
        tilemap = self.make_tilemap()
        renderer = Renderer(tilemap)
        camera = Camera(200, 200, zoom=2.0)
        entity = WorldSprite(_solid((10, 20, 30)), 5.0, 7.0, sort_y=0.0, render_scale=0.5)
        screen = RecordingScreen()

        renderer.draw(screen, camera, [entity])

        image, position = screen.blits[1]
        self.assertEqual(image.get_size(), (10, 10))  # 10 * 0.5 * 2
        self.assertEqual(position, (10, 14))  # (5, 7) * zoom 2

    def test_ground_is_cached_for_a_zoom(self):
        tilemap = self.make_tilemap()
        renderer = Renderer(tilemap)
        camera = Camera(200, 200, zoom=2.0)

        renderer.draw(RecordingScreen(), camera, [])
        first = renderer._ground_scaled
        renderer.draw(RecordingScreen(), camera, [])

        self.assertIsNotNone(first)
        self.assertEqual(first.get_size(), (40, 40))
        self.assertIs(renderer._ground_scaled, first)
        self.assertEqual(renderer._ground_zoom, 2.0)

    def test_draw_real_map_and_collisions(self):
        tilemap = Tilemap(PROTOTYPE_MAP)
        renderer = Renderer(tilemap)
        camera = Camera(800, 600, zoom=3.5)
        screen = pygame.Surface((800, 600))
        camera.update(
            pygame.Vector2(100, 100), dt=100.0, world_size=(tilemap.width, tilemap.height)
        )

        renderer.draw(screen, camera, [])
        renderer.draw_collisions(screen, camera)

        self.assertEqual(
            renderer._ground_scaled.get_size(),
            (round(tilemap.width * 3.5), round(tilemap.height * 3.5)),
        )
