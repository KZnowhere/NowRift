"""Water, brass and painted wood for the public squares."""

from town import crown, post, lamp, pediment, wood, ink, mint, slate, gold, pot, masonry
from studio import canvas, save
from land import ramp
from PIL import Image
from math import sin, cos, pi

stone = ramp("182034 293042 475669 829194 c4c9ab")
water = ramp("143454 185369 1e828d 52c7bd c5ffe6")


def basin():
    im, d = canvas(112, 104)
    d.ellipse((4, 47, 109, 103), "#0b182b98")

    def rim(y, rx, ry, c):
        d.polygon(
            [
                (
                    56 + round(rx * cos((i + 0.5) * pi / 6)),
                    y + round(ry * sin((i + 0.5) * pi / 6)),
                )
                for i in range(12)
            ],
            c,
        )

    for y, c in [(74, ink), (72, stone[3]), (70, stone[1]), (62, stone[0])]:
        rim(y, 54, 28, c)
    for i in range(7):
        x = 56 + round(52 * cos(i * pi / 6))
        y = 61 + round(26 * sin(i * pi / 6))
        d.rectangle((x - 2, y, x + 2, y + 11), stone[1], ink)
        d.line((x - 1, y, x - 1, y + 9), gold[3])
    for y, c in [(63, stone[2]), (60, stone[4]), (58, stone[3])]:
        rim(y, 54, 28, c)
    for radius, c in [(49, gold[4]), (47, stone[0]), (44, water[1]), (42, water[2])]:
        rim(59, radius, radius // 2, c)
    for w in (36, 28, 16):
        d.arc((56 - w, 58 - w // 2, 56 + w, 58 + w // 2), 21, 151, water[3])
    for x, y in [(19, 60), (28, 51), (84, 52), (85, 64), (51, 77), (68, 71), (25, 66)]:
        d.line((x - 3, y, x + 4, y), water[3])
        d.line((x - 2, y - 1, x + 1, y - 1), water[4])
    for r, y in [(14, 63), (10, 56), (7, 50), (19, 39), (22, 35)]:
        d.ellipse((56 - r, y - r // 3, 56 + r, y + r // 3), stone[2], ink)
        d.arc((56 - r, y - r // 3, 56 + r, y + r // 3), 15, 160, gold[3], 2)
        if y == 50:
            post(d, 56, 38, 56, stone, 10)
    d.ellipse((36, 27, 76, 39), water[2], stone[4], 2)
    d.arc((38, 29, 74, 37), 13, 165, water[3], 2)
    for s in [-1, 1]:
        for dx, ex, h in [(12, 19, 68), (18, 28, 58)]:
            x = 56 + s * dx
            tx = 56 + s * ex
            d.line([(x, 36), (x + s * 3, 38), (tx, h)], water[3], 3)
            d.line([(x, 36), (x + s * 3, 38), (tx, h)], water[4])
            d.ellipse((tx - 5, h - 1, tx + 5, h + 2), outline=water[4])
        d.polygon([(56, 34), (56 + s * 10, 21), (56 + s * 6, 33)], gold[2], gold[4])
    d.polygon([(56, 4), (64, 17), (56, 31), (48, 17)], mint[2], gold[3], 2)
    d.polygon([(56, 7), (56, 25), (50, 17)], water[4])
    d.line((56, 8, 61, 17, 56, 21), mint[4])
    for x in [19, 56, 93]:
        y = 87 if x == 56 else 79
        d.polygon(
            [(x, y - 4), (x + 5, y + 1), (x, y + 7), (x - 5, y + 1)], gold[2], ink
        )
        d.rectangle((x - 1, y, x + 1, y + 2), water[3])
    return im


def fixture(kind, w, h):
    im, d = canvas(w, h)
    x, y = w // 2, h - 5
    d.ellipse((1, y - 6, w - 2, y + 4), "#0d18298a")
    if kind == "chest":
        d.rounded_rectangle((3, y - 26, w - 4, y - 2), 5, wood[2], ink, 2)
        for j in range(y - 23, y - 3, 4):
            d.line((6, j, w - 7, j), wood[3])
        d.line((4, y - 16, w - 5, y - 16), ink, 3)
        for dx in [7, w - 11]:
            d.rectangle((dx, y - 25, dx + 3, y - 4), gold[2], gold[0])
            d.line((dx + 1, y - 24, dx + 1, y - 7), gold[4])
        d.rectangle((x - 5, y - 20, x + 5, y - 11), gold[3], ink)
        d.polygon([(x, y - 19), (x + 3, y - 16), (x, y - 12), (x - 3, y - 16)], mint[2])
        d.point((x, y - 17), mint[4])
    elif kind == "dummy":
        post(d, x, 12, y)
        d.rectangle((2, 20, w - 3, 25), wood[2], ink)
        d.line((3, 21, w - 4, 21), wood[4])
        d.rounded_rectangle((x - 10, 18, x + 10, y - 8), 5, gold[1], ink)
        for j in range(x - 8, x + 10, 3):
            d.line((j, 20, j, y - 10), gold[3])
        for j in [24, 34]:
            d.line((x - 10, j, x + 10, j), wood[0], 3)
        d.ellipse((x - 8, 3, x + 8, 19), gold[2], ink)
        d.arc((x - 7, 5, x + 7, 19), 160, 275, gold[4], 2)
        d.line((x - 7, 11, x + 7, 11), wood[1], 3)
        d.rectangle((x - 9, 16, x + 9, 20), "#ce3e35", ink)
        for r, c in [(7, ink), (6, "#af343a"), (4, "#efd788"), (2, "#af343a")]:
            d.ellipse((x - r, 30 - r, x + r, 30 + r), c)
    else:
        for u in [6, w - 7]:
            post(d, u, 15, y)
        d.rectangle((2, y - 30, w - 3, y - 9), wood[1], ink, 2)
        for a, b in [(5, y - 26), (x, y - 24)]:
            d.rectangle((a, b, a + x - 8, b + 12), gold[4], gold[1])
            for j in range(3):
                d.line((a + 2, b + 3 + j * 3, a + x - 11, b + 3 + j * 3), wood[2])
            d.ellipse((a + 2, b - 1, a + 4, b + 1), "#e5353a")
        crown(d, x, y - 37, x - 3, 6, mint)
    return im


def pavilion(name, w, h):
    im, d = canvas(w, h)
    c = w // 2
    d.ellipse((4, h - 13, w - 4, h - 1), "#12172988")
    if name == "watchtower":
        masonry(d, 14, 67, w - 14, h - 9, stone)
        for y in [89, 124, 159]:
            d.rectangle((24, y - 16, 39, y), ink)
            d.rectangle((28, y - 13, 35, y - 2), gold[2])
            post(d, 31, y - 15, y - 1, wood, 3)
            d.rectangle((9, y, w - 10, y + 5), wood[1], ink)
            d.line((10, y + 1, w - 11, y + 1), gold[3])
        crown(d, c, 43, 30, 25, mint)
        crown(d, c, 14, 23, 26, mint)
    else:
        for u in [17, w - 18]:
            post(d, u, h - 74, h - 4, wood, 9)
            lamp(d, u + (10 if u < c else -10), h - 54)
        crown(
            d,
            c,
            h - 98,
            c - 7,
            37,
            mint if w < 100 else ramp("331a2e 762234 a23631 c95333 ec9041"),
        )
        pediment(d, c, h - 84, 21, 26, mint)
        if w < 100:
            d.rectangle((27, h - 17, w - 28, h - 5), stone[2], ink)
            d.ellipse((33, h - 45, w - 34, h - 17), mint[1], gold[3], 2)
            d.polygon(
                [(c, h - 43), (c + 7, h - 31), (c, h - 19), (c - 7, h - 31)],
                mint[4],
                gold[3],
            )
            pot(d, 13, h - 5, True)
        else:
            for u in range(43, w - 33, 21):
                d.polygon(
                    [(u - 6, 57), (u + 6, 57), (u, 74)],
                    mint[3] if u % 2 else gold[3],
                    ink,
                )
    return im


def return_gate():
    """Portable cousin of the capital gate. The bright split stays legible at 18 px."""
    im, d = canvas(90, 105)
    d.ellipse((1, 80, 88, 104), "#101e3588")
    for y, w in [(94, 43), (89, 39), (84, 34)]:
        d.polygon(
            [
                (45 - w, y),
                (52 - w, y - 4),
                (38 + w, y - 4),
                (45 + w, y),
                (42 + w, y + 5),
                (48 - w, y + 5),
            ],
            stone[1],
            ink,
        )
        d.line((46 - w, y, 44 + w, y), stone[3], 2)
        d.line((51 - w, y + 3, 39 + w, y + 3), gold[2])
        for x in (45 - w // 2, 45, 45 + w // 2):
            d.line((x, y, x - 2, y + 4), stone[0])
    for n, c in [
        (0, ink),
        (2, stone[3]),
        (4, stone[2]),
        (9, gold[2]),
        (10, gold[4]),
        (11, ink),
        (13, water[3]),
        (15, mint[2]),
        (18, mint[0]),
    ]:
        d.ellipse((9 + n, 4 + n, 81 - n, 91 - n), c)
    for j in range(16):
        a = pi * j / 8
        x, y = 45 + round(31 * cos(a)), 48 + round(38 * sin(a))
        d.polygon([(x - 5, y), (x, y - 6), (x + 5, y), (x, y + 6)], stone[1], gold[2])
        d.polygon([(x - 2, y), (x, y - 3), (x + 2, y), (x, y + 3)], mint[4])
        d.point((x - 1, y - 1), water[4])
    for s in [-1, 1]:
        x = 45 + 31 * s
        post(d, x, 53, 87, slate, 12)
        d.polygon([(x - 8, 54), (x, 34), (x + 8, 54)], mint[2], ink, 2)
        d.line((x - 6, 53, x, 37, x + 6, 53), gold[3], 2)
        d.line((x - 3, 51, x, 41, x, 52), water[4])
        d.line((x + 2, 60, x + 2, 80), gold[1])
        d.line((x, 60, x, 69), gold[4])
        d.rectangle((x - 7, 82, x + 7, 86), stone[2], ink)
        d.line((x - 6, 83, x + 6, 83), gold[3])
    for i in range(4):
        d.arc(
            (29 + i, 23 + i * 2, 61 - i, 73 - i * 2),
            i * 111,
            i * 111 + 124,
            water[2 + i % 2],
        )
    d.polygon([(45, 1), (54, 11), (45, 23), (36, 11)], gold[2], ink)
    d.line((37, 11, 45, 2, 53, 11), gold[4], 2)
    d.polygon([(45, 4), (50, 11), (45, 18), (40, 11)], mint[2], gold[0])
    d.line((42, 11, 45, 6, 45, 14), water[4], 2)
    for spread, color in [(6, mint[2]), (4, water[3]), (1, "#e6fff4")]:
        d.polygon(
            [
                (49, 22),
                (42 - spread, 46),
                (47 - spread, 52),
                (40, 75),
                (48 + spread, 49),
                (43 + spread, 43),
            ],
            color,
        )
    for x, y in [(34, 55), (55, 39), (53, 61)]:
        d.line((x - 1, y, x + 1, y), mint[4])
        d.line((x, y - 2, x, y + 2), water[4])
    return im


def paint(root):
    save(root, "haven/portal", return_gate())
    haven = root / "haven"
    save(haven, "city-fountain", basin())
    for name, w, h in [
        ("board", 42, 54),
        ("chest", 42, 54),
        ("dummy", 42, 54),
        ("city-lore", 32, 48),
    ]:
        save(haven, name, fixture(name, w, h))
    for name, w, h in [
        ("market-arcade", 192, 112),
        ("oak-shrine", 96, 144),
        ("watchtower", 64, 176),
    ]:
        save(haven, "city-" + name, pavilion(name, w, h))
    with Image.open(haven / "city-props.png") as old:
        atlas = old.convert("RGBA")
    for f in [2, 7, 39]:
        atlas.paste(fixture("board", 32, 48), (f % 8 * 32, f // 8 * 48))
    for f in [5, 28, 29, 30, 31]:
        im, d = canvas(32, 48)
        d.ellipse((2, 38, 30, 47), "#0d18298a")
        pot(d, 16, 43, True)
        for x, y in [(9, 23), (16, 19), (22, 25)]:
            d.line((16, 34, x, y), mint[2], 2)
            d.ellipse(
                (x - 3, y - 2, x + 3, y + 2),
                ["#ff9775", "#f2dc89", "#e86882", "#b398de"][f % 4],
                ink,
            )
            d.point((x, y), gold[4])
        atlas.paste(im, (f % 8 * 32, f // 8 * 48))
    save(haven, "city-props", atlas)
