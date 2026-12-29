# Feuille de route — LUMEN

Mise à jour : 29 décembre 2026

Cap : une aventure 2D top-down centrée sur l'exploration et la lanterne.
Boucle de jeu à viser (30 secondes) : trouver la lanterne, traverser la forêt, atteindre un lieu éclairé.

## Terminé — organisation du code (option B)

- [x] Étape 1 — Sécuriser l'existant (scripts Git + commit initial)
- [x] Étape 2 — Documentation minimale
- [x] Étape 3 — Carte autonome (tuiles dans `lumen/assets`)
- [x] Étape 4 — Socle : config, assets, input, graphismes
- [x] Étape 5 — Monde : tilemap, collisions, renderer
- [x] Étape 6 — Joueur, lanterne, boucle de jeu
- [x] Étape 7 — Nettoyage et tests

## P0 — Fondations jouables

- [ ] Ombres du sol : valider le calque `shadows` sur une carte qui en contient *(repris de l'ancien `progression.txt` ; l'ancien `map.py` n'existe plus, `Tilemap` gère déjà un calque d'objets `shadows`, absent de la carte prototype)*
- [x] Unifier l'échelle : supprimer `mapScaling`, le zoom vit dans la caméra
- [x] Charger toutes les frames de `lantern_taking` et lire l'animation en one-shot
- [x] Rendre le calque `collisions` insensible à la casse
- [x] Rendre la carte active autonome (tilesets dans son dossier)

## P1 — Lisibilité du monde

- [x] Tri en profondeur (Y-sort) : joueur et objets triés ensemble
- [x] Borner la caméra à la carte
- [ ] Inventaire modal à slots
- [ ] Lumière de la lanterne : halo additif, obscurité, huile

## P2 — Architecture et confort

- [x] Séparer les données de la carte, les collisions et le rendu
- [x] Sortir les entrées, le dessin et la lanterne du joueur
- [x] Ajouter `game.py` et `__main__.py` (`python -m lumen`)
- [x] Lissage caméra basé sur `dt`, `dt` borné
- [x] Nettoyage (suppression de `modules/`) et tests automatisés (`tests/`, `unittest`)
- [x] Documentation technique : architecture, assets, crédits
- [ ] Sauvegarde
- [ ] Menus et options

## P3 — Diffusion

- [ ] Audio
- [ ] Build distribuable