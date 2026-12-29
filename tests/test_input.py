import unittest
from unittest.mock import patch

import pygame

from tests.support import FakeKeys
from lumen.input import Intent, movement_from_keys, read_intent


def setUpModule():
    pygame.init()


class IntentTests(unittest.TestCase):
    def test_default_does_not_toggle_lantern(self):
        intent = Intent(move=pygame.Vector2(1, 0))
        self.assertFalse(intent.toggle_lantern)

    def test_is_frozen(self):
        intent = Intent(move=pygame.Vector2(0, 0))
        with self.assertRaises(Exception):
            intent.toggle_lantern = True


class MovementFromKeysTests(unittest.TestCase):
    def test_no_key_returns_zero_vector(self):
        self.assertEqual(movement_from_keys(FakeKeys()), pygame.Vector2(0, 0))

    def test_cardinal_directions(self):
        cases = {
            pygame.K_z: (0, -1),
            pygame.K_s: (0, 1),
            pygame.K_q: (-1, 0),
            pygame.K_d: (1, 0),
        }
        for key, expected in cases.items():
            with self.subTest(key=pygame.key.name(key)):
                move = movement_from_keys(FakeKeys(key))
                self.assertEqual(move, pygame.Vector2(expected))

    def test_diagonal_is_normalized(self):
        move = movement_from_keys(FakeKeys(pygame.K_z, pygame.K_d))
        diagonal = 2 ** 0.5 / 2
        self.assertAlmostEqual(move.x, diagonal)
        self.assertAlmostEqual(move.y, -diagonal)
        self.assertAlmostEqual(move.length(), 1.0)

    def test_opposite_keys_cancel(self):
        keys = FakeKeys(pygame.K_z, pygame.K_s, pygame.K_q, pygame.K_d)
        self.assertEqual(movement_from_keys(keys), pygame.Vector2(0, 0))


class ReadIntentTests(unittest.TestCase):
    def test_f_keydown_toggles_lantern(self):
        press_f = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_f)
        with patch("lumen.input.pygame.key.get_pressed", return_value=FakeKeys()):
            intent = read_intent([press_f])
        self.assertTrue(intent.toggle_lantern)
        self.assertEqual(intent.move, pygame.Vector2(0, 0))

    def test_other_events_do_not_toggle(self):
        events = [
            pygame.event.Event(pygame.KEYUP, key=pygame.K_f),
            pygame.event.Event(pygame.KEYDOWN, key=pygame.K_z),
        ]
        with patch("lumen.input.pygame.key.get_pressed", return_value=FakeKeys()):
            self.assertFalse(read_intent([]).toggle_lantern)
            self.assertFalse(read_intent(events).toggle_lantern)

    def test_move_is_read_from_pressed_keys(self):
        keys = FakeKeys(pygame.K_q, pygame.K_s)
        with patch("lumen.input.pygame.key.get_pressed", return_value=keys):
            intent = read_intent([])
        self.assertLess(intent.move.x, 0)
        self.assertGreater(intent.move.y, 0)
        self.assertAlmostEqual(intent.move.length(), 1.0)
