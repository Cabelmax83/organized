"""Accès aux ressources d'exécution et chargement des images."""
from pathlib import Path

import pygame

from lumen.config import ASSETS_DIR

_image_cache: dict[Path, pygame.Surface] = {}


def asset_path(*parts: str | Path) -> Path:
    """Retourne le chemin absolu d'un asset et échoue s'il est absent."""
    path = ASSETS_DIR.joinpath(*parts).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Asset introuvable : {path}")
    return path


def load_image(path: str | Path) -> pygame.Surface:
    """Charge une image une seule fois, convertie pour l'affichage courant."""
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Image introuvable : {path}")
    if path not in _image_cache:
        _image_cache[path] = pygame.image.load(str(path)).convert_alpha()
    return _image_cache[path]