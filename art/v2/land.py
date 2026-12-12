"""Native clustered ground, banks and combat terrain. All indices are display-only."""

import json
import random
from PIL import Image, ImageDraw
from studio import canvas, save, sheet


def ramp(s):
    return ["#" + k for k in s.split()]


# Recess, shade, local colour, sun, glint.
GRASS = {
    "north": "233e41 30554c 406953 507958 789656",
    "northeast": "734639 96573e aa6847 c27e4c de9e61",
    "central": "233e40 315645 436e4a 567f4d 80a453",
    "south": "194348 245d4e 338156 49935a 7cb85f",
    "forest": "17343a 204538 2a5342 345e46 487352",
    "frozen": "3e637b 61869b 7e9ead 90b4bf b6d1cb",
    "desert": "8b523f a76946 b77d53 c68c5d dba36d",
    "infernal": "221f32 302739 3f303f 4b3542 69404b",
}
WATER = {
    "north": "15384a 205962 297975 4d9b8b a1dac0",
    "northeast": "1d403f 275658 357371 588c79 a8ce92",
    "central": "163348 1e4d60 216b75 388b8a 9fdbc1",
    "south": "12395b 155d77 198998 35acaa 99e3ce",
}
STONE = [
    "",
    "414449 565955 686b62 77806c 92947c",
    "795141 946344 ac7950 c79864 dbb67a",
    "302d3c 423943 504449 5c5050 75605a",
    "",
    "47323a 704439 90573d ae7249 d69b62",
    "987549 ad895c c3a06b d1b478 e7cb8c",
    "6c625a 857a67 998e76 ab9f84 c5b493",
    "",
    "513839 674038 784c38 885b3f a87351",
    "3a3039 493942 57454a 644e50 795e56",
    "",
    "794349 8b5044 a15c46 b77254 d08f68",
    "323746 434e57 506070 617687 8095a1",
    "283946 344b55 446168 547b7c 83a992",
    "4c4a4c 66605a 7b7769 8e8873 a69e87",
]


def tuft(d, x, y, c, bright=False):
    d.line((x - 2, y, x + 2, y), c[1])
    d.line((x - 1, y - 1, x - 3, y - 3), c[3])
    d.line((x, y - 1, x + 1, y - 5), c[4] if bright else c[3])
    d.line((x + 1, y - 1, x + 3, y - 3), c[3])


def texture(n, c, v, kind):
    a, b, m, l, h = c
    im, d = canvas(n, n, m)
    rng = random.Random(911 + v * 79 + n)
    if kind == "paver":
        d.rectangle((0, 0, n - 1, n - 1), fill=b)
        for row, y in enumerate(range(0, n, 8)):
            x = -(v % 2 + row) % 2 * -6
            while x < n:
                w = rng.choice([9, 13, 17])
                end = x + w - 2
                color = rng.choice([m, m, m, l])
                d.polygon(
                    [
                        (x + 1, y),
                        (end - 2, y),
                        (end, y + 2),
                        (end, y + 5),
                        (end - 1, y + 6),
                        (x + 1, y + 6),
                        (x, y + 5),
                        (x, y + 1),
                    ],
                    color,
                )
                d.line((x + 1, y, end - 2, y), l if color == m else h)
                d.line((x + 1, y + 6, end, y + 6), a if v == 2 and row == 1 else b)
                if rng.randrange(4) == 1:
                    d.line((x + 2, y + 2, x + 4, y + 2), l)
                if end < n - 4 and rng.randrange(3) == 0:
                    d.line((end - 3, y, end - 5, y + 2, end - 4, y + 4), b)
                x += w
    elif kind == "planks":
        for i in range(0, n, 4):
            d.line((0, i, n, i), a)
            d.line((0, i + 1, n, i + 1), l)
            x = rng.randrange(2, 9)
            d.line((x, i + 3, x + 5, i + 3), b)
            if i // 4 == v:
                d.line((x, i, x, i + 3), a)
                d.point((x + 2, i + 2), h)
    elif kind == "water":
        for j in range(2):
            x = (v * 7 + j * 9) % n
            y = 2 + ((v + 1) * 3 + j * 7) % 12
            d.polygon(
                [
                    (x - 5, y),
                    (x, y - 1),
                    (x + 4, y),
                    (x + 8, y),
                    (x + 2, y + 1),
                    (x - 2, y + 1),
                ],
                b if j == 0 else l,
            )
            if j and v == 2:
                d.line((x, y, x + 3, y), h)
    else:
        for i in range(n // 4):
            x, y = rng.randrange(-2, n), rng.randrange(1, n + 2)
            color = rng.choice([l, b, m])
            d.polygon(
                [
                    (x - 5, y),
                    (x - 2, y - 2),
                    (x + 1, y - 2),
                    (x + 2, y - 1),
                    (x + 5, y - 1),
                    (x + 5, y + 1),
                    (x, y + 2),
                    (x - 4, y + 1),
                ],
                color,
            )
        if kind == "field" and v != 1:
            for j in range(n // 16):
                tuft(
                    d,
                    5 + (v * 7 + j * 17) % (n - 8),
                    6 + (v * 3 + j * 11) % (n - 6),
                    c,
                    v == 2,
                )
        elif kind == "earth":
            x = 4 + v * 2
            y = 11 - v * 2
            d.line((x - 1, y + 1, x + 3, y + 1), b)
            d.line((x, y, x + 2, y), l)
            d.line((x + 5, y - 2, x + 6, y - 2), l)
        elif kind in ("magma", "ice"):
            path = [(-1, 22), (6, 17), (13, 19), (17, 12), (26, 13), (32, 8)]
            d.line(path, b, 7)
            d.line(path, l, 4)
            d.line(path, h, 1)
            d.line((17, 12, 14, 5, 17, 2), l, 2)
            if v & 1:
                im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    return im


def border(size, mask, colors, water=False, grass=False):
    im = Image.new("RGBA", (size, size))
    a, b, m, l, h = colors
    for i in range(4):
        if not mask & (1 << i):
            continue
        strip, d = canvas(size, size)
        for x in range(size):
            y = (0, 0, 1, 1, 1, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0, 0)[(x + i * 3) % 16]
            d.line((x, 0, x, y + 3), a if water else b)
            d.line((x, 0, x, y + 1), m)
            if x % 11 < 7:
                d.point((x, y), l)
            if water and 2 < x % 14 < 10:
                d.point((x, y + 4), h)
            if grass and x % 9 < 4:
                d.point((x, y + 2), l)
        im.alpha_composite(strip.rotate(-90 * i))
    return im


def town(region):
    g = ramp(GRASS[region])

    def cell(x, y):
        i = 8 * y + x
        v = i % 4
        k = i // 4
        if i >= 80:
            return border(
                16,
                i % 16,
                ramp("153848 38515a 776045 b4945d 8ed3c3")
                if i < 96
                else g
                if i < 112
                else ramp(STONE[15]),
                i < 96,
                96 <= i < 112,
            )
        if i >= 64:
            im, d = canvas(16, 16)
            if i < 68:
                d.line((0, 1, 15, 1), "#d09c67")
                d.line((0, 2, 15, 2), "#604233")
            elif i < 72:
                tuft(d, 4 + 2 * v, 9 + v, g, True)
            elif i < 76:
                d.line((2, 6 + v, 12, 6 + v), ramp(WATER[region])[4])
            else:
                d.rectangle((6, 6, 9, 9), "#593a48")
            return im
        if k == 8:
            return texture(16, ramp(WATER[region]), v, "water")
        if k in (0, 4, 11) or (region == "northeast" and k == 6):
            im = texture(16, g, v, "earth" if region == "northeast" else "field")
            if k == 11:
                d = ImageDraw.Draw(im)
                for xx, yy in [(4, 7), (11, 12)]:
                    tuft(d, xx, yy, g)
                    d.rectangle(
                        (xx - 1, yy - 4, xx + 1, yy - 3),
                        ["#fbb177", "#ffd687", "#ee9490", "#cfbedb"][v],
                    )
            return im
        pal = STONE[k]
        if k == 1:
            pal = {
                "north": "34434a 435858 526b67 677e70 859783",
                "south": "44575e 637670 7b8879 8e9a85 abb396",
                "northeast": STONE[2],
            }.get(region, pal)
        return texture(
            16,
            ramp(pal),
            v,
            "planks" if k == 5 else "earth" if k in [6, 9, 10] else "paver",
        )

    return sheet(16, 16, 8, 16, cell)


def wilderness(world):
    g = ramp(GRASS[world])
    path = ramp(
        {
            "forest": "3c3937 50463b 655942 75634a 8b7959",
            "desert": STONE[2],
            "frozen": "36445e 475974 576f88 67889f 85a1b1",
            "infernal": STONE[3],
        }[world]
    )
    other = ramp(
        {
            "forest": "173538 224336 2d5a39 3f7346 659451",
            "desert": STONE[6],
            "frozen": "244268 305780 397aa2 5cb4ca bce6ed",
            "infernal": "451f30 76343b 9c4136 e56637 ffb859",
        }[world]
    )

    columns = 10

    def cell(x, y):
        i = x + y * columns
        material = i // 20
        variant = i % 20
        mask = max(0, variant - 4)
        color = [g, path, other][material]
        kind = {
            "infernal": "magma",
            "frozen": "ice",
            "forest": "field",
            "desert": "earth",
        }
        mode = [
            "field" if world == "forest" else "earth",
            "earth" if world == "forest" else "paver",
            kind[world],
        ][material]
        im = texture(32, color, variant % 4, mode)
        if mask:
            im.alpha_composite(border(32, mask, g, grass=True))
        return im

    return sheet(32, 32, columns, 6, cell)


def paint(root):
    for region in WATER:
        name = "haven" if region == "central" else "regions/" + region
        save(root, name + "/city-tiles", town(region))
    atlas = root / "haven/city-atlas.json"
    meta = json.loads(atlas.read_text())
    meta["tiles"].update(frames=128, edgeOffsets={"bank": 80, "verge": 96, "kerb": 112})
    atlas.write_text(json.dumps(meta, indent=2) + "\n")
    for world in ["forest", "frozen", "desert", "infernal"]:
        t = wilderness(world)
        save(root, "worlds/" + world + "/tiles", t)
    rng = random.Random(885)
    save(
        root,
        "forest/ground",
        sheet(
            32,
            32,
            8,
            8,
            lambda x, y: texture(32, ramp(GRASS["forest"]), rng.randrange(32), "field"),
        ),
    )
