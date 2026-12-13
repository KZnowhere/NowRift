"""Elemental masks, segmented limbs and species-specific poses, drawn at atlas size."""

from studio import canvas, save, sheet
from town import gold, wood
from land import ramp
from grove import mass, tones
from PIL import Image, ImageDraw
import math, random

colors = {
    "forest": ramp("161e2e 263037 40523c 638044 a2bf50 e6ea82 7affe5"),
    "desert": ramp("282036 532835 96503a d0793d f4b452 ffe694 4ff4ed"),
    "frozen": ramp("181b3d 23376b 2861a0 429fc4 8ce5ec e7fff1 91ffff"),
    "infernal": ramp("1a162d 381f3b 682e47 b23b36 f46a28 ffd56a ffef94"),
}
species = {
    "forest": ["moss", "goblin", "wolf", "thorn", "knight"],
    "desert": ["scarab", "bandit", "scorpion", "archer", "golem"],
    "frozen": ["frost", "wolf", "knight", "mage", "prism"],
    "infernal": ["imp", "beast", "knight", "archer", "golem"],
}
names = ["slime", "goblin", "wolf", "caster", "elite", "boss"]


def crystal(d, x, y, r, h, p):
    a, b, m, l, t, s, e = p
    d.polygon([(x - r, y), (x, y - h), (x + r, y), (x, y + h)], a)
    d.polygon([(x - r + 1, y), (x, y - h + 2), (x + r - 1, y), (x, y + h - 1)], l)
    d.polygon([(x - r + 1, y), (x, y - h + 2), (x, y + 1)], t)
    d.line((x, y - h + 2, x, y + 1), s)
    d.line((x + 1, y, x + r - 2, y), e)


def slab(d, x, y, w, h, p):
    a, b, m, l, t, s, e = p
    d.polygon(
        [
            (x - w, y - h + 3),
            (x - w + 3, y - h),
            (x + w - 2, y - h),
            (x + w, y - h + 2),
            (x + w, y + h - 3),
            (x + w - 3, y + h),
            (x - w + 2, y + h),
            (x - w, y + h - 3),
        ],
        m,
        a,
        2,
    )
    d.polygon(
        [
            (x - w + 2, y - h + 4),
            (x - w + 4, y - h + 2),
            (x + w - 2, y - h + 2),
            (x + w - 4, y),
            (x - w + 2, y + h - 3),
        ],
        l,
    )
    d.line((x - w + 2, y - h + 4, x - w + 4, y - h + 2, x + w - 3, y - h + 2), t)
    d.line((x - w + 2, y - h + 4, x - w + 2, y - h + 6), s)
    d.line((x - w + 4, y + h - 2, x + w - 4, y + h - 2), b)


def boss(world, f):
    im, d = canvas(64, 64)
    p = colors[world]
    a, b, m, l, t, s, e = p
    y = [0, -1, 0, 1, -2, 2, 0, 0, -1, 2][f]
    lift = -12 if f == 4 else -5 if f == 9 else [0, -3, 1, 2, 0, 2, 0, 0, -1, 0][f]
    c = 30 if f == 5 else 32
    if world == "forest":
        # Forked antlers and exposed heartwood.
        for side in [-1, 1]:

            def branch(points, w):
                pts = [(c + u * side, v + y) for u, v in points]
                d.line(pts, a, w + 2)
                d.line(pts, wood[2], w)
                d.line(pts, gold[3], 1)

            branch([(6, 23), (11, 13), (21, 9), (25, 3)], 5)
            branch([(12, 13), (11, 4)], 3)
            branch([(20, 9), (26, 12), (30, 8)], 2)
            for x, v in [(18, 17), (14, 21), (24, 23)]:
                mass(d, c + side * x, v + y, 6, 6, tones["fig"], 1)
            for i in range(3):
                u = c + side * (6 + i * 3)
                d.line((u, 39 + y, u + side * 3, 51, u + side * (9 - i), 59), a, 7)
                d.line(
                    (u, 39 + y, u + side * 3, 51, u + side * (9 - i), 59), wood[2], 4
                )
                d.line(
                    (u - 1, 39 + y, u + side * 3, 51, u + side * (9 - i), 58), wood[4]
                )
        slab(d, c, 36 + y, 15, 16, [a, wood[0], wood[1], wood[2], wood[3], gold[3], e])
        for side in [-1, 1]:
            x = c + side * 21
            slab(d, x, 40 + lift, 8, 12, p)
            for j in range(3):
                u = x - 5 + j * 5
                d.rectangle(
                    (u - 2, 45 + lift, u + 2, 53 + lift - abs(j - 1)), wood[2], a
                )
                d.line((u - 1, 46 + lift, u - 1, 50 + lift), gold[2])
            mass(d, x, 28 + lift, 9, 9, tones["fig"], 1)
            d.polygon(
                [
                    (c, 33 + y),
                    (c + side * 13, 28 + y),
                    (c + side * 6, 38 + y),
                    (c, 49 + y),
                ],
                m,
                a,
            )
            d.line((c, 37 + y, c + side * 10, 32 + y), t, 2)
        mass(d, c, 18 + y, 11, 9, tones["fig"], 1)
        d.polygon(
            [
                (c - 11, 18 + y),
                (c, 14 + y),
                (c + 11, 18 + y),
                (c + 7, 27 + y),
                (c, 34 + y),
                (c - 7, 27 + y),
            ],
            gold[3],
            a,
        )
        d.line((c, 17 + y, c, 30 + y), wood[1], 3)
    if world == "desert":
        for side in [-1, 1]:
            x = c + side * 10
            slab(d, x, 50, 8, 9, p)
            slab(d, x + side * 2, 57, 10, 5, p)
        slab(d, c, 36 + y, 16, 15, p)
        for i in range(4):
            d.line((c - 12, 35 + y + i * 4, c + 12, 35 + y + i * 4), b, 2)
        for side in [-1, 1]:
            x = c + side * 22
            slab(d, x, 41 + lift, 9, 12, p)
            slab(d, x, 29 + lift, 8, 7, p)
            for k in [-1, 0, 1]:
                slab(d, x + k * 5, 47 + lift, 3, 6, p)
            crystal(d, x, 34 + lift, 5, 6, p)
        slab(d, c, 21 + y, 15, 12, p)
        for j in range(4):
            w = 19 - j * 4
            v = 15 + y - j * 4
            d.rectangle((c - w, v, c + w, v + 4), m, a)
            d.line((c - w + 1, v + 1, c + w - 1, v + 1), s)
            d.line((c - w + 3, v + 2, c + 2, v + 2), t)
        crystal(d, c, 13 + y, 5, 6, p)
        for xx in [-11, 11]:
            d.line((c + xx, 21 + y, c + xx, 31 + y), t, 3)
    if world == "frozen":
        for side in [-1, 1]:
            for j in range(3):
                x = c + side * (13 + j * 6)
                v = 37 + lift - 3 * j
                d.polygon(
                    [
                        (c, 36 + y),
                        (x, v - 22),
                        (x + side * 4, v - 3),
                        (x - side * 3, v + 12),
                    ],
                    l,
                    a,
                )
                d.line((x, v - 19, x - 2 * side, v - 1), s, 2)
            u = c + side * 23
            crystal(d, u, 41 + lift, 8, 14, p)
            d.line((u - 4, 41 + lift, u + 4, 41 + lift), a, 2)
        d.polygon(
            [
                (c, 11 + y),
                (c + 13, 28 + y),
                (c + 20, 59),
                (c + 5, 54),
                (c, 62),
                (c - 7, 54),
                (c - 19, 59),
                (c - 12, 27 + y),
            ],
            b,
            a,
            2,
        )
        for j in [-1, 0, 1]:
            crystal(d, c + j * 9, 43 + y, 7, 17 - abs(j) * 4, p)
        slab(d, c, 23 + y, 12, 11, p)
        for j in range(-2, 3):
            crystal(d, c + j * 5, 14 + y, 5, 13 - abs(j) * 2, p)
        d.line((c - 12, 18 + y, c, 21 + y, c + 12, 18 + y), s, 2)
    if world == "infernal":
        for side in [-1, 1]:
            x = c + side * 29
            v = 19 + (3 if f == 9 else -10 if f == 4 else y)
            d.polygon(
                [
                    (c, 34 + y),
                    (x - side * 7, v),
                    (x, v - 2),
                    (x, 51 + y),
                    (x - side * 5, 45 + y),
                    (x - side * 10, 51 + y),
                    (c + side * 9, 45 + y),
                ],
                b,
                a,
                2,
            )
            for j in range(3):
                u = x - side * j * 5
                d.polygon(
                    [
                        (x - side * 5, v + 4),
                        (u, 43 - j % 2 * 5 + y),
                        (u - side * 5, 36 + y),
                    ],
                    m,
                )
            d.line((c + side * 10, 31 + y, x - side * 7, v, x, v - 2, x, 43), l, 2)
            d.line((c + side * 10, 31 + y, x - side * 7, v, x, v - 2), t)
            d.polygon(
                [
                    (c + side * 5, 15 + y),
                    (c + side * 21, 4 + y),
                    (c + side * 18, 15 + y),
                    (c, 24 + y),
                ],
                t,
                a,
            )
            d.line((c + side * 9, 14 + y, c + side * 19, 7 + y), s, 2)
            crystal(d, c + side * 18, 43 + lift, 6, 11, p)
            slab(d, c + side * 8, 51, 6, 10, p)
        d.polygon(
            [(c - 14, 25 + y), (c + 14, 25 + y), (c + 9, 49), (c, 55), (c - 9, 49)],
            m,
            a,
            2,
        )
        for i in range(4):
            d.line(
                (c - 11, 29 + y + i * 4, c, 37 + y + i * 3, c + 11, 29 + y + i * 4),
                a,
                3,
            )
            d.line(
                (c - 11, 28 + y + i * 4, c, 36 + y + i * 3, c + 11, 28 + y + i * 4), l
            )
        slab(d, c, 21 + y, 10, 10, p)
        d.polygon(
            [
                (c - 8, 18 + y),
                (c - 6, 6 + y),
                (c - 1, 11 + y),
                (c + 5, 2 + y),
                (c + 7, 19 + y),
            ],
            l,
            a,
        )
        d.line((c - 3, 16 + y, c, 13 + y, c + 4, 7 + y), t, 2)
    # Narrow eyes keep a stable face through all gestures.
    d.polygon(
        [
            (c - 9, 20 + y),
            (c, 23 + y),
            (c + 9, 20 + y),
            (c + 6, 27 + y),
            (c, 30 + y),
            (c - 6, 27 + y),
        ],
        a,
    )
    for side in [-1, 1]:
        d.line((c + 6 * side, y + 23, c + 2 * side, y + 25), e, 2)
        d.point((c + 5 * side, y + 23), s)
    crystal(d, c, 39 + y, 7 if f in (4, 9) else 6, 9, p)
    if f in (4, 9):
        for i in range(8):
            theta = i * math.pi / 4
            u = round(c + math.cos(theta) * (14 if f == 4 else 10))
            v = round(39 + y + math.sin(theta) * (14 if f == 4 else 10))
            d.line((u - 2, v, u + 2, v), e)
            d.line((u, v - 2, u, v + 2), s)
    if f == 5:
        d.line((c - 12, 44, c + 7, 21), s, 2)
    return im


def small(world, role, f):
    p = colors[world]
    a, b, m, l, t, s, e = p
    im, d = canvas(32, 32)
    y = [0, -1, 0, 1, -2, 1, 0, 0, -1, 2][f]
    step = 2 if f == 1 else -2 if f == 3 else 0
    cast = -6 if f == 4 else -3 if f == 9 else 0
    if role in ("moss", "frost"):
        d.rounded_rectangle((3, 11 + y, 28, 27), 7, m, a, 2)
        d.ellipse((6, 9 + y, 25, 23 + y), l)
        d.arc((7, 10 + y, 22, 24 + y), 180, 300, t, 3)
        d.line((9, 24, 20, 24), b)
        for x in (10, 20):
            d.rectangle((x, 16 + y, x + 2, 20 + y), a)
            d.point((x, 16 + y), s)
        if role == "moss":
            mass(d, 14, 9 + y, 8, 5, tones["fig"], 1)
            d.rectangle((15, 5 + y, 18, 7 + y), "#ffa555")
        else:
            for j in [-1, 0, 1]:
                crystal(d, 16 + 6 * j, 10 + y, 5, 8 - abs(j) * 2, p)
    elif role in ("wolf", "beast"):
        if world == "forest":
            p = ramp("191a30 313145 475069 738896 afbaa6 ffeeb9 ffaf4a")
            a, b, m, l, t, s, e = p
        for i in range(4):
            u = [7, 11, 18, 22][i]
            v = 27 + (step if i % 2 else -step)
            d.line((u, 18 + y, u - 2, v, u + 1, v), b if i % 2 else l, 4)
            d.line((u - 2, v + 1, u + 1, v + 1), a)
        d.polygon([(10, 14 + y), (1, 7 + y + step), (3, 17 + y), (10, 21 + y)], l, a)
        d.polygon(
            [
                (5, 15 + y),
                (12, 11 + y),
                (20, 9 + y),
                (25, 14 + y),
                (22, 22 + y),
                (6, 21 + y),
            ],
            m,
            a,
        )
        for i in range(3):
            d.line((9 + i * 4, 14 + y, 15 + i * 4, 10 + y), t, 2)
        d.polygon(
            [
                (13, 9 + y),
                (15, 4 + y),
                (20, 8 + y),
                (25, 3 + y),
                (26, 13 + y),
                (30, 15 + y),
                (29, 19 + y),
                (21, 19 + y),
                (16, 23 + y),
                (17, 17 + y),
            ],
            l,
            a,
        )
        d.line((18, 12 + y, 25, 13 + y), a, 3)
        d.point((23, 12 + y), e)
        d.line((23, 17 + y, 28, 17 + y), s if role == "wolf" else t, 2)
        d.point((29, 15 + y), a)
        if role == "beast":
            d.line((9, 15 + y, 11, 8 + y, 13, 11 + y, 16, 5 + y), t, 2)
    elif role in ("scarab", "scorpion"):
        if role == "scorpion":
            for j, (u, v) in enumerate(
                [(9, 18), (5, 14), (5, 9), (9, 5), (15, 6), (18, 9)]
            ):
                d.ellipse((u - 3, v - 3, u + 3, v + 3), b if j < 5 else t, a)
                d.line((u - 2, v - 2, u, v - 2), t)
        for i in [0, 1, 2]:
            for side in [-1, 1]:
                x = 15 + side * (7 + i * 2)
                d.line(
                    (15, 19 + y, x, 17 + i * 3, x + side * 2, 21 + i * 3 + step), a, 2
                )
        d.ellipse((6, 10 + y, 23, 25 + y), m, a, 2)
        d.arc((8, 11 + y, 22, 22 + y), 180, 325, t, 2)
        if role == "scarab":
            crystal(d, 14, 15 + y, 6, 9, p)
        d.rectangle((15, 15 + y, 24, 21 + y), b, a)
        d.line((18, 17 + y, 22, 17 + y), e)
        for u in [11, 25]:
            d.polygon(
                [
                    (u - 4, 20 + cast),
                    (u - 2, 14 + cast),
                    (u, 18 + cast),
                    (u + 4, 14 + cast),
                    (u + 3, 22 + cast),
                ],
                l,
                a,
            )
    elif role == "prism":
        for i in [-1, 1]:
            crystal(d, 16 + i * 11, 17 + cast + i * step, 5, 9, p)
        crystal(d, 16, 15 + y, 9, 13, p)
        d.line((11, 14 + y, 20, 14 + y), a, 3)
        d.line((13, 14 + y, 16, 14 + y), s)
    else:
        mage = role in ["mage", "thorn", "archer"]
        heavy = role in ["knight", "golem"]
        c = 14 if mage else 16
        for j in [-1, 1]:
            x = c + j * 5
            d.rectangle((x - 2, 19, x + 2, 27 + j * step), b, a)
            d.line((x - 2, 27 + j * step, x + 3, 27 + j * step), l, 2)
        if mage:
            d.polygon(
                [(c - 6, 12 + y), (c + 6, 12 + y), (c + 10, 27), (c - 10, 27)], m, a, 2
            )
            d.line((c - 4, 15 + y, c - 6, 25), l, 3)
            d.line((c - 6, 25, c + 6, 25), t)
            if role == "archer":
                d.line((24, 11 + cast, 29, 18 + cast, 24, 27 + cast), t, 2)
                d.line((24, 11 + cast, 21, 19 + cast, 24, 27 + cast), s)
            else:
                d.line((26, 12 + cast, 24, 28 + cast), gold[2], 2)
                crystal(d, 26, 11 + cast, 5, 6, p)
        else:
            slab(
                d,
                c,
                19 + y,
                9 if heavy else 7,
                7,
                p if heavy else [a, *wood[1:], *gold[3:]],
            )
            for j in [-1, 1]:
                x = c + j * (10 if heavy else 8)
                v = 19 + y + (cast if j == 1 else step)
                slab(d, x, v, 5 if heavy else 4, 6 if heavy else 4, p)
            if heavy:
                crystal(d, c, 21 + y, 4, 5, p)
        if role in ["imp", "goblin", "knight"]:
            for j in [-1, 1]:
                u = c + j * (10 if role == "imp" else 14)
                d.polygon(
                    [
                        (c + j * 4, 7 + y),
                        (u, max(1, 4 + y)),
                        (c + j * 10, 12 + y),
                        (c, 15 + y),
                    ],
                    gold[3] if role != "goblin" else t,
                    a,
                )
        slab(d, c, 11 + y, 9, 8, p)
        if mage:
            d.polygon(
                [
                    (c - 9, 11 + y),
                    (c - 4, max(0, 1 + y)),
                    (c + 8, 4 + y),
                    (c + 10, 14 + y),
                    (c + 4, 9 + y),
                ],
                l,
                a,
            )
        d.rectangle((c - 6, y + 10, c + 6, y + 14), a)
        for x in [c - 4, c + 3]:
            d.line((x, 12 + y, x + 1, 12 + y), e, 2)
        if role == "bandit":
            d.line((c - 8, 13 + y, c + 6, 16 + y), "#932c3e", 3)
        elif role == "knight":
            d.line((c, 6 + y, c + 1, 16 + y), t, 2)
        elif role == "thorn":
            mass(d, c - 2, y + 6, 9, 5, tones["fig"])
        elif role == "golem":
            d.line((c - 3, 6 + y, c + 1, 9 + y, c, 12 + y), b)
        if role in ["archer", "thorn", "mage"]:
            d.line((7, 16 + y, 14, 19 + y, 21, 16 + y), t, 2)
            d.line((8, 18 + y, 15, 22 + y, 20, 19 + y), b, 2)
            d.line((8, 25, 15, 27, 22, 25), t)
            d.rectangle((13, 18 + y, 15, 20 + y), e)
            if role == "archer":
                d.line((6, 8 + y, 14, 5 + y, 22, 10 + y), gold[3], 2)
                d.line((18, 6 + y, 22, 1 + y, 26, 2 + y), gold[2], 2)
            if role == "mage":
                d.polygon([(4, y + 7), (10, 2 + y), (17, 2 + y), (6, 12 + y)], t, a)
                d.line((6, 7 + y, 12, 3 + y), s)
        if role in ["imp", "goblin", "bandit"]:
            d.line((9, 17 + y, 21, 24 + y), a, 4)
            d.line((9, 17 + y, 21, 24 + y), gold[3])
            for j in [-1, 1]:
                d.line((c + j * 4, 15 + y, c + j * 3, 17 + y), s)
            if role == "goblin":
                d.line((11, 8 + y, 14, 3 + y, 17, 7 + y), t, 2)
                d.line((12, 6 + y, 9, 2 + y), e)
            elif role == "bandit":
                d.line((10, 9 + y, 18, 6 + y, 24, 6 + y), gold[4], 2)
                d.line((10, 12 + y, 4, 15 + y, 1, 13 + y), "#c33441", 2)
            else:
                d.polygon(
                    [(11, 10 + y), (8, 3 + y), (15, 7 + y), (19, 1 + y), (20, 8 + y)],
                    t,
                    a,
                )
                d.line((11, 19 + y, 15, 21 + y, 20, 18 + y), e)
        if role == "knight":
            d.polygon(
                [
                    (2, 15 + y),
                    (9, 13 + y),
                    (14, 16 + y),
                    (12, 24 + y),
                    (8, 28 + y),
                    (3, 24 + y),
                ],
                b,
                a,
            )
            d.line(
                (3, 16 + y, 8, 15 + y, 12, 17 + y, 8, 25 + y, 4, 22 + y, 3, 16 + y), t
            )
            d.line((8, 17 + y, 8, 22 + y), s)
            d.polygon([(12, 8 + y), (15, 1 + y), (21, 7 + y)], m, a)
            d.line((16, 4 + y, 16, 10 + y), t, 2)
        if role == "golem":
            for u in [5, 26]:
                d.line((u - 3, 18 + y, u, 15 + y, u + 3, 18 + y), t)
                d.line((u - 3, 22 + y, u + 3, 22 + y), a)
            d.line((11, 5 + y, 22, 5 + y), t)
            if world == "infernal":
                d.line((16, 4 + y, 12, 7 + y, 17, 9 + y), e)
            else:
                d.rectangle((5, 3 + y, 26, 5 + y), t, a)
    if f in (4, 9):
        u = 25 if f == 4 else 17
        d.line((u - 4, 10, u + 4, 10), s)
        d.line((u, 5, u, 15), e, 2)
    if f == 5:
        shifted, _ = canvas(32, 32)
        shifted.alpha_composite(im, (-2, 0))
        ImageDraw.Draw(shifted).line((9, 21, 21, 8), s)
        return shifted
    return im


def actor(world, k, f):
    if f not in (6, 7):
        return boss(world, f) if k == 5 else small(world, species[world][k], f)
    base = actor(world, k, 5)
    n = base.width
    im, d = canvas(n, n)
    # Separate the plates, drop the lower pieces, release a rising elemental core.
    for j in range(5):
        x = j * n // 5
        shard = base.crop((x, n // 4 if f == 6 else n // 2, (j + 1) * n // 5, n))
        im.alpha_composite(
            shard,
            (
                x + (j - 2) * (f - 5),
                n // 3 + (j % 2) * 4 if f == 6 else 2 * n // 3 + j % 2 * 3,
            ),
        )
    crystal(
        d,
        n // 2,
        n // 2 - 6 * (f - 6),
        5 if f == 6 else 3,
        7 if f == 6 else 4,
        colors[world],
    )
    return im


def hit_flash(im):
    # Phaser Canvas has no GPU tint. Lift the sunlit planes but keep the
    # silhouette and the transparency of every pixel, including ground shade.
    c = Image.new("RGBA", im.size, "#ffedbd")
    mask = im.convert("L").point(lambda v: min(118, max(0, (v - 30) * 2)))
    c.putalpha(im.getchannel("A"))
    return Image.composite(c, im, mask)


def paint(root):
    for world in species:
        folder = root / "worlds" / world
        with (
            Image.open(folder / "tiles.png") as texture,
            Image.open(folder / "tree.png") as tree,
        ):
            preview, _ = canvas(480, 270)
            rng = random.Random(539)
            for y in range(0, 270, 32):
                for x in range(0, 480, 32):
                    j = rng.randrange(4)
                    row = 2 if abs(x - 220) < 65 else 0
                    preview.paste(
                        texture.crop((32 * j, 32 * row, 32 * j + 32, 32 * row + 32)),
                        (x, y),
                    )
            for x in [0, 62, 116, 310, 375, 422]:
                for y in [3, 105, 196]:
                    preview.alpha_composite(tree, (x + rng.randrange(-20, 20), y))
            preview.alpha_composite(
                boss(world, 0).resize((128, 128), Image.Resampling.NEAREST), (176, 75)
            )
            for x, kind in [(131, 1), (291, 2), (104, 3), (322, 4)]:
                preview.alpha_composite(
                    actor(world, kind, 1).resize((64, 64), Image.Resampling.NEAREST),
                    (x, 155 + kind * 12),
                )
            save(
                folder, "preview", preview.resize((960, 540), Image.Resampling.NEAREST)
            )
        for k, name in enumerate(names):
            size = 64 if k == 5 else 32

            def cell(f, _):
                sprite = actor(world, k, f)
                return hit_flash(sprite) if f == 5 else sprite

            atlas = sheet(size, size, 10, 1, cell)
            save(root / "worlds" / world, name, atlas)
            if world == "forest":
                save(root / "forest", name, atlas)
