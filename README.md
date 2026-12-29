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

## Structure

```text
LUMEN---WORK/
├─ lumen/            code du jeu et assets chargés à l'exécution
├─ documentation/    feuille de route et documentation
├─ tiled_projects/   atelier Tiled pour éditer les cartes
├─ github/           scripts de synchronisation Git
├─ requirements.txt  dépendances Python
└─ README.md
```

## Feuille de route

Voir [documentation/ROADMAP.md](documentation/ROADMAP.md).