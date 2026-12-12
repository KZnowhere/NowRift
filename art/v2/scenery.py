"""Geological accents, harbour, irrigation and the seven town loops."""

from math import sin, cos, pi
from studio import canvas, sheet, save
from land import ramp
from town import gold, mint, ink, wood, post, lamp, masonry
from grove import tones, mass

rock = {
    "forest": ramp("152633 243743 375051 627568 9bad82"),
    "desert": ramp("562939 894334 b76539 dd8c53 f7c474"),
    "frozen": ramp("192949 294068 366295 5495bb b2f4f3"),
    "infernal": ramp("1a1326 32192e 4c2842 824049 ba6953"),
    "coast": ramp("193144 325060 597985 86a997 d2dcad"),
}


def crag(d, x, y, w, h, p):
    def polygon(shade, *points):
        d.polygon(
            [(x + round(a * w / 12), y - round(b * h / 20)) for a, b in points],
            p[shade],
        )

    polygon(
        0, (-12, 5), (-8, 17), (-2, 20), (7, 19), (11, 10), (12, 2), (6, 0), (-7, 1)
    )
    polygon(1, (0, 2), (3, 16), (7, 18), (10, 10), (11, 3), (6, 1))
    polygon(2, (-11, 4), (-7, 16), (3, 14), (0, 2), (-7, 2))
    polygon(3, (-10, 5), (-7, 16), (-4, 15), (-5, 8), (-2, 6), (-4, 5))
    polygon(4, (-7, 16), (-2, 19), (6, 18), (3, 14), (-4, 14))
    polygon(3, (-2, 17), (4, 18), (3, 15), (0, 15))
    polygon(1, (-6, 11), (-2, 10), (1, 7), (-3, 9))
    polygon(3, (4, 14), (7, 17), (8, 13), (6, 10))
    if p is rock["infernal"]:
        d.line(
            [
                (x + 3, y - h * 0.71),
                (x - 3, y - h // 2),
                (x + 3, y - h // 3),
                (x, y - 3),
            ],
            "#fc6126",
            2,
        )
        d.line((x - 2, y - h // 2, x + 3, y - h // 3), "#ffc461")


def outcrop(region):
    small = region == "forest"
    w, h = (32, 24) if small else (64, 80)
    im, d = canvas(w, h)
    p = rock[region]
    d.ellipse((1, h - 12, w - 1, h - 1), "#0c11227f")
    if small:
        crag(d, 15, 20, 12, 15, p)
        crag(d, 25, 21, 5, 8, p)
        d.line((5, 13, 11, 10, 17, 11), "#6a9946", 2)
    else:
        crag(d, 34, 72, 19, 35 if region != "desert" else 44, p)
        crag(d, 19, 74, 13, 20, p)
        crag(d, 51, 74, 9, 13, p)
        if region == "frozen":
            d.polygon(
                [
                    (21, 44),
                    (30, 37),
                    (44, 38),
                    (49, 45),
                    (41, 43),
                    (38, 55),
                    (35, 45),
                    (27, 47),
                ],
                "#d6fdf6",
            )
    return im


def cliff():
    im, d = canvas(80, 112)
    d.ellipse((3, 86, 78, 110), "#0f354db8", "#6bbac0")
    for x, y, w, h in [
        (37, 100, 24, 94),
        (55, 102, 18, 61),
        (21, 104, 17, 52),
        (44, 106, 19, 24),
    ]:
        crag(d, x, y, w, h, rock["coast"])
        for i in (-6, 1, 7):
            mass(d, x + i, y - h + 6 + (i % 4), 7, 5, tones["palm"])
    for x, y in [(13, 103), (21, 107), (40, 109), (59, 105)]:
        d.line((x - 7, y, x + 6, y), "#77eace")
        d.line((x - 5, y - 1, x, y - 1), "#effad7")
    return im


def boat():
    im, d = canvas(64, 48)
    for x, y in [(10, 39), (49, 42), (29, 45)]:
        d.line((x - 9, y, x + 10, y), mint[4])
    d.ellipse((6, 32, 60, 44), "#1620478f")
    d.polygon(
        [(1, 27), (13, 30), (51, 30), (62, 22), (54, 37), (46, 41), (18, 41), (9, 38)],
        wood[2],
        ink,
    )
    d.line([(3, 29), (16, 34), (50, 34), (60, 27)], gold[3], 2)
    d.line((12, 37, 52, 37), ink, 2)
    d.line((32, 2, 32, 34), wood[0], 3)
    d.line((32, 3, 32, 30), gold[2])
    d.polygon([(32, 2), (45, 4), (32, 8)], "#df4441")
    d.polygon([(34, 6), (52, 27), (34, 26)], gold[4], wood[0])
    for i in (12, 17, 22):
        d.line((35, i, 34 + (i - 6) * 3 // 4, i + 2), gold[2])
    d.rectangle((13, 21, 28, 29), wood[1], ink)
    d.line((13, 23, 27, 23), mint[3], 2)
    d.polygon([(8, 22), (15, 14), (26, 14), (31, 22)], gold[3], ink)
    lamp(d, 54, 16)
    return im


def gate():
    im, d = canvas(144, 96)
    p = rock["desert"]
    for x in [26, 118]:
        d.ellipse((x - 20, 86, x + 20, 95), "#34152074")
        masonry(d, x - 10, 32, x + 10, 89, p)
        for y, w in [(83, 15), (77, 12), (44, 12), (39, 16)]:
            masonry(d, x - w, y, x + w, y + 7, p)
            d.line((x - w, y + 1, x + w, y + 1), p[4], 2)
        d.polygon(
            [(x - 6, 44), (x + 6, 44), (x + 6, 66), (x, 72), (x - 6, 66)],
            "#473a7a",
            ink,
        )
        d.polygon([(x, 49), (x + 3, 55), (x, 60), (x - 3, 55)], gold[3])
    for c, h in [(26, 2), (118, 2), (72, 4)]:
        for t in range(h):
            w = 19 - t * 4
            y = 26 - t * 7
            masonry(d, c - w, y, c + w, y + 7, p)
            d.line((c - w - 1, y, c + w + 1, y), gold[3])
    masonry(d, 6, 30, 137, 43, p)
    d.rectangle((9, 33, 134, 40), p[0])
    for x in range(15, 135, 10):
        d.polygon([(x, 33), (x + 4, 36), (x, 40), (x - 4, 36)], p[3], p[1])
        d.point((x, 36), gold[4])
    for k in [-1, 1]:
        for i in range(3):
            x = 72 + k * (59 - i * 5)
            mass(d, x, 28 + i, 6, 4, tones["gold"])
            d.line([(x, 32), (x - 1, 40), (x + k, 47 + i * 4)], "#61763a", 2)
    return im


def terrace():
    im, d = canvas(128, 96)
    for row in range(4):
        y = 7 + row * 20
        top = [(8 + row * 3, y + 9), (39, y + 3), (75, y + 4), (108, y)]
        bottom = [(x + 8, y + 15) for x, y in top]
        d.polygon(top + [(x, y + 5) for x, y in reversed(bottom)], wood[2], ink)
        d.polygon(top + list(reversed(bottom)), "#478078", "#b2b968")
        d.line(bottom, "#d2ab55", 3)
        for x in range(20 + row * 3, 112, 6):
            for v in [3, 10]:
                a = x + v // 2
                b = y + v + (7 - x // 16)
                d.line([(a - 2, b - 3), (a, b), (a + 2, b - 3)], "#accc52")
                d.line((a, b, a, b - 5), "#d3d85e")
    return im


def falls(f, _):
    im, d = canvas(32, 96)
    for x, y, w, h in [
        (9, 86, 10, 74),
        (23, 74, 9, 68),
        (8, 75, 9, 46),
        (25, 88, 8, 41),
    ]:
        crag(d, x, y, w, h, rock["forest"])
        mass(d, x, y - h + 3, 7, 5, tones["fir"])
    d.polygon([(9, 16), (22, 15), (26, 87), (5, 87)], "#2a8796")
    for x in (10, 15, 20):
        d.line((x, 16, x - 2, 83), "#5bc8bf", 3)
        for n in range(3):
            y = 16 + ((n * 24 + f * 6 + x * 3) % 72)
            d.line((x - 1, y, x - 2, min(85, y + 8)), "#bef8e3")
    d.ellipse((2, 80, 29, 94), "#28898a", "#8ce8dc")
    for i in range(5):
        x = 7 + i * 4
        y = 81 + (i + f) % 4
        d.ellipse((x - 3, y - 3, x + 3, y + 3), "#9deada")
    d.line((9, 89, 21, 89), "#dffff1")
    return im


def loop(f, k):
    im, d = canvas(32, 48)
    a = f * pi / 4
    if k == 0:
        for x, y, h, w, c in [
            (16, 44, 27, 11, "#cc3840"),
            (11, 42, 18, 6, "#ff712a"),
            (21, 43, 20, 5, "#f36021"),
            (16, 45, 16, 6, "#ffba38"),
            (16, 44, 11, 3, "#fff5a4"),
        ]:
            u = round(3 * sin(a + x))
            d.polygon(
                [
                    (x - w, y - 3),
                    (x - w + 1, y - h // 2),
                    (x - 2, y - h // 3),
                    (x + u, y - h + u),
                    (x + w, y - h // 2),
                    (x + w, y - 4),
                    (x + 1, y),
                ],
                c,
            )
        for i in range(3):
            x = 11 + i * 5 + round(2 * cos(a + i))
            y = 23 - (f * 3 + i * 8) % 24
            d.line((x, y, x - 1, y + 2), gold[3])
    elif k == 1:
        for i in range(4):
            t = (i * 2 + f) % 8
            x = 15 + round(4 * sin(a + i))
            y = 38 - t * 5
            r = 3 + t // 2
            d.ellipse((x - r, y - r, x + r, y + r), (114, 98, 104, 160 - 16 * t))
            d.arc((x - r, y - r, x + r, y + r), 184, 313, (207, 183, 163, 160 - 16 * t))
    elif k == 2:
        for i in range(3):
            r = 5 + (f + i * 3) % 8
            y = 27 + i * 7
            d.arc((16 - r, y - 2, 16 + r, y + 2), 7, 150, "#97e5d498")
            d.line((12, y + 1, 14, y + 1), "#f0fff7b8")
    elif k == 3:
        for i in range(3):
            d.arc((5, 7, 27, 41), 45 * f + 120 * i, 45 * f + 120 * i + 79, "#93eecaac")
            x, y = 16 + round(10 * cos(a + i * 2.1)), 24 + round(16 * sin(a + i * 2.1))
            d.line((x, y - 2, x, y + 2), "#fbffd0")
            d.line((x - 1, y, x + 1, y), "#b7f9df")
    elif k in [4, 5]:
        for i in range(4):
            x = 6 + i * 6 + round(cos(a + i) * 2)
            y = 19 + round(sin(a + i) * 3) if k == 5 else 31 - ((f + 2 * i) % 8) * 3
            d.line((x - 1, y, x + 1, y), "#d593b2" if k == 5 else "#b0fe89")
            d.line((x, y - 1, x + 1, y + 1), "#ffe1b7")
    else:
        d.rectangle((6, 6, 27, 8), gold[2], ink)
        for y in range(9, 36):
            x = 16 + round(2 * sin(a + y / 7) * (y - 9) / 25)
            w = 7 if y < 30 else 7 - (y - 30)
            d.line(
                (x - w, y, x + w, y),
                ["#21445a", "#227273", "#319188"][round(sin(a + y / 4)) + 1],
            )
            for t in (-1, 1):
                d.point((x + t * w, y), gold[3])
        d.polygon([(16, 12), (20, 19), (16, 26), (12, 19)], gold[2], gold[4])
        d.line((16, 16, 16, 22), mint[4])
    return im


def paint(root):
    for region in ["forest", "desert", "frozen", "infernal"]:
        save(root, "worlds/" + region + "/rock", outcrop(region))
    save(root, "forest/rock", outcrop("forest"))
    save(root, "regions/north/waterfall", sheet(32, 96, 4, 1, falls))
    save(root, "regions/north/rice-terrace", terrace())
    save(root, "regions/south/harbor-boat", boat())
    save(root, "regions/south/coastal-cliff", cliff())
    save(root, "regions/northeast/ruin-gateway", gate())
    save(root, "haven/city-fx", sheet(32, 48, 8, 7, loop))
