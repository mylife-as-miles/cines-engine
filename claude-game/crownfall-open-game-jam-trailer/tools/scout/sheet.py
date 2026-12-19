"""Contact sheet of the scouting stills: out/capture/scout-sheet.jpg.

    python3 tools/scout/sheet.py            (system python3 has Pillow)

Each tile is a still scaled to a fixed height, labelled with its folder and name. Stills listed in EXCLUDE are left
out (failed attempts, duplicates). Never include a frame of the Elderbloom village (Fab NoAI): those stills are only
ever written under out/capture/legacy/elderbloom/, which this sheet skips.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / 'out' / 'capture'
ORDER = ['legacy', 'chronicles', 'mobile']
EXCLUDE = {
    'desktop-01-opening-titles',           # the title film under its hint (use the film file instead)
    'bacuch-ultra-1920-01-loading-4s',     # the same loading card as the mobile-profile run
    'bacuch-ultra-1920-01-loading-30s',
    'bacuch-mobil-1920-01-loading-4s',
    'desktop-25-library-shelf',            # nearly the same frame as desktop-24
}
TILE_H, COLS, PAD, LABEL = 270, 4, 12, 30


def font(size):
    for name in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', '/usr/share/fonts/dejavu/DejaVuSans.ttf']:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def main():
    shots = []
    for folder in ORDER:
        for p in sorted((CAP / folder).glob('*.png')):
            if p.stem in EXCLUDE or 'error' in p.stem:
                continue
            shots.append((folder, p))
    tiles = []
    for folder, p in shots:
        im = Image.open(p).convert('RGB')
        w = round(im.width * TILE_H / im.height)
        tiles.append((folder, p.stem, im.resize((w, TILE_H), Image.LANCZOS)))
    tile_w = max(t[2].width for t in tiles)
    rows = (len(tiles) + COLS - 1) // COLS
    sheet = Image.new('RGB', (PAD + COLS * (tile_w + PAD), PAD + rows * (TILE_H + LABEL + PAD)), (14, 12, 10))
    draw = ImageDraw.Draw(sheet)
    f = font(16)
    for i, (folder, name, im) in enumerate(tiles):
        x = PAD + (i % COLS) * (tile_w + PAD)
        y = PAD + (i // COLS) * (TILE_H + LABEL + PAD)
        sheet.paste(im, (x + (tile_w - im.width) // 2, y))
        draw.text((x + 4, y + TILE_H + 6), f'{folder}/{name}', fill=(230, 200, 140), font=f)
    out = CAP / 'scout-sheet.jpg'
    sheet.save(out, quality=88)
    print(out, sheet.size, len(tiles), 'stills')


if __name__ == '__main__':
    main()
