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

# Actual animation order, including the two poses held on the attack clock.
board("NOWRIFT     /     Wind-up, release, recoil and collapse", 672, 480)
for col, name in enumerate(
    [
        "Idle",
        "Walk",
        "Step",
        "Walk",
        "Breathe",
        "Wind-up",
        "Attack",
        "Hit",
        "Fall",
        "Core",
    ]
):
    label(20 + col * 64, 48, name, 12)
for row, world in enumerate(worlds):
    y = 74 + row * 100
    label(16, y, world.upper())
    for col, frame in enumerate([0, 1, 2, 3, 8, 9, 4, 5, 6, 7]):
        put(cell("worlds/" + world + "/boss", 64, 64, frame), 16 + col * 64, y + 20)
save("guardians", 2)

# Preserve the before/after pairing, including the HUD. Each column uses the
# same crop of the corresponding browser capture. No redrawing or scaling.
if (out.parent / "before" / "north.png").exists() and (out / "north.png").exists():
    board("NOWRIFT      /      7e8fc90", 1264, 48 + 5 * 438)
    label(640, 12, "RIVERLIGHT      /      V2", 17)
    for i, (name, title, left, top) in enumerate(
        [
            ("north", "NORTH     /     Wiang Mekha", 454, 87),
            ("northeast", "NORTHEAST     /     Nakhon Hinsai", 430, 87),
            ("central", "CENTRAL     /     Rift Heaven", 340, 87),
            ("south", "SOUTH     /     Samut Khram", 444, 87),
            ("guardian", "WHISPERING FOREST     /     Practice guardian", 415, 462),
        ]
    ):
        y = 48 + i * 438
        label(16, y, title, 15)
        for side, path in enumerate([out.parent / "before", out]):
            with Image.open(path / (name + ".png")) as src:
                im.paste(
                    src.crop((left, top, left + 608, top + 392)),
                    (16 + side * 624, y + 26),
                )
    save("comparison")

# Compare the same pose across four silhouettes. This inspection sequence holds
# the tell for longer than a cast and does not drive the game's animation clock.
if Path("art/v2/sources.json").exists():
    sequence = []
    for tick, frame in enumerate(
        [
            0,
            0,
            8,
            8,
            0,
            0,
            1,
            2,
            3,
            2,
            1,
            2,
            3,
            2,
            9,
            9,
            9,
            9,
            4,
            4,
            0,
            8,
            5,
            5,
            0,
            8,
            6,
            6,
            7,
            7,
            None,
            None,
        ]
    ):
        board("RIVERLIGHT     /     Guardian poses and regional seals", 872, 368)
        d.line((18, 48, 853, 48), fill="#45565a", width=1)
        for i, (world, title) in enumerate(
            [
                ("forest", "Whispering Forest"),
                ("desert", "Lost Desert"),
                ("frozen", "Frozen Abyss"),
                ("infernal", "Infernal Depths"),
            ]
        ):
            x = 112 + 216 * i
            if i:
                d.line((x - 108, 74, x - 108, 339), fill="#304354")
            d.text(
                (x, 78),
                title,
                font=ImageFont.load_default(size=16),
                anchor="mm",
                fill="#f6e6c7",
            )
            sprite = "worlds/" + world + "/boss"
            if frame is not None:
                put(
                    cell(sprite, 64, 64, frame).resize(
                        (128, 128), Image.Resampling.NEAREST
                    ),
                    x - 64,
                    91,
                )
            pos = tick - 14
            if 0 <= pos < 16:
                vfx = cell("pixel/skills/" + world, 48, 48, pos % 8, pos // 8)
                put(vfx.resize((96, 96), Image.Resampling.NEAREST), x - 48, 231)
        for i in range(32):
            x = 21 + i * 26
            d.rectangle(
                (x, 345, x + 22, 347), fill="#e8bd75" if i <= tick else "#425262"
            )
        sequence.append(im.quantize(colors=256, dither=Image.Dither.NONE))
    sequence[0].save(
        out / "poses.gif",
        save_all=True,
        append_images=sequence[1:],
        loop=0,
        duration=120,
        disposal=2,
    )

if Path("art/v2/sources.json").exists():
    board("NOWRIFT     /     Three materials and directional borders", 696, 509)
    for j, world in enumerate(worlds):
        x, y = 20 + j % 2 * 338, 50 + j // 2 * 228
        label(x, y, world.upper())
        put(load("worlds/" + world + "/tiles"), x, y + 23)
    save("terrain", 2)
