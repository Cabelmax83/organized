# Crédits — LUMEN

Mise à jour : 29 décembre 2026

## Projet

**LUMEN** — prototype d'aventure 2D en vue de dessus (Python / Pygame).
Dépôt : <https://github.com/Cabelmax83/LUMEN---WORK>

## Équipe

D'après l'historique Git du dépôt :

- **Maxence Cabellan** — développement : organisation du code (option B), socle technique, monde, joueur, lanterne, tests et documentation (commits de décembre 2026).
- **Oliver Cabellan / Cabelmax83** — créateur du dépôt et contributeur historique : assets, scripts de synchronisation, premières versions du prototype.
- **Owen Brasseur** — contributions initiales (code et assets).

Les rôles sont déduits des auteurs et des messages de commit ; ils ne constituent pas un relevé exhaustif des contributions.

## Assets graphiques

- **Personnage** : planches d'animation `idle`, `run`, `lantern_taking` (8 directions, cellules 84 × 84) dans `lumen/assets/animations/`.
- **Décor** : pack `PROTOTYPE_PACK` (`tiled_projects/PROTOTYPE_PACK/`), utilisé par la carte prototype via les tilesets `Tileset` et `Decorations` dans `lumen/assets/maps/prototype/tilesets/`.

> **À compléter avant diffusion** : l'origine exacte et la licence de ces assets ne sont pas documentées dans le dépôt. Si le pack ou les animations proviennent d'une source externe (banque d'images, auteur tiers, générateur), ajouter ici l'auteur, le lien et la licence.

## Outils et bibliothèques

| Outil / bibliothèque | Version | Licence | Usage |
|---|---|---|---|
| Python | 3.12 | PSF License | langage et exécution |
| Pygame | 2.6.1 | GNU LGPL | moteur 2D (affichage, entrées, surfaces) |
| PyTMX | 3.32 | GNU LGPLv3 | lecture des cartes Tiled (`.tmx`, `.tsx`) |
| Tiled | 1.12.2 (fichiers `.tmx`) | GPL (outil) | édition des cartes ; non requis pour jouer |

Versions d'exécution : voir `requirements.txt`.
