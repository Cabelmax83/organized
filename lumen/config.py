"""Configuration du jeu : constantes, chemins et réglages d'animation.

Pas d'horloge ni d'état d'exécution ici : ce module peut être importé partout.
"""
from dataclasses import dataclass
from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = PACKAGE_DIR / "assets"

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

SPRITE_WIDTH = 84
SPRITE_HEIGHT = 84

CAMERA_ZOOM = 3.5

PLAYER_RENDER_SCALE = 0.4
PLAYER_SPEED = 140.0
PLAYER_START_X = 40.0
PLAYER_START_Y = 80.0
PLAYER_HITBOX_OFFSET_X = 10
PLAYER_HITBOX_OFFSET_Y = 22
PLAYER_HITBOX_WIDTH = 13
PLAYER_HITBOX_HEIGHT = 7

ANIMATIONS_DIR = ASSETS_DIR / "animations"
MAPS_DIR = ASSETS_DIR / "maps"
PROTOTYPE_MAP = MAPS_DIR / "prototype" / "prototype.tmx"


@dataclass(frozen=True)
class AnimationSpec:
    fps: float = 10.0
    loop: bool = True
    frame_count: int | None = None


# Les planches contiennent des cellules vides en fin de grille :
# idle/run : 10 cellules pour 8 vraies frames ; lantern_taking : 20 pour 17.
ANIMATION_SPECS = {
    "idle": AnimationSpec(fps=10.0, loop=True, frame_count=8),
    "run": AnimationSpec(fps=10.0, loop=True, frame_count=8),
    "lantern_taking": AnimationSpec(fps=10.0, loop=False, frame_count=17),
}