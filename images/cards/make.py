#!/usr/bin/env python3
"""Draws the release pictures in images/cards/: a screenshot with the mod's logo on its left.

    python3 images/cards/make.py [folder holding the mods' repos, default: the one this repo is in]

Each scene is drawn twice: wide/ (16:9: Bluesky, Mastodon, Tumblr) and tall/ (4:5: Instagram, whose profile grid
cuts every picture to 3:4 about its middle, so a logo at the far left of a wide one would be lost there).
announce.py gives each release the scene that was used longest ago. Needs Pillow; the workflow does not run this."""
import os
import sys
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
# set: (logo, folder of screenshots, [(screenshot, where the tall crop looks: 0 left .. 1 right)])
SETS = {
    "cityworld": ("CityWorld-ReForged/branding/cityworld-banner.png", "CityWorld-ReForged/screengrabs", [
        ("cityworld-highrise-district-in-golden-hour", .55), ("giant-flowers-downtown", .5),
        ("cityworld-aurora-over-the-high-street", .5), ("bop-fungi-meet-the-skyline", .35),
        ("cityworld-waterfront-towers-at-sunset", .2), ("cityworld-looking-up-at-the-towers-by-night", .55),
        ("cityworld-lit-towers-over-the-park-by-night", .5)]),
    "citykit": ("CityWorld-CityKit/art/logo/wordmark.png", "CityWorld-CityKit/screenshots", [
        ("car-park", .8), ("shop-aisle", .5), ("station-trains", .5), ("wrecked-cars", .75), ("mill-street", .5),
        ("clothes-shop", .5), ("train-at-platform", .45), ("kitchen", .35)]),
    "cyberpunk": ("CityWorld-Cyberpunk/art/logo/wordmark.png", "CityWorld-Cyberpunk/screenshots", [
        ("market-street-truck", .6), ("corporate-pyramid", .45), ("maglev-viaduct", .5), ("shopping-street", .5),
        ("skyline", .5), ("neon-canyon", .5), ("market-corner", .6), ("megabuilding", .5)]),
}
WIDE, TALL = (1600, 900), (1080, 1350)


def cover(im, size, at):
    """Cut `im` to the shape of `size`, looking at `at` across its width, and scale it."""
    w, h = im.size
    k = min(w / size[0], h / size[1])
    cw, ch = size[0] * k, size[1] * k
    x, y = (w - cw) * at, (h - ch) / 2
    return im.resize(size, Image.LANCZOS, box=(x, y, x + cw, y + ch))


def shade(im, tall):
    """Darken the side the logo stands on, so that it reads on a bright sky too."""
    n = 256
    ramp = Image.new("L", (1, n) if tall else (n, 1))
    for i in range(n):
        t = (i / n - .52) / .48 if tall else 1 - i / n / .62
        v = int(205 * max(0, min(1, t)) ** .8)
        ramp.putpixel((0, i) if tall else (i, 0), v)
    im.paste((8, 10, 16), (0, 0), ramp.resize(im.size, Image.BICUBIC))


def put(im, logo, width, x, y):
    lg = logo.resize((width, round(logo.height * width / logo.width)), Image.LANCZOS)
    glow = Image.new("L", im.size, 0)
    glow.paste(lg.getchannel("A"), (x, y(lg.height) + 6))
    im.paste((0, 0, 0), (0, 0), glow.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * .8)))
    im.paste(lg, (x, y(lg.height)), lg)


def main():
    root = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "../../.."))
    for name, (logo, folder, scenes) in SETS.items():
        lg = Image.open(os.path.join(root, logo)).convert("RGBA")
        lg = lg.crop(lg.getchannel("A").point(lambda v: 255 * (v > 24)).getbbox())
        for shape in ("wide", "tall"):
            os.makedirs(os.path.join(HERE, name, shape), exist_ok=True)
        for n, (scene, at) in enumerate(scenes, 1):
            src = Image.open(os.path.join(root, folder, scene + ".jpg")).convert("RGB")
            out = f"{n:02d}-{scene.removeprefix('cityworld-')}.jpg"
            im = cover(src, WIDE, .5)
            shade(im, False)
            put(im, lg, 640, 60, lambda h: (WIDE[1] - h) // 2)
            im.save(os.path.join(HERE, name, "wide", out), quality=88, optimize=True)
            im = cover(src, TALL, at)
            shade(im, True)
            put(im, lg, 860, 70, lambda h: TALL[1] - h - 90)
            im.save(os.path.join(HERE, name, "tall", out), quality=88, optimize=True)
        print(name, len(scenes), "scenes")


if __name__ == "__main__":
    main()
