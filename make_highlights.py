"""Build the assets of the Selected Work section and of the blurred teaser under it.

Selected Work is the short list of highlights shown before every other project
in the README. Three outputs:

1. The CND tile, `Logo_Group_Projects[_compressed]/group_hackathon_cnd_tile.png`:
   the same emblem on the same teal as the square group logo, but in the 3:2
   format of a project logo (221x152 with its shadow), so the hackathon sits in
   the grid like any other tile.
2. The highlight cards listed in `generate_cards.highlight_cards`, dark and light,
   with the usual shadow.
3. The teaser, `badges/more_projects.webp` and `_light.webp`: three rows of other
   project tiles, blurred more and more towards the bottom and fading out, like a
   paywalled article. GitHub strips CSS, so the blur is baked into an image. Its
   background is transparent, so it blends into any GitHub theme.

No SVG rasteriser is installed in the venvs, so headless Chrome renders the tiles
(see make_research_thumbs.py), and Pillow, numpy and OpenCV do the rest.

Usage (basic_env):
    python make_highlights.py
"""

import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from categories import CATEGORIES
from generate_cards import highlight_cards
from generate_cards import svg as card_svg
from make_research_thumbs import CHROME, WINDOW_SLACK, apply_card_shadow, write_light_variant
from round_logos import process_frame

CARDS_DIR = Path('badges/cards')
GROUP_DIRS = [Path('Logo_Group_Projects'), Path('Logo_Group_Projects_compressed')]
LOGOS = Path('Logo_Featured_Projects_compressed')

# ── 1. CND tile ───────────────────────────────────────────────────────────────

CND_SOURCE = Path('Logo_Group_Projects/group_hackathon_cnd.png')   # 3:2, emblem on transparent
CND_TILE = 'group_hackathon_cnd_tile.png'
CND_TEAL = CATEGORIES['group'][1]   # #00b4c2, the background of group_hackathon_cnd_sq.png
CND_EMBLEM_H = 0.88                 # emblem height, as a share of the tile height


def build_cnd_tile() -> None:
    source = Image.open(CND_SOURCE).convert('RGBA')
    emblem = source.crop(source.getchannel('A').getbbox())

    width, height = 1050, 700       # 5x the 210x140 content, downscaled by process_frame
    tile = Image.new('RGBA', (width, height), CND_TEAL)
    emblem.thumbnail((width, int(height * CND_EMBLEM_H)), Image.LANCZOS)
    tile.alpha_composite(emblem, ((width - emblem.width) // 2, (height - emblem.height) // 2))

    out = process_frame(tile, CND_TEAL)
    for folder in GROUP_DIRS:
        out.save(folder / CND_TILE, 'PNG', optimize=True)
        print(f'  ok  {folder / CND_TILE}  {out.width}x{out.height}')


# ── 2. Highlight cards ────────────────────────────────────────────────────────

def build_cards() -> None:
    for stem, cat, title, desc, links in highlight_cards:
        dark = CARDS_DIR / f'{stem}.svg'
        dark.write_text(card_svg(cat, title, desc, links), encoding='utf-8')
        write_light_variant(stem)
        apply_card_shadow(dark)
        apply_card_shadow(CARDS_DIR / f'{stem}_light.svg')


# ── 3. Teaser ─────────────────────────────────────────────────────────────────

# Tiles that are not in Selected Work, so the teaser hints at something new.
# (logo file, card stem), two per row as in the README.
TEASER_ROWS = [
    [('lm_modern_llm.png', 'lm_modern_llm'), ('lm_j_space.png', 'lm_j_space')],
    [('vision_lora.png', 'vision_finetune_sd'), ('vision_gan.png', 'vision_gan')],
    [('wm_snake.webp', 'wm_snake'), ('rl_unity_drive.webp', 'rl_unity_drive')],
]

# README geometry: a logo shown at height 145 is 211 px wide, a card 200 x 144,
# `&emsp;` between two tiles, `<br><br>` between two rows.
TEASER_W = 860
ROW_H = 145
ROW_GAP = 24
PAIR_GAP = 16
TOP_PAD = 6                      # keeps the rounded top corners of the first row
SCALE = 2                        # rendered at 2x, shown at 860 px wide

# The Gaussian sigma grows exponentially down the image: about 0.3 px at the top,
# 1.5 px at mid height (titles still guessable), 14 px at the bottom (display px).
BLUR_MAX = 14 * SCALE
BLUR_GROWTH = 4.5
FADE_START = 0.50                # share of the height where the fade out begins

TEASER_HTML = """<!doctype html><meta charset="utf-8">
<style>
html,body{{margin:0;padding:0;background:{bg}}}
body{{padding-top:{top_pad}px}}
.row{{display:flex;justify-content:center;gap:{pair_gap}px;height:{row_h}px;margin-bottom:{row_gap}px}}
.pair{{display:flex;align-items:flex-start}}
.pair img{{display:block}}
</style>
{rows}"""


def still_frame(path: Path, folder: Path) -> Path:
    """Animated WebP logos are frozen on their middle frame (more telling than the
    first one), so the render on black and the one on white match."""
    target = folder / (path.stem + '.png')
    image = Image.open(path)
    image.seek(getattr(image, 'n_frames', 1) // 2)
    image.convert('RGBA').save(target)
    return target


def render_rows(theme: str, bg: str, folder: Path) -> Image.Image:
    rows = []
    for row in TEASER_ROWS:
        pairs = []
        for logo, card in row:
            logo_png = still_frame(LOGOS / logo, folder)
            card_svg_path = (CARDS_DIR / f'{card}{"_light" if theme == "light" else ""}.svg').resolve()
            pairs.append(
                f'<div class="pair"><img src="{logo_png.as_uri()}" height="{ROW_H}">'
                f'<img src="{card_svg_path.as_uri()}" width="200"></div>'
            )
        rows.append(f'<div class="row">{"".join(pairs)}</div>')

    height = TOP_PAD + len(TEASER_ROWS) * (ROW_H + ROW_GAP) - ROW_GAP
    page = folder / f'teaser_{theme}_{bg.strip("#")}.html'
    png = folder / f'teaser_{theme}_{bg.strip("#")}.png'
    page.write_text(TEASER_HTML.format(bg=bg, pair_gap=PAIR_GAP, row_h=ROW_H,
                                       row_gap=ROW_GAP, top_pad=TOP_PAD, rows=''.join(rows)), encoding='utf-8')
    subprocess.run(
        [str(CHROME), '--headless=new', '--disable-gpu', '--hide-scrollbars',
         '--allow-file-access-from-files', f'--force-device-scale-factor={SCALE}',
         f'--window-size={TEASER_W},{height + WINDOW_SLACK}',
         f'--screenshot={png}', page.as_uri()],
        check=True, capture_output=True,
    )
    return Image.open(png).convert('RGB').crop((0, 0, TEASER_W * SCALE, height * SCALE))


def unmatte(on_black: Image.Image, on_white: Image.Image) -> np.ndarray:
    """Recover a transparent image from two renders, on black and on white.

    A pixel of alpha a and colour c shows as a*c on black and a*c + (1 - a) on
    white, so the difference gives 1 - a. Returns premultiplied RGBA in [0, 1],
    the form a blur has to work on, or the transparent edges turn grey.
    """
    black = np.asarray(on_black, dtype=np.float32) / 255
    white = np.asarray(on_white, dtype=np.float32) / 255
    alpha = np.clip(1 - (white - black).mean(axis=2, keepdims=True), 0, 1)
    return np.concatenate([black, alpha], axis=2)


def blur(premul: np.ndarray, sigma: float) -> np.ndarray:
    """Gaussian blur of a float image (Pillow only blurs 8-bit modes)."""
    if sigma == 0:
        return premul
    return cv2.GaussianBlur(premul, (0, 0), sigmaX=sigma, borderType=cv2.BORDER_REPLICATE)


def smoothstep(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def progressive_blur(premul: np.ndarray) -> np.ndarray:
    """Blur growing from top to bottom, then a fade to transparent.

    The image is blurred at a few fixed radii, and each row mixes the two radii
    that frame its own target radius.
    """
    height = premul.shape[0]
    y = np.arange(height) / (height - 1)
    target = BLUR_MAX * np.exp(BLUR_GROWTH * (y - 1))

    radii = [0, 1, 2, 4, 8, 16, 32]
    radii = [r for r in radii if r < BLUR_MAX] + [BLUR_MAX]
    levels = [blur(premul, r) for r in radii]

    out = np.empty_like(premul)
    for row in range(height):
        r = target[row]
        upper = next(i for i, level_r in enumerate(radii) if level_r >= r)
        lower = max(upper - 1, 0)
        span = radii[upper] - radii[lower]
        w = 0.0 if span == 0 else (r - radii[lower]) / span
        out[row] = (1 - w) * levels[lower][row] + w * levels[upper][row]

    fade = 1 - smoothstep((y - FADE_START) / (1 - FADE_START))
    return out * fade[:, None, None]


def to_image(premul: np.ndarray) -> Image.Image:
    alpha = premul[..., 3:4]
    rgb = np.where(alpha > 1e-4, premul[..., :3] / np.maximum(alpha, 1e-4), 0)
    rgba = np.concatenate([np.clip(rgb, 0, 1), alpha], axis=2)
    return Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA')


def build_teaser() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for theme, suffix in [('dark', ''), ('light', '_light')]:
            on_black = render_rows(theme, '#000000', folder)
            on_white = render_rows(theme, '#ffffff', folder)
            teaser = to_image(progressive_blur(unmatte(on_black, on_white)))
            path = Path('badges') / f'more_projects{suffix}.webp'
            teaser.save(path, 'WEBP', quality=82, method=6)
            print(f'  ok  {path}  {teaser.width}x{teaser.height}  {path.stat().st_size // 1024} Ko')


if __name__ == '__main__':
    print('CND tile')
    build_cnd_tile()
    print('Highlight cards')
    build_cards()
    print('Teaser')
    build_teaser()
