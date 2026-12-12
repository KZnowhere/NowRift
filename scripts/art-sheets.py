"""Small review boards. All crops use native source rectangles, integer enlargement only."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import sys

out = Path(sys.argv[1] if len(sys.argv) > 1 else "work/audit")
out.mkdir(parents=True, exist_ok=True)


def load(path):
    return Image.open("public/assets/" + path + ".png").convert("RGBA")


def cell(path, w, h, x, y=0):
    return load(path).crop((x * w, y * h, x * w + w, y * h + h))


def board(title, w, h):
    global im, d
    im = Image.new("RGB", (w, h), "#172432")
    d = ImageDraw.Draw(im)
    label(16, 12, title, 17)


def label(x, y, s, size=13):
    d.text((x, y), s, font=ImageFont.load_default(size=size), fill="#efcb8b")


def put(pic, x, y):
    im.paste(pic, (x, y), pic)


def save(name, scale=1):
    im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST).save(
        out / (name + ".png"), optimize=True
    )


regions = ["north", "northeast", "central", "south"]
worlds = ["frozen", "desert", "infernal", "forest"]
board("NOWRIFT    /    Capitals      +      wilderness", 1060, 820)
for i, (r, w) in enumerate(zip(regions, worlds)):
    p = "regions/" + r + "/city-"
    y = 39 + 195 * i
    label(16, y, r.upper() + "    /    " + w)
    for j, n in enumerate(["forge", "guild", "market-hall" if i == 2 else "market"]):
        a = load(p + n)
        put(a, 14 + 170 * j, y + 175 - a.height)
    for j in range(3):
        put(cell(p + "trees", 96, 128, 0, j), 534 + 96 * j, y + 42)
    put(
        load("haven/city-tiles" if i == 2 else p + "tiles").crop((0, 0, 128, 128)),
        835,
        y + 42,
    )
    for j in range(3):
        put(cell(p + "residents", 48, 48, 0, j * 3), 971, y + 30 + j * 48)
save("capitals")
board("NOWRIFT    /    Motion, materials and silhouettes", 700, 611)
for i, c in enumerate(["wanderer", "sentinel", "strider"]):
    p = "characters/layers/" + c + "/"
    for j, f in enumerate([0, 5, 11, 13, 17, 18, 20, 23, 26, 52, 78, 0, 0, 0]):
        a = Image.new("RGBA", (48, 48))
        parts = [
            "back-tide",
            "body",
            "skin-" + ["warm", "umber", "pale"][i],
            "pants-base",
            "inner-tide",
        ]
        if j > 10:
            parts += ["outfit-boots-forest-2", "armor-desert-2"]
        parts += ["face-calm", "hair-" + ["short", "braid", "crest"][i]]
        if j == 13:
            parts += ["head-desert-2"]
        for part in parts:
            a.alpha_composite(cell(p + part, 48, 48, f % 26, f // 26))
        put(a, 14 + j * 48, 36 + i * 49)
put(load("characters/weapon-evolution"), 15, 205)
for i, w in enumerate(worlds):
    p = "worlds/" + w + "/"
    for j, n in enumerate(["slime", "goblin", "wolf", "caster", "elite"]):
        put(cell(p + n, 32, 32, 0), 223 + j * 33, 202 + 33 * i)
    put(cell(p + "boss", 64, 64, 0), 404 + 70 * i, 200)
    put(cell(p + "boss", 64, 64, 4), 404 + 70 * i, 265)
for i, v in enumerate(["fire", "frost", "lightning", "arcane", "physical"]):
    for j, f in enumerate([0, 1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 13, 15]):
        put(cell("pixel/skills/" + v, 48, 48, f % 8, f // 8), 14 + 48 * j, 353 + 49 * i)
save("motion", 2)
