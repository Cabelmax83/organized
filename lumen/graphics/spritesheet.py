"""Découpage d'une planche de sprites en frames (fonction pure)."""
import pygame


def slice_spritesheet(
    sheet: pygame.Surface,
    frame_width: int,
    frame_height: int,
    frame_count: int | None = None,
) -> list[pygame.Surface]:
    if frame_width <= 0 or frame_height <= 0:
        raise ValueError("Les dimensions de frame doivent être positives")

    sheet_width, sheet_height = sheet.get_size()
    if sheet_width % frame_width != 0 or sheet_height % frame_height != 0:
        raise ValueError(
            f"Planche {sheet_width}x{sheet_height} non divisible en frames "
            f"{frame_width}x{frame_height}"
        )

    frames = [
        sheet.subsurface(pygame.Rect(x, y, frame_width, frame_height)).copy()
        for y in range(0, sheet_height, frame_height)
        for x in range(0, sheet_width, frame_width)
    ]
    if not frames:
        raise ValueError("La planche de sprites ne contient aucune frame")

    if frame_count is not None:
        if frame_count <= 0 or frame_count > len(frames):
            raise ValueError(
                f"frame_count={frame_count} invalide pour {len(frames)} frames"
            )
        frames = frames[:frame_count]

    return frames