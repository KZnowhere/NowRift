"""Crown studies, fronds and bank plants. Only the foliage moves."""

import math, random
from studio import canvas, save, sheet
from land import ramp, WATER
from PIL import Image, ImageDraw

species = {
    "north": ["fir", "bloom", "cedar", "gold"],
    "central": ["fig", "gold", "bloom", "palm"],
    "northeast": ["acacia", "flame", "gold", "fig"],
    "south": ["palm", "fig", "fan", "flame"],
}
tones = {
    k: ramp(v)
    for k, v in {
        "fir": "122633 163942 1b504f 26705d 41946b 7fb97a bcd786",
        "cedar": "12243a 203b4c 295766 397477 639789 99b699 bdd6a0",
        "bloom": "34233e 633353 914467 bd5874 e47981 ffaba0 ffd7b4",
        "flame": "382134 633344 8c3937 b8492f df6639 fc9351 ffd779",
        "gold": "253132 3b4638 656033 958033 c0a13a e5c04d fff18a",
        "fig": "132837 183b3a 215840 347444 569242 87b544 c1d863",
        "acacia": "2d2832 474032 655632 896d35 ac8835 d8ad49 f9d779",
        "palm": "0e2538 133d42 14524a 157952 35a659 81c54d cee865",
        "fan": "102239 13404b 16605d 18836a 33a969 76cc66 bae86a",
    }.items()
}
bark = ramp("1b1c30 362437 553036 7c4335 a96741 d29754")


def bough(d, x, y, u, v, width):
    for offset, color, thick in [
        (0, 0, width + 3),
        (0, 2, width),
        (-1, 3, max(1, width // 2)),
        (-2, 4, max(1, width // 5)),
    ]:
        d.line((x + offset, y, u + offset, v), bark[color], thick)


def mass(d, x, y, r, h, p, lit=0):
    """A scalloped tuft, with upper planes divided into overlapping leaf fans."""

    def fan(x, y, r, h, color):
        d.polygon(
            [
                (x + int(dx * r / 10), y + int(dy * h / 10))
                for dx, dy in [
                    (-10, 1),
                    (-9, -4),
                    (-7, -4),
                    (-7, -7),
                    (-4, -7),
                    (-3, -10),
                    (2, -10),
                    (3, -8),
                    (6, -8),
                    (7, -4),
                    (9, -3),
                    (10, 3),
                    (7, 3),
                    (8, 6),
                    (4, 7),
                    (0, 10),
                    (-3, 7),
                    (-6, 8),
                    (-6, 5),
                    (-9, 5),
                ]
            ],
            color,
        )

    fan(x, y, r, h, p[0])
    fan(x - 1, y - 1, r - 1, h - 2, p[1 + lit])
    fan(x - 2, y - h // 4, r - 2, h * 2 // 3, p[2 + lit])
    for xx, yy, scale in [
        (-0.48, 0.03, 0.44),
        (0.32, -0.18, 0.48),
        (-0.18, -0.49, 0.54),
    ]:
        u = x + int(r * xx)
        v = y + int(h * yy)
        fan(u, v, int(r * scale), max(3, h // 3), p[3 + lit])
        for k in [-1, 0, 1]:
            dx = u + k * int(r * scale / 2)
            dy = v - h // 5 + abs(k)
            d.polygon(
                [(dx - 3, dy - 1), (dx, dy - 2), (dx + 3, dy - 1), (dx, dy + 1)],
                p[4 + lit],
            )
        d.line((u - 2, v - h // 5 - 2, u + 1, v - h // 5 - 2), p[5 + lit])


def frond(d, x, y, u, v, arch, p):
    pts = []
    for i in range(17):
        f = i / 16
        pts.append(
            (round(x + (u - x) * f), round(y + (v - y) * f - 4 * arch * f * (1 - f)))
        )
    d.line(pts, p[0], 3)
    side = 1 if u > x else -1
    for i, (xx, yy) in enumerate(pts[2:-1], 2):
        length = round(math.sin(i * math.pi / 17) * 10) + 1
        d.polygon(
            [
                (xx - 3 * side, yy),
                (xx + 2 * side, yy - 1),
                (xx + side * (4 + i % 3), yy + length + 3),
            ],
            p[1],
        )
        d.line((xx, yy, xx + side * 4, yy + length), p[3 + i % 2], 2)
    d.line(pts, p[5])
    d.line(pts[:7], p[6])


def tree(s, f):
    im, d = canvas(96, 128)
    p = tones[s]
    sway = [0, 1, 0, -1][f]
    x = 48 + sway
    d.ellipse((12, 109, 86, 125), "#1123395a")
    d.ellipse((28, 111, 76, 124), "#1320368a")
    for i in [-1, 1]:
        bough(d, 48, 100, 48 + 20 * i, 118, 6)
        bough(d, 48, 106, 48 + 9 * i, 121, 5)
    bend = 9 if s == "palm" else -5 if s == "fan" else -3
    bough(d, 48, 116, 48 + bend, 83, 11)
    bough(d, 48 + bend, 86, x, 45, 9)
    if s in ["palm", "fan"]:
        for j in range(10):
            xx = int(48 + bend * (1 - abs(j - 5) / 5))
            yy = 54 + j * 6
            d.line((xx - 5, yy, xx, yy + 3, xx + 5, yy), bark[1], 2)
            d.line((xx - 4, yy + 2, xx, yy + 4), bark[5])
        top = 47 if s == "palm" else 38
        for dx, dy, a in [
            (-18, -31, 6),
            (16, -28, 6),
            (-37, -9, 10),
            (43, -4, 14),
            (-42, 17, 14),
            (36, 29, 22),
            (-25, 35, 18),
            (23, 16, 13),
            (-8, 28, 8),
        ]:
            frond(d, x, top, x + dx, top + dy, a, p)
        for u, v in [(x - 4, top + 2), (x + 4, top + 3), (x - 1, top + 8)]:
            d.ellipse((u - 4, v - 3, u + 4, v + 5), bark[3], bark[0])
            d.line((u - 2, v - 2, u, v - 2), bark[5])
    elif s in ["fir", "cedar"]:
        for i, (yy, w) in enumerate([(78, 36), (59, 31), (42, 25), (26, 17), (14, 9)]):
            if s == "cedar":
                w = round(w * 0.82)
            for side in [-1, 1]:
                bough(d, 48, yy, x + side * (w - 6), yy + 9, 3)
                for j in [3, 2, 1]:
                    u = x + side * j * w // 4
                    v = yy + j * 3
                    mass(
                        d,
                        u,
                        v,
                        max(7, w // 3),
                        12 if i < 3 else 8,
                        p,
                        int(side < 0 and j == 2),
                    )
            mass(d, x, yy - 3, max(7, w // 3), 14 if i < 4 else 10, p, 1)
    else:
        flat = s == "acacia"
        for xx, yy in [(-28, 62), (28, 56), (-23, 37), (16, 32)]:
            bough(d, 47, 88, x + xx, yy, 5)
        for i in (-1, 1):
            d.line((x + i * 18, 59, x + i * 18, 82, x + i * 15, 91), p[2], 2)
            for j in range(4):
                d.line((x + i * 18, 68 + j * 5, x + i * 21, 70 + j * 5), p[4], 2)
        for j, (dx, yy, w, h) in enumerate(
            [
                (-20, 58, 23, 22),
                (22, 54, 22, 23),
                (0, 63, 24, 21),
                (-27, 41, 17, 16),
                (23, 35, 18, 17),
                (0, 40, 27, 22),
                (-9, 23, 20, 17),
                (10, 23, 16, 14),
                (-17, 46, 14, 12),
                (12, 52, 15, 13),
            ]
        ):
            if flat:
                yy = round(yy * 0.66) + 16
                h = round(h * 0.66)
            mass(
                d,
                x + dx,
                yy + (sway if j % 3 == 1 else 0),
                w,
                h,
                p,
                int(j in [3, 6, 7, 8]),
            )
        if s in ["fig", "bloom"]:
            for xx, yy in [(-31, 63), (-21, 68), (9, 76), (16, 56), (34, 57), (-2, 46)]:
                d.ellipse(
                    (x + xx - 2, yy - 1, x + xx + 2, yy + 3),
                    "#f19347" if s == "fig" else "#ffd5be",
                    p[1],
                )
                d.point((x + xx - 1, yy), "#ffed9a")
    for xx, yy in [(34, 114), (58, 119), (29, 119)]:
        mass(d, xx, yy, 8, 5, tones["fig"])
    return im


def herb(region, f, k):
    im, d = canvas(32, 32)
    p = tones[
        "gold" if region == "northeast" else "palm" if region == "south" else "fig"
    ]
    x = 16 + [0, 1, 0, -1][f]
    if k == 7:
        for i in range(3):
            u = (f * 3 + i * 9) % 22
            d.line((u, 13 + i * 4, u + 8, 13 + i * 4), "#a9efdb9a")
            d.line((u + 3, 12 + i * 4, u + 5, 12 + i * 4), "#fbf8d6cf")
        return im
    d.ellipse((3, 23, 29, 29), "#14203456")
    if k == 3:
        mass(d, x, 18, 14, 10, p)
        mass(d, 9, 22, 8, 6, p, 1)
    if k == 4:
        for xx, yy in [(10, 19), (20, 13), (24, 21)]:
            d.rectangle((xx - 2, yy, xx + 1, 26), "#f2c590")
            d.pieslice((xx - 6, yy - 6, xx + 6, yy + 6), 180, 360, "#ab4140", bark[1])
            d.line((xx - 2, yy - 4, xx, yy - 4), "#ffc67d")
        return im
    for i in range(7):
        u = x - 12 + i * 4
        y = 21 - (i * 9 + 5) % 7 - (9 if k == 5 else 0)
        d.polygon([(14, 26), (u, y), (18, 26)], p[2 + i % 2])
        d.line((16, 25, u, y), p[4 + i % 2])
        if k == 5:
            d.line((u, y, u, y - 4), "#c88547", 2)
        if (k in [1, 2, 6]) and i % 2:
            d.line((u - 2, y, u + 2, y), ["#ffb54f", "#ed7190", "#cbabfb"][k % 3], 3)
            d.line((u, y - 2, u, y + 1), "#fff2b5", 2)
    return im


def paint(root):
    for r, rows in species.items():
        path = root / "regions" / r
        save(path, "city-trees", sheet(96, 128, 4, 4, lambda f, i: tree(rows[i], f)))
        save(path, "understory", sheet(32, 32, 4, 8, lambda f, i: herb(r, f, i)))
    save(
        root,
        "haven/city-trees",
        sheet(96, 128, 4, 3, lambda f, i: tree(species["central"][i], f)),
    )
    for world, kind in [
        ("forest", "fig"),
        ("desert", "acacia"),
        ("frozen", "cedar"),
        ("infernal", "flame"),
    ]:
        im = tree(kind, 0).resize((64, 80), Image.Resampling.NEAREST)
        save(root, "worlds/" + world + "/tree", im)
        if world == "forest":
            save(root, "forest/tree", im)
