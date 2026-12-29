import unittest

import pygame

from tests.support import ensure_display
from lumen.config import (
    ANIMATIONS_DIR,
    ANIMATION_SPECS,
    SPRITE_HEIGHT,
    SPRITE_WIDTH,
    AnimationSpec,
)
from lumen.graphics.animation import Clip, load_animations
from lumen.graphics.camera import Camera
from lumen.graphics.spritesheet import slice_spritesheet

DIRECTIONS = {
    "north",
    "north_east",
    "east",
    "south_east",
    "south",
    "south_west",
    "west",
    "north_west",
}


def setUpModule():
    ensure_display()


class SliceSpritesheetTests(unittest.TestCase):
    def test_slices_grid_in_row_major_order(self):
        sheet = pygame.Surface((30, 20), pygame.SRCALPHA)
        for index in range(6):
            rect = pygame.Rect((index % 3) * 10, (index // 3) * 10, 10, 10)
            sheet.fill((10 * index, 0, 0, 255), rect)

        frames = slice_spritesheet(sheet, 10, 10)

        self.assertEqual(len(frames), 6)
        self.assertTrue(all(frame.get_size() == (10, 10) for frame in frames))
        self.assertEqual(
            [frame.get_at((5, 5)).r for frame in frames],
            [0, 10, 20, 30, 40, 50],
        )

    def test_frames_are_copies(self):
        sheet = pygame.Surface((10, 10), pygame.SRCALPHA)
        sheet.fill((10, 20, 30, 255))
        frames = slice_spritesheet(sheet, 10, 10)
        sheet.fill((200, 200, 200, 255))
        self.assertEqual(frames[0].get_at((5, 5))[:3], (10, 20, 30))

    def test_frame_count_limits_frames(self):
        sheet = pygame.Surface((40, 10))
        self.assertEqual(len(slice_spritesheet(sheet, 10, 10, frame_count=3)), 3)

    def test_rejects_invalid_inputs(self):
        sheet = pygame.Surface((40, 10))
        with self.assertRaises(ValueError):
            slice_spritesheet(sheet, 0, 10)
        with self.assertRaises(ValueError):
            slice_spritesheet(pygame.Surface((25, 10)), 10, 10)
        with self.assertRaises(ValueError):
            slice_spritesheet(sheet, 10, 10, frame_count=0)
        with self.assertRaises(ValueError):
            slice_spritesheet(sheet, 10, 10, frame_count=5)


class ClipTests(unittest.TestCase):
    def test_loop_wraps_around(self):
        clip = Clip([0, 1, 2], fps=10, loop=True)
        self.assertEqual(clip.frame_index, 0)
        clip.update(0.1)
        self.assertEqual(clip.frame_index, 1)
        clip.update(0.2)
        self.assertEqual(clip.frame_index, 0)
        self.assertFalse(clip.finished)
        self.assertEqual(clip.image, 0)

    def test_one_shot_stops_on_last_frame(self):
        clip = Clip([0, 1, 2], fps=10, loop=False)
        clip.update(5.0)
        self.assertTrue(clip.finished)
        self.assertEqual(clip.frame_index, 2)
        self.assertEqual(clip.image, 2)
        clip.update(1.0)
        self.assertEqual(clip.frame_index, 2)

    def test_reset_restarts(self):
        clip = Clip([0, 1, 2], fps=10, loop=False)
        clip.update(5.0)
        clip.reset()
        self.assertFalse(clip.finished)
        self.assertEqual(clip.frame_index, 0)

    def test_one_shot_finishes_at_exact_duration(self):
        clip = Clip([0, 1, 2], fps=10, loop=False)
        clip.update(0.25)
        self.assertEqual(clip.frame_index, 2)
        self.assertFalse(clip.finished)
        clip.update(0.06)
        self.assertTrue(clip.finished)

    def test_rejects_invalid_arguments(self):
        with self.assertRaises(ValueError):
            Clip([], fps=10)
        with self.assertRaises(ValueError):
            Clip([0], fps=0)


class LoadAnimationsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.library = load_animations(
            ANIMATIONS_DIR, SPRITE_WIDTH, SPRITE_HEIGHT, ANIMATION_SPECS
        )

    def test_declares_every_animation_and_direction(self):
        self.assertEqual(set(self.library), {"idle", "run", "lantern_taking"})
        for clips in self.library.values():
            self.assertEqual(set(clips), DIRECTIONS)

    def test_frame_counts_skip_empty_cells(self):
        expected = {"idle": 8, "run": 8, "lantern_taking": 17}
        for name, frame_count in expected.items():
            for direction, clip in self.library[name].items():
                label = f"{name}/{direction}"
                self.assertEqual(len(clip.frames), frame_count, label)
                for index, frame in enumerate(clip.frames):
                    mask = pygame.mask.from_surface(frame, threshold=1)
                    self.assertGreater(
                        mask.count(), 0, f"frame vide : {label}[{index}]"
                    )

    def test_specs_drive_fps_and_loop(self):
        self.assertEqual(
            self.library["idle"]["south"].fps, ANIMATION_SPECS["idle"].fps
        )
        self.assertTrue(self.library["idle"]["south"].loop)
        self.assertTrue(self.library["run"]["south"].loop)
        self.assertFalse(self.library["lantern_taking"]["south"].loop)

    def test_missing_animation_folder_raises(self):
        with self.assertRaises(FileNotFoundError):
            load_animations(
                ANIMATIONS_DIR / "absent", SPRITE_WIDTH, SPRITE_HEIGHT, ANIMATION_SPECS
            )

    def test_too_many_frames_raises(self):
        specs = {"idle": AnimationSpec(fps=10, loop=True, frame_count=999)}
        with self.assertRaises(ValueError):
            load_animations(ANIMATIONS_DIR, SPRITE_WIDTH, SPRITE_HEIGHT, specs)


class CameraTests(unittest.TestCase):
    def make_camera(self):
        return Camera(800, 600, zoom=2.0)

    def test_converts_world_to_screen(self):
        camera = self.make_camera()
        self.assertEqual(camera.world_to_screen((10, 20)), pygame.Vector2(20, 40))
        camera.offset.update(5, 10)
        self.assertEqual(camera.world_to_screen((10, 20)), pygame.Vector2(10, 20))
        self.assertEqual(
            camera.rect_to_screen(pygame.Rect(10, 20, 30, 40)),
            pygame.Rect(10, 20, 60, 80),
        )

    def test_centers_on_target(self):
        camera = self.make_camera()
        camera.update(pygame.Vector2(500, 400), dt=100.0, world_size=(2000, 2000))
        # Vue 400 x 300 : coin haut-gauche = (500 - 200, 400 - 150).
        self.assertAlmostEqual(camera.offset.x, 300.0, places=3)
        self.assertAlmostEqual(camera.offset.y, 250.0, places=3)

    def test_clamps_to_world_bounds(self):
        camera = self.make_camera()
        camera.update(pygame.Vector2(-500, -500), dt=100.0, world_size=(2000, 2000))
        self.assertAlmostEqual(camera.offset.x, 0.0, places=3)
        self.assertAlmostEqual(camera.offset.y, 0.0, places=3)
        camera.update(pygame.Vector2(5000, 5000), dt=100.0, world_size=(2000, 2000))
        self.assertAlmostEqual(camera.offset.x, 1600.0, places=3)
        self.assertAlmostEqual(camera.offset.y, 1700.0, places=3)

    def test_world_smaller_than_view_stays_at_origin(self):
        camera = self.make_camera()
        camera.update(pygame.Vector2(50, 50), dt=100.0, world_size=(200, 200))
        self.assertAlmostEqual(camera.offset.x, 0.0, places=3)
        self.assertAlmostEqual(camera.offset.y, 0.0, places=3)

    def test_smoothing_depends_on_dt(self):
        camera = self.make_camera()
        camera.update(pygame.Vector2(500, 400), dt=0.0, world_size=(2000, 2000))
        self.assertEqual(tuple(camera.offset), (0.0, 0.0))
        camera.update(pygame.Vector2(500, 400), dt=1 / 60, world_size=(2000, 2000))
        self.assertGreater(camera.offset.x, 0.0)
        self.assertLess(camera.offset.x, 300.0)
