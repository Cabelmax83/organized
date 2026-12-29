import unittest

import pygame

from tests.support import ensure_display
from lumen.config import (
    PLAYER_HITBOX_HEIGHT,
    PLAYER_HITBOX_OFFSET_X,
    PLAYER_HITBOX_OFFSET_Y,
    PLAYER_HITBOX_WIDTH,
    PLAYER_RENDER_SCALE,
    PLAYER_SPEED,
    PLAYER_START_X,
    PLAYER_START_Y,
    PROTOTYPE_MAP,
    SPRITE_HEIGHT,
    SPRITE_WIDTH,
)
from lumen.entities.lantern import Lantern
from lumen.entities.player import Player, _direction_from_move
from lumen.world.tilemap import Tilemap


def setUpModule():
    ensure_display()


class LanternTests(unittest.TestCase):
    def test_starts_put_away_and_toggles(self):
        lantern = Lantern()
        self.assertFalse(lantern.equipped)
        self.assertTrue(lantern.toggle())
        self.assertTrue(lantern.equipped)
        self.assertFalse(lantern.toggle())
        self.assertFalse(lantern.equipped)


class DirectionTests(unittest.TestCase):
    def test_maps_move_to_direction_name(self):
        cases = {
            (1, 0): "east",
            (-1, 0): "west",
            (0, 1): "south",
            (0, -1): "north",
            (1, 1): "south_east",
            (1, -1): "north_east",
            (-1, 1): "south_west",
            (-1, -1): "north_west",
        }
        for (x, y), expected in cases.items():
            with self.subTest(move=(x, y)):
                self.assertEqual(
                    _direction_from_move(pygame.Vector2(x, y)), expected
                )

    def test_null_move_has_no_direction(self):
        self.assertIsNone(_direction_from_move(pygame.Vector2(0, 0)))


class PlayerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.collisions = Tilemap(PROTOTYPE_MAP).collisions

    def setUp(self):
        self.hero = Player()

    def step(self, move=(0, 0), dt=1 / 60, collisions=None):
        obstacles = self.collisions if collisions is None else collisions
        self.hero.update(dt, obstacles, pygame.Vector2(*move))

    def test_initial_state(self):
        hero = self.hero
        self.assertEqual((hero.x, hero.y), (PLAYER_START_X, PLAYER_START_Y))
        self.assertEqual(hero.direction, "south")
        self.assertEqual(hero.current_animation, "idle")
        self.assertEqual(
            hero.rect,
            pygame.Rect(
                round(PLAYER_START_X + PLAYER_HITBOX_OFFSET_X),
                round(PLAYER_START_Y + PLAYER_HITBOX_OFFSET_Y),
                PLAYER_HITBOX_WIDTH,
                PLAYER_HITBOX_HEIGHT,
            ),
        )
        self.assertEqual(hero.render_scale, PLAYER_RENDER_SCALE)
        self.assertAlmostEqual(hero.center.x, PLAYER_START_X + SPRITE_WIDTH * PLAYER_RENDER_SCALE / 2)
        self.assertAlmostEqual(hero.center.y, PLAYER_START_Y + SPRITE_HEIGHT * PLAYER_RENDER_SCALE / 2)
        self.assertAlmostEqual(
            hero.sort_y, PLAYER_START_Y + SPRITE_HEIGHT * PLAYER_RENDER_SCALE
        )
        self.assertFalse(hero.lantern.equipped)
        self.assertEqual(
            set(hero.animations), {"idle", "run", "lantern_taking"}
        )
        self.assertTrue(all(len(clips) == 8 for clips in hero.animations.values()))
        self.assertIs(hero.clip, hero.animations["idle"]["south"])

    def test_moves_east_at_configured_speed(self):
        self.step((1, 0), dt=0.5, collisions=[])
        self.assertAlmostEqual(self.hero.x, PLAYER_START_X + PLAYER_SPEED * 0.5)
        self.assertAlmostEqual(self.hero.y, PLAYER_START_Y)
        self.assertEqual(self.hero.direction, "east")
        self.assertEqual(self.hero.current_animation, "run")
        self.assertEqual(
            self.hero.rect.x, round(self.hero.x + PLAYER_HITBOX_OFFSET_X)
        )
        self.assertEqual(
            self.hero.rect.y, round(self.hero.y + PLAYER_HITBOX_OFFSET_Y)
        )

    def test_updates_sort_y_with_position(self):
        self.step((0, 1), dt=0.5, collisions=[])
        expected = self.hero.y + SPRITE_HEIGHT * PLAYER_RENDER_SCALE
        self.assertAlmostEqual(self.hero.sort_y, expected)
        self.assertGreater(self.hero.sort_y, PLAYER_START_Y)

    def test_all_eight_directions(self):
        cases = {
            (1, 0): "east",
            (-1, 0): "west",
            (0, 1): "south",
            (0, -1): "north",
            (1, 1): "south_east",
            (1, -1): "north_east",
            (-1, 1): "south_west",
            (-1, -1): "north_west",
        }
        for vector, expected in cases.items():
            with self.subTest(direction=expected):
                hero = Player()
                hero.update(1 / 60, [], pygame.Vector2(vector).normalize())
                self.assertEqual(hero.direction, expected)
                self.assertEqual(hero.current_animation, "run")
                self.assertIs(hero.clip, hero.animations["run"][expected])

    def test_stops_on_collision_and_slides(self):
        obstacle = pygame.Rect(self.hero.rect.right, self.hero.rect.y, 10, 30)
        start_x, start_y = self.hero.x, self.hero.y

        self.step((1, 0), collisions=[obstacle])
        self.assertEqual(self.hero.x, start_x)
        self.assertLessEqual(self.hero.rect.right, obstacle.left)

        diagonal = pygame.Vector2(1, 1).normalize()
        self.step(diagonal, dt=0.1, collisions=[obstacle])
        self.assertEqual(self.hero.x, start_x)
        self.assertGreater(self.hero.y, start_y)

    def test_lantern_animation_is_one_shot(self):
        hero = self.hero
        hero.toggle_lantern()
        self.assertTrue(hero.lantern.equipped)

        self.step()
        self.assertEqual(hero.current_animation, "lantern_taking")
        self.assertIs(hero.clip, hero.animations["lantern_taking"][hero.direction])
        self.assertEqual(len(hero.clip.frames), 17)

        self.step(dt=2.0)
        self.assertTrue(hero.clip.finished)
        self.assertEqual(hero.clip.frame_index, len(hero.clip.frames) - 1)
        self.assertGreater(
            pygame.mask.from_surface(hero.image, threshold=1).count(), 0
        )

    def test_lantern_put_away_and_taken_again_replays_animation(self):
        hero = self.hero
        hero.toggle_lantern()
        self.step()
        self.step(dt=2.0)
        self.assertTrue(hero.clip.finished)

        hero.toggle_lantern()
        self.step()
        self.assertFalse(hero.lantern.equipped)
        self.assertEqual(hero.current_animation, "idle")

        hero.toggle_lantern()
        self.step()
        self.assertEqual(hero.current_animation, "lantern_taking")
        self.assertFalse(hero.clip.finished)
        self.assertLess(hero.clip.frame_index, 2)

    def test_moving_with_lantern_runs_then_returns_to_lantern_animation(self):
        hero = self.hero
        hero.toggle_lantern()

        self.step((1, 0), collisions=[])
        self.assertEqual(hero.current_animation, "run")
        self.assertEqual(hero.direction, "east")

        self.step((0, 0), collisions=[])
        self.assertEqual(hero.current_animation, "lantern_taking")
        self.assertEqual(hero.direction, "east")
        self.assertIs(hero.clip, hero.animations["lantern_taking"]["east"])
