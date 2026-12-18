#!/usr/bin/env python3
"""Draw a 16x16 egg texture for each Beyond the Bond dragon species.

Beyond the Bond gives every species' egg block the same dark placeholder
texture. This writes one texture per species into the pack's own resource
pack, which OpenLoader loads above the mods' resources:

    python3 tools/egg_textures.py            write the textures
    python3 tools/egg_textures.py --sheet F  also write an enlarged preview sheet to F

The egg model stacks eight boxes, and each box's side faces read the texture
rows with the same numbers as the box's height in the block, so texture row r
is roughly r pixels above the bottom of the egg (row 0 is the bottom). The
tops of the boxes read square rings around the texture's centre. Patterns are
drawn by height, and the output is the same on every run.
"""
import argparse
import colorsys
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "overrides/config/openloader/packs/dragons_edge_textures/assets/beyondthebond/textures/block"


def hexrgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def shade(rgb, amount):
    """Lighten (amount > 0) or darken (amount < 0) a colour, keeping its hue."""
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    l = max(0.0, min(1.0, l + amount))
    return tuple(round(c * 255) for c in colorsys.hls_to_rgb(h, l, s))


# base colour, pattern colour, pattern, pattern density
SPECIES = {
    "nightfury_egg":           ("#1b1d2b", "#3c4a78", "flecks", 0.16),
    "deadly_nadder_egg":       ("#2f6fb8", "#f2c94c", "spots", 0.20),
    "gronckle_egg":            ("#6b5137", "#3f2f22", "mottle", 0.45),
    "hideous_zippleback_egg":  ("#3f7d3a", "#c9c24a", "patches", 0.30),
    "monstrous_nightmare_egg": ("#b8401f", "#2a1410", "flecks", 0.22),
    "skrill_egg":              ("#4b3478", "#8fd3ff", "lightning", 0.0),
    "terrible_terror_egg":     ("#5fae3c", "#d9622b", "spots", 0.16),
    "whispering_death_egg":    ("#d9d6cf", "#8a8578", "rings", 0.0),
    "speed_stinger_egg":       ("#1f5e6b", "#e8873a", "stripes", 0.0),
    "hobgobbler_egg":          ("#7a7350", "#d8cfa4", "spots", 0.14),
    "deathgripper_egg":        ("#d4a52c", "#5a1a14", "tiger", 0.0),
}


def draw(name, base, mark, pattern, density):
    rnd = random.Random(name)
    base, mark = hexrgb(base), hexrgb(mark)
    img = Image.new("RGBA", (16, 16))
    px = img.load()
    # Diagonal lines for the Skrill's lightning, and each column's offset for the tiger stripes.
    bolts = set()
    for start in (2, 9):
        x, y = start, 15
        while y >= 0:
            bolts.add((x % 16, y))
            y -= 1
            x += rnd.choice((-1, 1, 1))
    tiger = [rnd.randint(-1, 1) for _ in range(16)]
    patches = [(rnd.randint(0, 15), rnd.randint(0, 15)) for _ in range(9)]
    for y in range(16):
        height = y / 15  # 0 at the bottom of the egg, 1 at the top
        for x in range(16):
            c = shade(base, 0.08 * (height - 0.5) + rnd.uniform(-0.025, 0.025))
            on = False
            if pattern in ("spots", "flecks"):
                on = rnd.random() < density
            elif pattern == "mottle":
                on = rnd.random() < density * (0.6 + 0.8 * ((x * 7 + y * 5) % 4) / 3)
            elif pattern == "patches":
                on = any((x - px_) ** 2 + (y - py_) ** 2 <= rnd.choice((1, 2, 2, 4)) for px_, py_ in patches)
            elif pattern == "lightning":
                on = (x, y) in bolts
            elif pattern == "rings":
                on = y in (3, 6, 10, 13)
            elif pattern == "stripes":
                on = (y + (x // 4)) % 5 == 0
            elif pattern == "tiger":
                on = (y + tiger[x]) % 4 == 0 and rnd.random() < 0.85
            if on:
                c = shade(mark, rnd.uniform(-0.04, 0.04))
            px[x, y] = c + (255,)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", help="also write an enlarged preview of every texture to this file")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    images = []
    for name, spec in SPECIES.items():
        img = draw(name, *spec)
        img.save(OUT / f"{name}.png", optimize=True)
        images.append(img)
    if args.sheet:
        sheet = Image.new("RGBA", (len(images) * 136, 136), (40, 40, 40, 255))
        for i, img in enumerate(images):
            sheet.paste(img.resize((128, 128), Image.NEAREST), (i * 136 + 4, 4))
        sheet.save(args.sheet)
    print(f"wrote {len(images)} textures to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
