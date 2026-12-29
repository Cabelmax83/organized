"""Lancement direct : python lumen/main.py (équivalent à python -m lumen)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lumen.game import main

if __name__ == "__main__":
    main()
