import unittest

import pygame

from tests.support import ensure_display


def setUpModule():
    ensure_display()


def tearDownModule():
    # Certains tests arrêtent Pygame (test de la boucle) : on remet un
    # affichage factice et on vide le cache d'images pour les modules suivants.
    ensure_display()
    from lumen import assets

    assets._image_cache.clear()


class GameTests(unittest.TestCase):
    def test_setup_and_update(self):
        from lumen.config import CAMERA_ZOOM, SCREEN_HEIGHT, SCREEN_WIDTH
        from lumen.game import Game
        from lumen.input import Intent

        game = Game()
        self.assertEqual(game.screen.get_size(), (SCREEN_WIDTH, SCREEN_HEIGHT))
        self.assertEqual(game.camera.zoom, CAMERA_ZOOM)
        self.assertEqual(len(game.tilemap.collisions), 11)

        start_x = game.hero.x
        start_offset = tuple(game.camera.offset)
        game.update(1 / 60, Intent(move=pygame.Vector2(1, 0)))
        self.assertGreater(game.hero.x, start_x)
        self.assertEqual(game.hero.direction, "east")
        self.assertEqual(game.hero.current_animation, "run")
        self.assertNotEqual(tuple(game.camera.offset), start_offset)

        game.update(1 / 60, Intent(move=pygame.Vector2(0, 0), toggle_lantern=True))
        self.assertTrue(game.hero.lantern.equipped)
        self.assertEqual(game.hero.current_animation, "lantern_taking")

    def test_draw_fills_screen(self):
        from lumen.game import Game
        from lumen.input import Intent

        game = Game()
        game.update(1 / 60, Intent(move=pygame.Vector2(0, 1)))
        game.draw()
        self.assertNotEqual(game.screen.get_at((400, 300))[:3], (0, 0, 0))

    def test_run_exits_on_quit_event(self):
        from lumen.game import Game

        game = Game()
        pygame.event.post(pygame.event.Event(pygame.QUIT))
        game.run()
        self.assertFalse(pygame.get_init())
