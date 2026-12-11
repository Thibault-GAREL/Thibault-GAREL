# CLAUDE.md — README projet Thibault GAREL

Ce fichier documente l'architecture du README et la procédure pour ajouter un nouveau projet sans rien oublier.

## Architecture des fichiers

| Fichier | Rôle |
|---------|------|
| `README.md` | Le rendu final (peut être régénéré par `update_readme_cards.py`) |
| `categories.py` | **Source unique** des catégories : emoji label + couleur accent. Importé par les autres scripts. |
| `generate_cards.py` | Génère les SVG de carte (titre + description) pour le mode **dark** |
| `add_shadows.py` | Applique l'ombre portée aux SVG (étend 200×140 → 210×151). **Idempotent** : skip si déjà appliqué. |
| `generate_light_cards.py` | Génère les variantes `_light.svg` à partir des SVG dark + wrap le README en `<picture>`. **Bug regex corrigé** (stateful parser). |
| `round_logos.py` | Applique aux images de logo : resize 140px, coins arrondis, ombre colorée. **Idempotent** : skip si déjà processé (height = DISPLAY_H + PAD_Y). |
| `make_research_thumbs.py` | Génère **tous les assets de la section Research paper** : les 3 vignettes OPENER 210×140 (papier IEEE, Hugging Face, diagramme d'architecture, chacune avec sa bande de libellé colorée), les 2 vignettes Law-OPENER ajoutées le 2026-10-21, même bandeau jaune (**NLLP paper** sur la 1re page du papier NLLP 2026, **Law-OPENER code** sur son propre diagramme d'architecture) **et** les 5 cartes SVG dark + light. Rasterise les sources SVG via **Chrome headless** (aucun rasteriseur SVG n'est installé dans les venvs), compose avec Pillow, puis réutilise `round_logos.process_frame`, `generate_cards.svg()` et les règles de `generate_light_cards`. Le texte des cartes vient de `generate_cards.projects` (source unique). Lit les assets sources dans les repos `LyRIDS_Opener` et `LyRIDS_Opener_Legal`. |
| `make_highlights.py` | Génère les assets de la section **Selected Work** (2026-12-10) : la tuile 3:2 du hackathon CND (`Logo_Group_Projects[_compressed]/group_hackathon_cnd_tile.png`, l'emblème sur le turquoise `#00b4c2` du logo de groupe), les cartes `highlight_*.svg` dark + light (texte dans `generate_cards.highlight_cards`), et le **teaser flouté** `badges/more_projects[_light].webp` (le début d'All Projects découpé dans le README lui-même, de « 📄 Research paper » jusqu'avant « 📝 Language Models », flou qui grossit vers le bas puis fondu transparent). Rendu par Chrome headless avec les règles du CSS markdown de GitHub, deux fois (sur noir et sur blanc) pour retrouver la transparence, puis flou en alpha prémultiplié avec OpenCV. Lancer avec `basic_env`. |
| `compress_images.py` | Compresse les images de `Logo_*` vers `Logo_*_compressed/` (préserve la transparence GIF). |
| `update_readme_cards.py` | Régénère les sections Featured + Group du README depuis les listes de projets. ⚠️ **Désynchronisé, ne pas lancer tel quel** (constaté le 2026-11-01) : il supprimerait la section Learning notes, qui vit entre Featured et Group, et ajouterait des `---` sous les sous-titres RL. Depuis le 2026-12-10 il ignore aussi Selected Work et le `details` d'All Projects. Garder ses listes à jour, mais éditer le README à la main. |
| `generate_timeline.py` | Génère la **frise verticale "Academic Background"** (haut du README) : `badges/academic_timeline.svg` (dark) + `badges/academic_timeline_light.svg` (light). Data inline dans `MILESTONES`. **Contient le moteur de rendu partagé** `render(milestones, theme)` (importé par `generate_experience.py`). Style arrondi sans ombres, switch dark/light dans le SVG. Voir section dédiée ci-dessous. |
| `generate_experience.py` | Génère la **frise verticale "Professional Experience"** : `badges/experience_timeline.svg` (dark) + `_light.svg`. **Réutilise `render()` de `generate_timeline.py`** (import), data inline dans `EXPERIENCE` (ordre récent → ancien). Même schéma de dict que `MILESTONES`. |

## ⭐ Selected Work et 🗂️ All Projects (2026-12-10)

Pourquoi : en entretien, Thibault a été interrogé en détail sur un vieux projet rapide. Les visiteurs doivent voir d'abord ses travaux les plus aboutis, le reste vient après.

- **⭐ Selected Work** (ex « ✨ Featured Projects ») : six tuiles au plus, trois rangées de deux, choisies par Thibault. Dans l'ordre d'importance de Thibault (2026-12-11) : OPENER (vignette du papier, carte `highlight_opener`, lien **GitHub** tant que le papier de journal n'est pas publié), Law-OPENER (vignette et carte du papier NLLP, lien ACL Anthology), Original LLM, hackathon CND (tuile `group_hackathon_cnd_tile.png`, carte `highlight_cnd`, lien `https://lnkd.in/p/eQRW2rQ9`), Neural Networks from Scratch (C), et **RL Algorithms Compared** (logo Snake PPO, carte `highlight_rl`, catégorie `rl` de `categories.py`). Cette dernière mène au bloc RL du portfolio, `https://thibault-garel.vercel.app/#projects-reinforcement-learning`, qui déplie la liste et descend dessus. Les cinq autres reprennent les logos et, sauf OPENER, les cartes existantes.
- **🗂️ All Projects** (structure du 2026-12-11) : un titre `##`, le teaser, puis **un seul `<details>` centré** (`<div align="center">`, `<summary><h2><b>Show all my projects</b></h2> (Click me)</summary>`) qui ouvre tout. Dedans, un `<div align="left">` aligne à gauche **trois `<details>`** au même format `<summary><h3>…</h3> (Click me)</summary>` : **💻 Personal Projects** (`<details open>`, donc ouvert dès qu'on ouvre le premier : tout l'ancien contenu, Research paper à Data Analysis), **📚 Learning notes** (fermé, et en première ligne **dans** le details, pas dans le `summary`, la phrase choisie par Thibault le 2026-12-11 : « Notes where I explain one aspect of AI, to understand it in depth myself ») et **👥 Group Projects** (`<details open>` lui aussi, demande de Thibault du 2026-12-11 : en ouvrant All Projects, on voit tous les projets, seules les learning notes restent fermées). Les six entrées de Selected Work restent aussi dans Personal Projects.
- **Le teaser** : `badges/more_projects.webp` (variante `_light` dans un `<picture>`) est une **coupure du README lui-même**, le début de Personal Projects (titre Research paper, OPENER et ses deux rangées), net en haut puis vite flou et effacé, comme un article payant. Il est juste au-dessus du details centré, et lié à `#user-content-all-projects`, l'ancre `<a id="all-projects"></a>` placée **dans** le details. GitHub préfixe les `id` en `user-content-`, donc le lien vise directement l'id final : la navigation vers une ancre cachée dans un `details` fermé l'ouvre toute seule dans Chrome et Edge (comportement du navigateur, depuis Chrome 97), ce qui fait qu'un clic sur le flou ouvre la liste. Ailleurs, le clic ne fait rien et le `summary` reste le chemin. À vérifier sur GitHub après chaque push qui y touche. GitHub supprime le CSS, donc le flou est cuit dans l'image, avec un fond transparent qui marche sur tous les thèmes. **À refaire (`python make_highlights.py`) quand le début de la section Research paper change**, les autres ajouts n'y touchent pas.
- **Un nouveau projet va dans All Projects**, jamais dans Selected Work, sauf demande explicite de Thibault. Une entrée de Selected Work ne change que sur sa demande, et des deux côtés (README et `my-portfolio/data/highlights.ts`). Pour en changer le texte : `generate_cards.highlight_cards`, puis `python make_highlights.py`.

## ✅ Pipeline complet (régénérer tout)

```
1. round_logos.py        → traite Logo_Featured_Projects/* (idempotent)
2. compress_images.py    → produit Logo_Featured_Projects_compressed/*
3. generate_cards.py     → produit badges/cards/*.svg (dark)
4. add_shadows.py        → applique ombre aux SVG (idempotent)
5. generate_light_cards  → produit badges/cards/*_light.svg + wrap README
6. update_readme_cards   → régénère les sections Featured + Group du README (⚠️ désynchronisé, voir le tableau)
```

> Note : `generate_timeline.py` et `generate_experience.py` sont **hors de ce pipeline** (frises indépendantes des cartes projets). Les lancer seulement quand on touche au parcours académique / aux expériences pro.

## Frises "Academic Background" + "Professional Experience"

Deux frises verticales en haut du README (parcours académique, puis expériences pro), dans le **même style arrondi que les cartes projets** (coins `rx=12`, barre accent à gauche, **sans ombres**).

- **`generate_timeline.py`** → frise académique (`MILESTONES`) **+ contient le moteur `render(milestones, theme)`**.
- **`generate_experience.py`** → frise expérience (`EXPERIENCE`), importe `render()` du précédent. Lien "See all on LinkedIn" ajouté en `<sub>` sous l'image dans le README (pas dans le SVG : un lien à l'intérieur d'un SVG affiché via `<img>` n'est **pas cliquable**).

Le reste de cette section décrit le fonctionnement commun (data inline, ordre, highlight, couleurs).

### Fonctionnement

- **Source unique** : la liste `MILESTONES` (data inline dans le script). Chaque étape = un dict :
  `date`, `icon` (emoji), `title`, `tag` (texte accent à droite), `desc` (liste de lignes), `accent` (couleur hex), `highlight` (optionnel).
- **Ordre = futur → présent** (haut → bas). Polytechnique en premier.
- **`highlight: True`** → étape mise en avant (nœud plus gros + halo + bordure 2px + ★). Réservé à **Polytechnique**.
- Génère **2 fichiers** en un run : `academic_timeline.svg` (dark) + `academic_timeline_light.svg` (light). Le switch dark/light est dans le `<picture>` du README (déjà en place, pas besoin de re-wrapper).
- **Helpers couleur** : `light_tint()` (fond pastel light, repris de `generate_light_cards.py`) et `lighten()` (éclaircit les tags accent **en dark mode uniquement**, ratio 0.5, pour le contraste — sinon teal/violet/bleu foncés illisibles sur fond sombre).
- **Couleurs dark ajustées** (demande utilisateur) : desc `#b8c2cc` (au lieu du `#8b949e` des cartes, jugé trop sombre), tags = accent éclairci à 50 %.

### Pour modifier le parcours / les expériences

1. Éditer **uniquement** le dict concerné : `MILESTONES` (académique, dans `generate_timeline.py`) ou `EXPERIENCE` (pro, dans `generate_experience.py`). Ne pas toucher à la géométrie.
2. Relancer le script correspondant : `& c:\0-Code_py_temp\basic_env\Scripts\python.exe generate_timeline.py` **ou** `generate_experience.py` (stdlib pure, pas de dépendance).
3. La hauteur des cartes s'auto-calcule selon le nombre de lignes `desc` (`card_height()`).
4. Vérifier sur GitHub : alignement nœuds/cartes, **emojis** (rendus en `<text>` SVG, parfois capricieux selon plateforme), light + dark, débordement texte (lignes desc ~90 char max à font-size 12.5).

### Limites connues

- Le texte de la frise **n'est pas sélectionnable ni indexé** (c'est du `<text>` SVG, pas du Markdown) → un `alt` descriptif est mis sur le `<img>` pour l'accessibilité/SEO minimal.
- `cairosvg` **n'est pas installé** dans les venvs → impossible de prévisualiser le SVG en PNG localement. Validation visuelle = push + regarder sur GitHub.

## Procédure pour ajouter un nouveau projet

### 1. Recueillir les infos auprès de l'utilisateur

Toujours poser ces questions avant de commencer :

- **URL du repo GitHub** (ex : `https://github.com/Thibault-GAREL/Mon_Projet`)
- **Catégorie** (voir tableau ci-dessous)
- **Titre court** de la carte (max ~21 caractères par ligne, idéalement 1 ligne)
- **Description courte** (max ~29 caractères par ligne, idéalement 3 lignes)
- **Position dans le README** (entre quel projet existant et lequel ?), toujours dans All Projects
- **Logo** : nom du fichier que l'utilisateur va déposer dans `Logo_Featured_Projects/` (PNG si fixe, GIF source si animé, converti en WebP par le pipeline)
- **Date du projet** (ex : `2026-04-15`, ou `avril 2026` si le mois précis suffit) — utilisée pour le récap portfolio (le portfolio Vercel trie les projets par catégorie + date)

### 2. Catégories disponibles (avec couleur d'accent)

| Clé | Label SVG | Accent | Préfixe logo |
|-----|-----------|--------|--------------|
| `research` | 📄 RESEARCH PAPER | `#d4af37` | `research_` |
| `lm` | 📝 LANGUAGE MODELS | `#c026d3` | `lm_` |
| `vision` | 🖼️ VISION MODELS | `#ef4444` | `vision_` |
| `wm` | 🌍 WORLD MODELS | `#a0522d` | `wm_` |
| `neural` | 🧠 NEURAL NETWORKS | `#2563eb` | `neural_` |
| `rl_dt` | 🌳 DECISION TREE | `#22c55e` | `rl_snake_decision_` |
| `rl_ga` | 🧬 GENETIC ALGORITHM | `#22c55e` | `rl_*_genetic`, `rl_walking_` |
| `rl_ql` | 📈 Q-LEARNING | `#22c55e` | `rl_q_learning`, `rl_*_dql` |
| `rl_ppo` | 🎯 PPO | `#22c55e` | `rl_snake_ppo`, `rl_starcraft`, `rl_sc2` |
| `rl_unity` | 🎮 UNITY ML-AGENTS | `#22c55e` | `rl_unity_` |
| `speech` | 🎙 SPEECH RECOGNITION | `#ea580c` | `speech_` |
| `games` | 🕹 GAMES | `#0891b2` | `game_` |
| `physics` | ⚙ PHYSICS SIMULATION | `#0d9488` | `physics_` |
| `n8n` | ⚡ APPLIED AI WORKFLOWS | `#db2777` | `n8n_` |
| `data` | 📊 DATA ANALYSIS | `#d97706` | `data_` |
| `group` | 👥 GROUP PROJECT | `#00b4c2` | `group_` |

> Échange de couleurs du 2026-09-20 : Language Models a pris le fuchsia `#c026d3` de Vision Models, et Vision Models a pris le rouge `#ef4444`, celui des skills schema-svg et thibault-remotion (essai d'un rouge plus vif `#f81d1d` le 2026-09-20, puis retour à `#ef4444`). La catégorie `robotics` a été supprimée, son unique projet (le robot piloté par un LLM local) est passé dans Language Models. Les ombres des logos étant cuites dans les images, tout changement de couleur de catégorie impose de les refaire (PNG recolorables exactement, GIF à reprendre depuis leur source `e744ec7`).
>
> Toutes les sous-catégories Reinforcement Learning partagent le vert Decision Tree `#22c55e` (constante `RL_GREEN` de `categories.py`, unifié le 2026-09-18). Seul le libellé du badge les distingue. Un nouveau projet RL prend donc ce vert, quelle que soit sa sous-catégorie.
>
> Catégorie World Models créée le 2026-11-01 : World Models (ex `vision_world_models`) et Snake AI - World Model (ex `rl_snake_wm`, sous-catégorie `rl_wm` du RL) forment une section à part entre Vision Models et Neural Networks, en terre sienne `#a0522d`, le marron choisi par Thibault. Un nouveau projet world model prend donc `wm`, pas le vert RL.
>
> Les sources des logos GIF RL (recadrages 3:2 sans ombre) sont dans le commit `e744ec7` : `git show e744ec7:Logo_Featured_Projects/<nom>.gif`. Les retraiter avec `round_logos.process_frame` reproduit les GIF actuels au pixel près, c'est la façon propre de changer leur ombre. Seul `rl_snake_world_model.gif` n'y est pas (ajouté après). Pour `wm_snake.webp`, repartir de `git show 1c9503c:Logo_Featured_Projects/rl_snake_world_model.gif` et ne garder que le cadre 210×140, l'ancienne ombre restant autour.
>
> **Recolorer un logo déjà fini** (2026-11-01) : recadrer le contenu 210×140, reconstruire les pixels du bord arrondi depuis leurs voisins opaques, puis remasquer et appeler `round_logos.apply_shadow`. Sans la reconstruction, de fins arcs gris apparaissent aux coins en mode clair, car ces pixels sont déjà assombris par le collage sur canevas noir (ou mêlés au blanc dans un GIF). Vérifier ensuite l'alpha de chaque frame : avec `#a0522d`, l'encodage inter-frames de libwebp laissait des erreurs dans le coin bas droit de l'ombre sur 11 frames. `kmin=0, kmax=1` (tout en images-clés) les supprime, au prix de 300 Ko au lieu de 125 Ko pour `wm_snake.webp`.

> **Recette vignette à bandeau** (celle des vignettes OPENER, réutilisable pour n'importe quel projet) : composer une image 210×140 avec le visuel en plein cadre en haut et une bande de 34 px à la couleur de la catégorie en bas, texte blanc centré. Le code est dans `make_research_thumbs.py` (`build_tile`, constantes `TILE_W`, `BAND_H`, `LABEL_PT`, travail à `SCALE=5` puis réduction). Utilisée le 2026-09-20 pour le logo du GAN, à partir de `GAN_chat/Img/generated_image_10.png` : image cadrée sur sa moitié basse (la plus colorée), bande `#ef4444`. Le résultat sert à la fois de `Titre.png` dans le repo du projet (donc au portfolio, qui pointe sur cette URL) et de logo `vision_gan.png` ici.

### 3. Traiter l'image du logo

Cible : **221×152 RGBA** (image content 210×140 + padding shadow 11×12), même format que tous les autres logos.

Pipeline (à faire dans `pytorch_py310` ou `basic_env` selon dispo) :

1. Si l'image n'est pas en ratio 1.5 (3:2), **cropper** d'abord (demander à l'utilisateur quelle partie garder : haut, centre, etc.)
2. Appliquer le pipeline de `round_logos.py` sur l'image (resize 140px → mask coins arrondis radius 14 → shadow couleur accent avec 3 couches d'opacité)

> **Ombre unifiée (2026-09-20)** : `round_logos.SHADOW_LAYERS` et `add_shadows.CARD_LAYERS` portent désormais **le même réglage**, offsets (9,10), (6,7), (3,4) et opacités 0.18 / 0.24 / 0.30, identiques en dark et en light. Les trois couches se **superposent** des deux côtés, donc les bandes valent 0.18, 0.38 puis 0.56. Piège corrigé au passage : `ImageDraw` **écrase** les pixels au lieu de les fondre, donc `apply_shadow` composite maintenant chaque couche (`Image.alpha_composite`), sinon le logo plafonnait à 0.30 là où la carte montait à 0.56, et paraissait beaucoup plus clair. Avant, les deux étaient inversés (logo 0.13/0.22/0.38, carte 0.30/0.22/0.14), donc la carte paraissait plus lourde en sombre et le logo plus lourd en clair. Si tu changes ce réglage, change les deux, puis régénère **toutes** les cartes et **tous** les logos, sinon les deux moitiés d'une même ligne ne se ressembleront plus.
3. Sauver dans **les deux dossiers** :
   - `Logo_Featured_Projects/<nom>.png`
   - `Logo_Featured_Projects_compressed/<nom>.png`

Pour un **logo animé** : produire un **WebP animé**, pas un GIF (décidé le 2026-09-20, les 21 logos animés ont été convertis). Le GIF n'a qu'une transparence binaire, donc l'ombre colorée devait être cuite sur un fond, ce qui posait un rectangle sombre visible dès que la page n'avait pas exactement cette couleur (thème "dark dimmed" de GitHub, fond `#22272e` du portfolio). Le WebP porte un vrai canal alpha, donc :

- **un seul fichier**, plus de variante `_dark` ni de `<picture>` pour le logo, juste `<img src="..._compressed/NOM.webp" height="145" alt="ALT"/>`
- l'ombre se comporte comme celle des PNG (accent en alpha 33), sur n'importe quel fond
- environ **90 % de poids en moins** (97 Mo de GIF sont devenus 11 Mo)

Recette : récupérer les frames RGBA (`round_logos.process_frame` sur les frames sources), puis `frames[0].save(path, format='WEBP', save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=80, method=4)`. `compress_images.py` ne traite pas le WebP (déjà compressé), il suffit de copier le fichier dans `Logo_Featured_Projects_compressed/`.

### 4. Générer les SVG de carte

Façon recommandée — édition manuelle pour éviter de toucher aux autres cartes :

1. Ajouter l'entrée dans le tableau `projects` de `generate_cards.py` (pour traçabilité future)
2. **Ne pas** relancer `generate_cards.py` en entier (il écraserait toutes les autres cartes avec un style légèrement différent)
3. Lancer `generate_cards.py` une seule fois sur un dossier temporaire, OU générer le SVG en inline Python en réutilisant la fonction `svg()` du script
4. Appliquer **manuellement** les corrections de style (sinon incohérence visuelle) :
   - `font-size="9" fill="{accent}"` → `font-size="9" fill="#ffffff"` sur le label
   - `font-size="10" fill="#8b949e"` → `font-size="12" fill="#8b949e"` sur les lignes de description (dark)
   - `font-size="10" fill="#57606a"` → `font-size="12" fill="#57606a"` sur les lignes de description (light)
5. Appliquer le shadow (`add_shadows.py` logic) sur le SVG dark uniquement :
   - dimensions 200×140 → 210×151
   - 3 rects d'ombre avant le bg, offsets (9,10), (6,7), (3,4) et opacités (0.18, 0.24, 0.30), **les mêmes en dark et en light**
6. Générer la variante `_light.svg` :
   - bg `#0d1117` → tint pastel = `light_tint(accent, white_ratio=0.92)`
   - title `#f0f6fc` → `#24292f`
   - desc `#8b949e` → `#57606a`
   - ombre inchangée (mêmes opacités qu'en dark, voir la note ci-dessous)

Résultat : `badges/cards/<nom>.svg` (dark) + `badges/cards/<nom>_light.svg` (light)

> **Largeur des cartes** : `generate_cards.svg()` prend un paramètre `width`, qui doit valoir **la largeur d'affichage dans le README**. Les cartes projets sont générées en 200 et affichées en 200, les cartes de groupe en **400** et affichées en 400 (`GROUP_CARD_W`). Les limites de `wrap()` suivent la largeur automatiquement.
>
> **Cartes de groupe** : elles passent par `generate_cards.GROUP_CARD()`, qui fixe `width=400` et `min_h=140`, et qui ne dessine **ni l'équipe ni les liens**. Ces deux blocs sont des badges shields.io posés **sous** la carte dans le README (`update_readme_cards.GROUP_BLOCKS`), les champs `members` et `link_labels` de `group_projects` ne servent qu'à documenter. Résultat : 410×151 avec l'ombre, soit 147 px affichés, aligné sur les 140 px du logo carré à côté. Si on les regénère avec `members` et `links`, la carte monte à 200 px de haut et ne s'aligne plus, c'est exactement le bug du 2026-09-20.

### 5. Mettre à jour le README

Édition **manuelle** (les scripts auto sont désynchronisés). Structure d'une carte (PNG statique) :

```html
<a href="GITHUB_URL"><img src="Logo_Featured_Projects_compressed/NOM.png" height="145" alt="ALT"/><picture><source media="(prefers-color-scheme: light)" srcset="badges/cards/NOM_light.svg"/><img src="badges/cards/NOM.svg" width="200"/></picture></a>
```

Pour un logo animé (WebP), c'est la même structure, seule l'extension change :

```html
<a href="GITHUB_URL"><img src="Logo_Featured_Projects_compressed/NOM.webp" height="145" alt="ALT"/><picture><source media="(prefers-color-scheme: light)" srcset="badges/cards/NOM_light.svg"/><img src="badges/cards/NOM.svg" width="200"/></picture></a>
```

> **Hauteur d affichage des logos** : `height="145"` pour les projets, `height="148"` pour les projets de groupe, jamais 140. Un logo fait 221×152 et une carte 210×151 (410×151 en groupe), ombre comprise. La carte étant affichée en 200 (soit 95,2 %) et 400 (97,6 %), le logo doit suivre la même échelle, sinon la carte est rendue 3 % plus grande et **son ombre paraît plus forte que celle du logo alors que les opacités sont identiques**. C est exactement la fausse piste du 2026-09-20 : ce n était pas l intensité, c était l échelle.

- Cartes par paires séparées par `&emsp;`
- Lignes séparées par `<br><br>`
- À insérer dans le `<p>` de la catégorie (chaque catégorie a son propre `<p>`), donc **dans le `<details>` d'All Projects**, jamais dans Selected Work

> ⚠️ **Limite connue** : sur viewport étroit, le logo et le SVG d'un même projet peuvent wrapper sur des lignes séparées (les `<img>`/`<picture>` sont des éléments inline). Tentative d'utiliser `<table align="left">` flotté pour les garder collés → **ÉCHEC** : GitHub applique `display: block` + bordures à tous les `<table>` du markdown, donc chaque carte se retrouvait isolée sur sa propre ligne avec des bordures visibles. **Garder le format inline `<a>...</a>` actuel.** Pour vraiment garantir image+SVG côte-à-côte, il faudrait combiner les deux en une seule image par projet (PNG/SVG composé), au prix de perdre l'animation GIF ou le switch dark/light.

### 6. Synchroniser les scripts (pour le futur)

Même si on n'utilise pas `update_readme_cards.py` aujourd'hui, l'ajouter à `CATEGORIES` dans le script pour cohérence future. Pareil pour `generate_cards.py`.

### 7. Vérification

- `git diff --stat` pour valider la liste des fichiers touchés (typiquement : 2 SVG, 2 images, 2-3 scripts, README)
- Push et vérifier visuellement sur GitHub que :
  - La carte s'affiche dans la bonne section
  - Le logo a bien transparence + coins arrondis + ombre
  - Light mode et dark mode rendent correctement
  - Tous les liens fonctionnent

### 8. Récap pour le Claude Code du portfolio Vercel

**Quand** : seulement APRÈS validation visuelle (étape 7). L'utilisateur doit confirmer "ok ça rend bien sur GitHub" avant de générer ce récap, sinon les infos pourraient changer.

**Format** : un seul bloc markdown copy-pasteable, fenced avec ` ```markdown `, pour que l'utilisateur puisse le coller directement à son Claude portfolio. Le bloc doit être **auto-suffisant** : le Claude portfolio doit pouvoir agir sans questions de suivi.

**Template** (à copier-coller dans la réponse, en remplaçant les placeholders) :

````markdown
## Nouveau projet à ajouter au portfolio Vercel

- **Titre** : <titre tel qu'il apparaît dans la carte SVG>
- **Repo GitHub** : <URL complète>
- **Date** : <YYYY-MM-DD ou Mois YYYY>
- **Catégorie** : <ex : Language Models, Vision Models, Neural Networks, Reinforcement Learning, …>
- **Description courte** (3 lignes max — celle de la SVG card) :
  > <ligne 1>
  > <ligne 2>
  > <ligne 3>
- **Description longue** (paragraphe pour la page projet) :
  > <2-4 phrases qui détaillent ce que fait le projet, comment, et le résultat clé>
- **Visuel** : <URL absolue du logo/GIF, idéalement la raw GitHub de ce repo
  ex: `https://raw.githubusercontent.com/Thibault-GAREL/Thibault-GAREL/main/Logo_Featured_Projects_compressed/<nom>`>
- **Position dans le README du portfolio Thibault-GAREL** : ajouté entre **<projet précédent>** et **<projet suivant>** dans la section **<catégorie>**
- **Position suggérée dans le portfolio Vercel** : à classer dans la section **<catégorie>**, ordonné par date (le portfolio Vercel trie par catégorie + date desc)
- **Lien README portfolio** : commit `<hash court>` de [Thibault-GAREL/Thibault-GAREL](https://github.com/Thibault-GAREL/Thibault-GAREL)
````

**Règles de rédaction** :

- Si la description longue n'a pas été demandée explicitement à l'utilisateur, déduis-en une à partir du README du repo cible (3-4 phrases max) ou demande à l'utilisateur. Ne pas inventer.
- L'URL du visuel doit être absolue (raw.githubusercontent.com) pour que le Claude portfolio puisse y accéder sans cloner le repo README.
- Mentionner explicitement la section/position dans le récap, même si elle figure aussi dans le README — c'est le seul signal que le Claude portfolio aura pour placer le projet au bon endroit.
- Si le projet a un GIF animé, préciser dans **Visuel** "GIF animé, variante light/dark disponibles" pour que le portfolio choisisse la variante appropriée.

## Checklist condensée

```
[ ] Titre court (≤21 char / ligne)
[ ] Description courte (≤29 char / ligne, ~3 lignes)
[ ] URL GitHub
[ ] Catégorie
[ ] Position dans le README (entre quels projets)
[ ] Date du projet (YYYY-MM-DD ou Mois YYYY) — pour le récap portfolio
[ ] Logo déposé dans Logo_Featured_Projects/
[ ] Logo traité (crop si besoin → 221×152 RGBA avec shadow)
[ ] Logo compressé dans Logo_Featured_Projects_compressed/
[ ] SVG dark généré + style harmonisé (#ffffff label, font-size=12 desc)
[ ] Shadow appliqué (210×151)
[ ] SVG light généré (tint pastel + couleurs adaptées)
[ ] README modifié (entrée HTML insérée au bon endroit)
[ ] generate_cards.py mis à jour
[ ] update_readme_cards.py mis à jour
[ ] git diff vérifié
[ ] ⏳ Validation visuelle utilisateur sur GitHub
[ ] 🎯 Récap portfolio Vercel généré (step 8) — APRÈS validation uniquement
```
