# Assets — LUMEN

Mise à jour : 29 décembre 2026

Les ressources chargées à l'exécution vivent uniquement dans `lumen/assets/`. Les chemins sont résolus par rapport au paquet (`lumen/config.py`), jamais par rapport au dossier courant.

## Arborescence

```text
lumen/assets/
├─ animations/
│  ├─ idle/
│  │  ├─ east/east.png
│  │  ├─ north/north.png
│  │  ├─ north_east/north_east.png
│  │  ├─ north_west/north_west.png
│  │  ├─ south/south.png
│  │  ├─ south_east/south_east.png
│  │  ├─ south_west/south_west.png
│  │  └─ west/west.png
│  ├─ run/                 même structure (8 directions)
│  └─ lantern_taking/      8 dossiers de direction ; les 8 fichiers s'appellent north.png
└─ maps/
   └─ prototype/
      ├─ prototype.tmx
      └─ tilesets/
         ├─ Tileset.tsx      + Tileset.png
         └─ Decorations.tsx  + Decorations.png

tiled_projects/             atelier Tiled (sources de travail, non chargé par le jeu)
├─ map_prototype.tiled-project
├─ map_prototype.tiled-session
├─ PROTOTYPE_PACK/          planches sources et maquettes (Mockup1..3.png)
└─ PROTOTYPE_TILED_FILES/   TSX de référence
```

## Animations du joueur

| Animation | Boucle | Frames utiles | Cellules de la planche | Planche | Cellule |
|---|---|---|---|---|---|
| `idle` | oui | 8 | 10 (5 × 2) | 420 × 168 | 84 × 84 |
| `run` | oui | 8 | 10 (5 × 2) | 420 × 168 | 84 × 84 |
| `lantern_taking` | non (one-shot) | 17 | 20 (5 × 4) | 420 × 336 | 84 × 84 |

- Découpage : grille de 5 colonnes lue ligne par ligne, chaque cellule fait `SPRITE_WIDTH × SPRITE_HEIGHT = 84 × 84`.
- **Cellules vides** : `idle` et `run` ont 2 cellules vides à la fin de la grille ; `lantern_taking` en a 3. Ce sont elles qui font clignoter/disparaître le personnage si on charge toute la planche. Le nombre de frames réellement utilisées est déclaré dans `ANIMATION_SPECS` (`frame_count`).
- Directions reconnues (nom du dossier = clé dans le code) : `north`, `north_east`, `east`, `south_east`, `south`, `south_west`, `west`, `north_west`.
- Le nom des fichiers PNG n'a pas d'importance : tous les `*.png` d'un dossier de direction sont lus dans l'ordre alphabétique et concaténés. C'est pourquoi les 8 fichiers de `lantern_taking` peuvent s'appeler `north.png`.
- Réglages (`lumen/config.py`) :

```python
ANIMATION_SPECS = {
    "idle": AnimationSpec(fps=10.0, loop=True, frame_count=8),
    "run": AnimationSpec(fps=10.0, loop=True, frame_count=8),
    "lantern_taking": AnimationSpec(fps=10.0, loop=False, frame_count=17),
}
```

### Ajouter ou modifier une animation

1. Créer `lumen/assets/animations/<nom>/<direction>/<fichier>.png` pour les 8 directions.
2. Respecter la grille : cellules de 84 × 84, largeur multiple de 84, hauteur multiple de 84.
3. Ajouter l'entrée correspondante dans `ANIMATION_SPECS` avec `fps`, `loop` et surtout `frame_count` = nombre de frames utiles (les cellules vides doivent être en fin de grille).
4. Vérifier que chaque frame utile contient des pixels visibles (test automatisé : `tests/test_graphics.py`).
5. Pour l'afficher, ajouter la règle correspondante dans `Player.update` (état courant → nom d'animation).

## Carte prototype

- Fichier : `lumen/assets/maps/prototype/prototype.tmx`.
- Dimensions : **35 × 29 tuiles** de 16 × 16 px = **560 × 464 px** en coordonnées monde.
- Calques actuels :

| Calque | Type Tiled | Contenu | Traitement dans `Tilemap` |
|---|---|---|---|
| `GROUND` | tuiles | 1015 tuiles (toute la grille) | pré-rendu sur la surface de sol par `Renderer` |
| `PROPS` | tuiles | 168 tuiles d'objets | `WorldSprite` triés par `sort_y = y + 16` |
| `collisions` | objets | 11 rectangles | `pygame.Rect` arrondis (déplacement bloqué) |

- Calques optionnels reconnus par `Tilemap` (noms comparés en minuscules) :
  - `shadows` (groupe d'objets avec image) : images dessinées sur le sol ;
  - `props`, `nature`, `decals` (groupe d'objets avec image) : sprites triés par Y (`sort_y = obj.y`), image centrée horizontalement sur `obj.x`.
- Le calque `collisions` est cherché sans tenir compte de la casse ; son absence lève une erreur explicite. La carte prototype ne possède pas de calque `shadows`.

### Tilesets

| Tileset | Image | Taille image | Tuiles | Grille |
|---|---|---|---|---|
| `Tileset` | `Tileset.png` | 128 × 240 | 120 | 8 colonnes, 16 × 16 |
| `Decorations` | `Decorations.png` | 256 × 256 | 256 | 16 colonnes, 16 × 16 |

Les `.tsx` et leurs `.png` sont copiés dans `lumen/assets/maps/prototype/tilesets/` pour que la carte soit autonome : le jeu ne lit rien dans `tiled_projects/`.

### Éditer la carte avec Tiled

1. Ouvrir `tiled_projects/map_prototype.tiled-project` dans Tiled.
2. Modifier la carte (calques et noms ci-dessus).
3. Copier le `.tmx` et les tilesets nécessaires dans `lumen/assets/maps/prototype/` (en conservant le sous-dossier `tilesets/`).
4. Relancer le jeu et les tests (comptes de tuiles et dimensions sont vérifiés dans `tests/test_world.py`, à mettre à jour si la carte change).

## Ajouter une carte

1. Créer `lumen/assets/maps/<nom>/` avec le `.tmx` et ses tilesets locaux.
2. Définir une constante dans `lumen/config.py`, par exemple `FOREST_MAP = MAPS_DIR / "forest" / "forest.tmx"`.
3. Charger `Tilemap(FOREST_MAP)` dans `Game` (ou passer le chemin en paramètre).

## Crédits et provenance

Voir [CREDITS.md](CREDITS.md). La provenance exacte et la licence du pack `PROTOTYPE_PACK` et des planches d'animation ne sont pas documentées dans le dépôt ; à préciser avant une diffusion publique.
