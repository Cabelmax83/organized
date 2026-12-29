"""Clips d'animation et chargement des animations."""
from pathlib import Path
from typing import Mapping

from lumen.assets import load_image
from lumen.config import AnimationSpec
from lumen.graphics.spritesheet import slice_spritesheet


class Clip:
    """Frames d'une animation pour une direction, avec fps et boucle."""

    def __init__(self, frames, fps: float = 10.0, loop: bool = True):
        if not frames:
            raise ValueError("Une animation doit contenir au moins une frame")
        if fps <= 0:
            raise ValueError("fps doit être positif")
        self.frames = list(frames)
        self.fps = fps
        self.loop = loop
        self._elapsed = 0.0
        self.finished = False

    def reset(self) -> None:
        self._elapsed = 0.0
        self.finished = False

    def update(self, dt: float) -> None:
        if self.finished:
            return
        self._elapsed += dt
        duration = len(self.frames) / self.fps
        if self._elapsed >= duration:
            if self.loop:
                self._elapsed %= duration
            else:
                self._elapsed = duration
                self.finished = True

    @property
    def frame_index(self) -> int:
        index = int(self._elapsed * self.fps)
        if self.loop:
            return index % len(self.frames)
        return min(index, len(self.frames) - 1)

    @property
    def image(self):
        return self.frames[self.frame_index]


def load_animations(
    folder: Path,
    frame_width: int,
    frame_height: int,
    specs: Mapping[str, AnimationSpec],
) -> dict[str, dict[str, Clip]]:
    """Charge les animations déclarées dans specs, indexées par nom."""
    library: dict[str, dict[str, Clip]] = {}
    for animation_name, spec in sorted(specs.items()):
        animation_folder = folder / animation_name
        if not animation_folder.is_dir():
            raise FileNotFoundError(
                f"Dossier d'animation introuvable : {animation_folder}"
            )

        clips: dict[str, Clip] = {}
        for direction_folder in sorted(
            p for p in animation_folder.iterdir() if p.is_dir()
        ):
            frames = []
            for sheet_path in sorted(direction_folder.glob("*.png")):
                sheet = load_image(sheet_path)
                frames.extend(slice_spritesheet(sheet, frame_width, frame_height))
            if not frames:
                raise ValueError(
                    f"Aucune frame pour {animation_folder.name}/{direction_folder.name}"
                )
            if spec.frame_count is not None:
                if spec.frame_count > len(frames):
                    raise ValueError(
                        f"{animation_name}/{direction_folder.name} : "
                        f"{spec.frame_count} frames demandées, "
                        f"{len(frames)} disponibles"
                    )
                frames = frames[:spec.frame_count]
            clips[direction_folder.name] = Clip(
                frames, fps=spec.fps, loop=spec.loop
            )
        if not clips:
            raise ValueError(f"Aucune direction pour l'animation {animation_name}")
        library[animation_name] = clips
    return library