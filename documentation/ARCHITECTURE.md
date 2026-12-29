# Architecture — LUMEN

Mise à jour : 29 décembre 2026

Prototype 2D top-down en Python 3.12 / Pygame, organisé en paquet `lumen` exécutable avec `python -m lumen`.

## Arborescence

```text
lumen/
├─ __init__.py
├─ __main__.py        point d'entrée : python -m lumen → lumen.game.main()
├─ main.py            lancement direct (python lumen\main.py) → même main()
├─ config.py          constantes, chemins, AnimationSpec, ANIMATION_SPECS
├─ assets.py          asset_path(), load_image() + cache d'images
├─ input.py           Intent, movement_from_keys(), read_intent()
├─ game.py            classe Game (init, events, update, draw, run) + main()
├─ graphics/
│  ├─ spritesheet.py  slice_spritesheet() : découpage pur d'une planche
│  ├─ animation.py    Clip, load_animations()
│  └─ camera.py       Camera : suivi lissé, bornes, monde → écran
├─ world/
│  ├─ tilemap.py      Tilemap, WorldSprite : données TMX (sol, props, collisions)
│  ├─ collision.py    resolve_move() : AABB axe par axe
│  └─ renderer.py     Renderer : sol pré-rendu, tri Y, cache des images scalées
├─ entities/
│  ├─ lantern.py      Lantern : état prise en main / rangée
│  └─ player.py       Player : position, déplacement, collision, animation
└─ assets/            ressources chargées à l'exécution (voir ASSETS.md)
tests/                tests automatisés (unittest, affichage factice)
```

Le paquet ne contient plus de dossier `modules/` : chaque module a une responsabilité unique et ne dépend que des modules de rang inférieur (`config` → `assets` → `graphics` / `world` → `entities` → `game`).

## Dépendances entre modules

| Module | Rôle | Dépend de |
|---|---|---|
| `config.py` | Constantes, chemins absolus, specs d'animation. Aucun état, pas de Pygame. | — |
| `assets.py` | Trouve et charge les images (une seule fois par chemin). | `config`, `pygame` |
| `graphics/spritesheet.py` | Découpe une planche en frames (fonction pure). | `pygame` |
| `graphics/animation.py` | `Clip` (frames, fps, boucle, one-shot) et chargement par nom d'animation/direction. | `assets`, `config`, `spritesheet` |
| `graphics/camera.py` | `Camera` : offset lissé, bornes du monde, conversion monde → écran. | `pygame` |
| `world/collision.py` | `resolve_move(rect, dx, dy, obstacles)` : déplacement autorisé axe par axe. | `pygame` |
| `world/tilemap.py` | `Tilemap` : lit le TMX, sépare sol, props triables et collisions. Aucun rendu écran. | `pygame`, `pytmx` |
| `world/renderer.py` | `Renderer` : pré-rend le sol, trie props + entités par `sort_y`, met en cache les images au zoom courant. | `pygame` |
| `entities/lantern.py` | `Lantern` : booléen `equipped`, `toggle()`. | — |
| `entities/player.py` | `Player` : se déplace dans l'espace monde, résout les collisions, choisit et avance son animation. Ne lit pas le clavier, ne se dessine pas. | `config`, `animation`, `collision`, `lantern` |
| `input.py` | Lit clavier et événements → `Intent(move, toggle_lantern)`. | `pygame` |
| `game.py` | Assemble `Tilemap`, `Camera`, `Renderer`, `Player` ; boucle `run()`. | tous les modules d'exécution |

## Boucle de jeu

`Game.run()` :

1. `dt = min(clock.tick(FPS) / 1000, 0.05)` — 60 images/s visées, pas de temps plafonné à 50 ms.
2. `events = pygame.event.get()` ; un événement `QUIT` arrête la boucle.
3. `intent = read_intent(events)` — ZQSD → vecteur normalisé ; `F` (KEYDOWN) → `toggle_lantern`.
4. `Game.update(dt, intent)` :
   - `hero.toggle_lantern()` si demandé ;
   - `hero.update(dt, tilemap.collisions, intent.move)` ;
   - `camera.update(hero.center, dt, (tilemap.width, tilemap.height))`.
5. `Game.draw()` :
   - efface l'écran en noir ;
   - `renderer.draw(screen, camera, [hero])` : sol pré-rendu, puis props et entités triés par `sort_y` ;
   - `pygame.display.flip()`.

`pygame.init()` et `set_mode` ont lieu dans `Game.__init__` ; `pygame.quit()` est appelé dans un `finally` à la fin de `run()`.

## Repères d'espace et d'échelle

- **Un seul espace monde** : pixels natifs Tiled (tuile de 16 px). La carte prototype mesure 560 × 464 px.
- **Zoom** : `CAMERA_ZOOM = 3.5` dans `Camera` ; le renderer multiplie chaque sprite par `render_scale * camera.zoom`. Il n'y a plus de `mapScaling`.
- **Joueur** : planche 84 × 84 px par frame, affichée à `PLAYER_RENDER_SCALE = 0.4`, soit 84 × 0.4 × 3.5 ≈ 118 px à l'écran.
- **Hitbox** : rectangle monde de 13 × 7 px, décalé de (10, 22) depuis le coin haut-gauche du sprite ; vitesse `PLAYER_SPEED = 140` px/s ; départ (40, 80).
- **Tri Y** : chaque objet dessinable expose `image`, `x`, `y`, `sort_y` et `render_scale`. `Player.sort_y` et `Player.center` sont des propriétés calculées à partir de `x`/`y`, donc jamais en retard d'une image.
- **Caméra** : `offset` = coin haut-gauche de la vue en coordonnées monde ; lissage exponentiel `1 - exp(-6.3 * dt)` ; bornée pour que la vue reste dans la carte (ou à l'origine si la carte est plus petite que la vue). `world_to_screen()` ne fait que convertir, ne redimensionne rien.

## Animations

- Bibliothèque : `animations[nom_animation][direction]` → `Clip`.
- Directions (noms de dossiers) : `north`, `north_east`, `east`, `south_east`, `south`, `south_west`, `west`, `north_west`.
- `ANIMATION_SPECS` dans `config.py` : `fps`, `loop`, `frame_count`. `frame_count` est obligatoire ici car les planches ont des cellules vides en fin de grille (voir ASSETS.md) ; les charger faisait disparaître le personnage par intermittence.
- `lantern_taking` est en one-shot : une fois terminé, `Clip.update()` ne fait plus avancer l'animation et la dernière frame reste affichée.
- Règle actuelle dans `Player.update` : en mouvement → `run` ; à l'arrêt avec lanterne en main → `lantern_taking` ; sinon → `idle`.
- `Player.toggle_lantern()` réinitialise les clips `lantern_taking` de toutes les directions quand la lanterne est reprise, pour que l'animation se rejoue.

## Collisions

`resolve_move(rect, dx, dy, obstacles)` teste chaque axe séparément :

- sonde `rect` décalée de `round(dx)` sur X ; si elle touche un obstacle, `dx` autorisé = 0 ;
- même chose sur Y ;
- retourne `(dx_autorisé, dy_autorisé)`.

Le joueur peut donc glisser le long d'un obstacle. La collision est indépendante du rendu et de la caméra. Le calque `collisions` est cherché sans tenir compte de la casse.

## Rendu

- `Tilemap` charge le TMX et produit :
  - `ground_items` : liste `(image, (x, y))` pré-rendue une fois dans une surface 560 × 464 par `Renderer` ;
  - `sprites` : `WorldSprite` triables par `sort_y` (tuiles du calque `PROPS`, objets images des calques `props`/`nature`/`decals`) ;
  - `collisions` : rectangles du calque `collisions`.
- `Renderer` met en cache la surface de sol redimensionnée par zoom et chaque image scalée (clé : surface source + dimensions). Le débogage des collisions est disponible via `Renderer.draw_collisions(screen, camera)`.

## Tests

```powershell
.venv\Scripts\python.exe -m unittest -v
```

- Bibliothèque standard `unittest` uniquement, aucun paquet supplémentaire.
- `tests/__init__.py` force `SDL_VIDEODRIVER=dummy` et `SDL_AUDIODRIVER=dummy` : aucun fenêtre ni périphérique audio requis.
- Couverture : chemins et cache d'assets, entrées clavier, découpage de planches, `Clip`, chargement des animations (8 directions, 8/8/17 frames, aucune frame vide), caméra (bornes, lissage, conversions), collisions, `Tilemap` (comptes, calque `collisions` insensible à la casse), `Renderer` (tri Y, échelle, cache, carte réelle), `Player` (état initial, 8 directions, vitesse, collisions, lanterne et one-shot), `Game` (update, draw, sortie sur `QUIT`).

## Conventions pour faire évoluer le code

- Nouvel asset : le placer sous `lumen/assets/...`, y accéder via `config.ASSETS_DIR` ou `assets.asset_path()`, charger les images avec `assets.load_image()`.
- Nouvelle animation : voir la section « Ajouter une animation » dans [ASSETS.md](ASSETS.md).
- Nouvelle entité dessinable : exposer `image`, `x`, `y`, `sort_y`, `render_scale`, puis la passer dans la liste `entities` de `Renderer.draw()`.
- Nouvelle carte : dossier dans `lumen/assets/maps/<nom>/` avec le `.tmx` et ses tilesets locaux, constante dans `config.py`, `Tilemap(...)` dans `Game`.
- Garder `config.py` sans état et sans Pygame ; ne pas remettre de lecture clavier ni de dessin dans `Player`.

## Limites connues et suite

Voir [ROADMAP.md](ROADMAP.md) : lumière de la lanterne (halo, obscurité, huile), inventaire, sauvegarde, menus, audio, validation des ombres sur une carte munie d'un calque `Shadows`, build distribuable.
