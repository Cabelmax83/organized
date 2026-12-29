import unittest

import pygame

from tests.support import ensure_display
from lumen.assets import asset_path, load_image
from lumen.config import ANIMATIONS_DIR, ASSETS_DIR, PACKAGE_DIR, PROTOTYPE_MAP


def setUpModule():
    ensure_display()


class ConfigPathsTests(unittest.TestCase):
    def test_paths_are_relative_to_the_package(self):
        self.assertEqual(ASSETS_DIR, PACKAGE_DIR / "assets")
        self.assertTrue(ANIMATIONS_DIR.is_dir())
        self.assertTrue(PROTOTYPE_MAP.is_file())


class AssetPathTests(unittest.TestCase):
    def test_returns_existing_absolute_path(self):
        path = asset_path("animations", "idle", "south", "south.png")
        self.assertTrue(path.is_absolute())
        self.assertTrue(path.is_file())
        self.assertEqual(
            path,
            (ASSETS_DIR / "animations" / "idle" / "south" / "south.png").resolve(),
        )

    def test_missing_asset_raises(self):
        with self.assertRaises(FileNotFoundError):
            asset_path("absent.png")


class LoadImageTests(unittest.TestCase):
    def test_loads_and_caches_image(self):
        path = asset_path("animations", "idle", "south", "south.png")
        first = load_image(path)
        second = load_image(str(path))
        self.assertIsInstance(first, pygame.Surface)
        self.assertIs(first, second)
        self.assertEqual(first.get_size(), (420, 168))

    def test_missing_image_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_image(ASSETS_DIR / "absent.png")
