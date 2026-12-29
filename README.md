# LUMEN

LUMEN est un jeu d'aventure 2D en vue de dessus centré sur l'exploration et la lumière : trouver la lanterne, traverser un environnement plongé dans l'ombre et atteindre un lieu éclairé.

Prototype en développement (Python / Pygame).

## Prérequis

- Python 3.12
- Windows pour les scripts de `github/`

## Installation

Depuis la racine du projet :

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Lancement

Depuis la racine du projet :

```powershell
.venv\Scripts\python.exe -m lumen
```

Le lancement direct reste possible :

```powershell
.venv\Scripts\python.exe lumen\main.py
```

## Contrôles

| Action | Touche |
|---|---|
| Se déplacer | Z, Q, S, D |
| Prendre / ranger la lanterne | F |
| Quitter | Fermer la fenêtre |

## Tests

Depuis la racine du projet, avec l'environnement du projet :

```powershell
.venv\Scripts\python.exe -m unittest -v
```

Les tests utilisent `unittest` (bibliothèque standard) et forcent un affichage factice (`SDL_VIDEODRIVER=dummy`) : aucune fenêtre ne s'ouvre.

## Structure

```text
LUMEN---WORK/
├─ lumen/            code du jeu et assets chargés à l'exécution
│  ├─ config.py      constantes, chemins, réglages d'animation
│  ├─ assets.py      accès aux fichiers et cache d'images
│  ├─ input.py       clavier → intentions (déplacement, lanterne)
│  ├─ graphics/      planches, animations, caméra
│  ├─ world/         carte Tiled, collisions, rendu
│  ├─ entities/      joueur, lanterne
│  ├─ game.py        boucle de jeu (python -m lumen)
│  └─ assets/        animations et cartes
├─ tests/            tests automatisés
├─ documentation/    feuille de route, architecture, assets, crédits
├─ tiled_projects/   atelier Tiled pour éditer les cartes
├─ github/           scripts de synchronisation Git
├─ requirements.txt  dépendances Python
└─ README.md
```

## Documentation

- [Feuille de route](documentation/ROADMAP.md)
- [Architecture](documentation/ARCHITECTURE.md)
- [Assets](documentation/ASSETS.md)
- [Crédits](documentation/CREDITS.md)