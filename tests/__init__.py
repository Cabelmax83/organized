"""Tests automatisés de LUMEN.

Exécution depuis la racine du projet :

    .venv\\Scripts\\python.exe -m unittest -v
"""
import os

# Affichage et audio factices : les tests tournent sans fenêtre.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
