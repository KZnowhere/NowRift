"""Light cuts, travelling bolts and broken seals. SPDX-License-Identifier: CC0-1.0"""

from math import sin, cos, pi
from studio import canvas, sheet, save
from land import ramp

PALETTES = {
    "fire": "bb3650 fd6131 ffbd44 fff5bd",
    "frost": "3260b7 36b5f3 93f5ff f8ffff",
    "lightning": "6637ab ae7cff 88f7ff ffffff",
    "impact": "7d516b c69c91 ffe7b2 ffffff",
    "physical": "426794 7cbad6 f2f8ee ffffff",
    "arcane": "215693 0bb0b3 71ffca f9fff1",
    "nature": "267350 68d351 dbfc84 fffdeb",
    "glaive": "aa3044 ff7d37 ffda5e fffbe7",
    "forest": "38574b 5db459 cfef69 fffdcb",
    "desert": "b6433b f68d33 ffd66f ffffdf",
    "frozen": "4e58ba 66b7ec aaeaff ffffff",
    "infernal": "9b2051 f84944 ffa532 fff59c",
}
REALMS = ("forest", "desert", "frozen", "infernal")
EXPAND = (5, 9, 13, 16, 18, 19, 20, 21)
POWER = (1, 2, 4, 5, 4, 3, 2, 1)


def polar(r, a):
    return round(23.5 + r * cos(a)), round(23.5 + r * sin(a))


def star(d, point, r, c):
    x, y = point
    d.line((x - r, y, x + r, y), c[2])
    d.line((x, y - r - 1, x, y + r + 1), c[2])
    if r >= 2:
        d.rectangle((x - 1, y - 1, x + 1, y + 1), c[1])
    d.point(point, c[3])


def sweep(d, t, c, flame):
    # Two tapered paths. Their leading edges move along the arc of the hand.
    span = 1.45 if flame else 0.90
    start, end = [
        (0, 0.09),
        (0, 0.37),
        (0.01, 0.68),
        (0.03, 0.94),
        (0.17, 1),
        (0.42, 1),
        (0.69, 1),
        (0.91, 1),
    ][t]
    for i in range(81):
        f = i / 80
        a = (2 * (start + (end - start) * f) - 1) * span
        width = round(POWER[t] * sin(pi * f * 0.95))
        r = 20 + f * 2
        d.line([polar(r - width, a), polar(r, a)], c[1])
        if width > 1:
            d.line([polar(r - width / 2, a), polar(r, a)], c[2])
        d.point(polar(r, a), c[3])
        if 0.17 < f < 0.83 and t < 6:
            d.point(polar(r - 6, a - 0.1), c[1])
    for i in range(4):
        a = (2 * (start + (end - start) * i / 5) - 1) * span
        r = 17 - i % 2
        if flame:
            d.polygon(
                [polar(r, a), polar(r + 3, a + 0.12), polar(r - POWER[t], a - 0.22)],
                c[1],
            )
            d.line([polar(r, a), polar(r + 2, a + 0.11)], c[2])
        elif 1 < t < 6:
            d.point(polar(12 + i, a), c[2])
    if t < 5:
        star(d, polar(21, (2 * end - 1) * span), 1, c)


def fork(d, t, c):
    points = [
        (x, 24 + round(sin(i * 5 + t * 2) * min(POWER[t] + 2, x, 47 - x)))
        for i, x in enumerate([0, 8, 12, 18, 20, 31, 35, 39, 47])
    ]
    if t < 6:
        for i, s in [(2, -1), (5, 1)]:
            x, y = points[i]
            d.line(
                [(x, y), (x + 5, y + s * 6), (x + 4, y + s * 7), (x + 11, y + s * 11)],
                c[1],
            )
        d.line(points, c[0], 3)
    d.line(points, c[3] if 1 <= t <= 4 else c[2])
    if 1 < t < 6:
        star(d, points[3], 2, c)


def seal(d, t, c, style, impact):
    # Keep the actor in the open centre. Each crest separates into facets.
    n = {"arcane": 4, "forest": 5, "desert": 4, "frozen": 6, "infernal": 3}.get(
        style, 8
    )
    r = EXPAND[t] if impact else (17, 15, 13, 14, 16, 18, 20, 21)[t]
    p = POWER[t]
    for i in range(n):
        a = i * 2 * pi / n - pi / 2 + t * 0.054 * (-1 if impact else 1)
        if t < 6:
            d.line([polar(r, a + j * pi / n / 8) for j in range(1, 14)], c[1], 1)
            if t in (2, 3, 4):
                d.line(
                    [
                        polar(r - 2, a + 0.15),
                        polar(r - 2, a + pi / n),
                        polar(r - 2, a + 2 * pi / n - 0.15),
                    ],
                    c[0],
                )
        if style in ("frost", "frozen"):
            d.line([polar(r - p, a), polar(r + p, a)], c[2])
            for s in (-1, 1):
                d.line([polar(r, a), polar(r + 2, a + s * 0.15)], c[1])
        elif style == "infernal":
            for s in (-1, 1):
                d.polygon(
                    [
                        polar(r, a),
                        polar(r + 2, a + s * 0.22),
                        polar(r - p, a + s * 0.61),
                    ],
                    c[1],
                )
        elif style == "forest":
            d.polygon(
                [polar(r - 3, a), polar(r + 1, a + 0.37), polar(r + 2, a + 0.16)], c[1]
            )
        elif style == "desert" and t < 6:
            d.line(
                [
                    polar(r - 2, a + 0.08),
                    polar(r - 2, a + 0.26),
                    polar(r - 5, a + 0.26),
                    polar(r - 5, a + 0.6),
                ],
                c[2],
            )
        if t < 6:
            d.polygon(
                [
                    polar(r - p, a),
                    polar(r, a - 0.16),
                    polar(r + p, a),
                    polar(r, a + 0.16),
                ],
                c[1],
            )
            d.line([polar(r - p + 1, a), polar(r + p - 1, a)], c[3])
        else:
            d.point(polar(r, a), c[2])
    if 1 < t < 5:
        star(d, polar(r, pi / 4 + t * 0.1), 1, c)


def burst(d, t, c, style, impact):
    r, p = EXPAND[t], POWER[t]
    count = 7 if style in ("fire", "nature") else 10
    for i in range(count):
        a = i * 2 * pi / count + (i % 3) * 0.106
        s = r * (0.72 if i % 2 else 0.98)
        x, y = polar(s, a)
        if style == "fire":
            if impact:
                # Burning wisps coil upward. The explosion expands radially.
                x, y = polar(s * 0.72, a + t * 0.21)
                y -= t
            h = min(y, p + (i % 3) * 2)
            w = min(2, p)
            d.polygon(
                [
                    (x - w, y),
                    (x - w, y - h // 2),
                    (x + 1, y - h),
                    (x + 1, y - h // 3),
                    (x + w, y - h // 2),
                    (x + w, y),
                    (x, y + 1),
                ],
                c[1],
            )
            d.line([(x - 1, y), (x, y - h // 2), (x + 1, y)], c[2])
            d.point((x, y), c[3])
        elif style == "frost":
            # Faceted icicles break outwards, long sides catch the rim light.
            tip = polar(s + 2, a)
            root = polar(s - p * 1.6, a)
            d.polygon([tip, polar(s - 2, a - 0.23), root, polar(s - 2, a + 0.11)], c[1])
            d.line([tip, polar(s - 2, a - 0.23), root], c[2])
            d.line([tip, polar(s - 2, a)], c[3])
        elif style == "nature":
            d.polygon(
                [
                    polar(s - p, a),
                    polar(s, a - 0.29),
                    polar(s + 1, a),
                    polar(s, a + 0.17),
                ],
                c[1],
            )
            d.line([polar(s - p, a), polar(s + 1, a)], c[2])
            if impact and i % 2 and t < 6:
                star(d, (x, y), 1, c)
        elif style == "impact" and impact:
            d.rectangle((x - 1, y - 1, x, y), c[2] if i % 2 else c[1])
            if i % 4 == 0:
                star(d, (x, y), 1, c)
        else:
            length = min(p * 2, s - 2)
            d.polygon(
                [
                    polar(s - length, a),
                    polar(s - 2, a - 0.12),
                    polar(s + 2, a),
                    polar(s - 2, a + 0.12),
                ],
                c[1],
            )
            d.line([polar(s - length, a), polar(s + 1, a)], c[2])
            d.point((x, y), c[3])
    if style == "glaive":
        # Critical cross with a narrow white core.
        for a in (0.65, 2.22, 3.79, 5.36):
            d.line(
                [polar(max(2, r - 2 * p), a), polar(r + 2, a)], c[3], 2 if p > 3 else 1
            )
    if t < 3:
        star(d, (24, 24), 3 - t, c)


def frame(kind, t, impact):
    im, d = canvas(48, 48)
    c = ramp(PALETTES[kind])
    if not impact and kind in ("physical", "glaive"):
        sweep(d, t, c, kind == "glaive")
    elif not impact and kind == "lightning":
        fork(d, t, c)
    elif (
        kind in REALMS
        or kind == "arcane"
        or (kind in ("frost", "lightning", "physical") and impact)
    ):
        seal(d, t, c, kind, impact)
    else:
        burst(d, t, c, kind, impact)
    return im


def bolt(biome, k, t):
    im, d = canvas(16, 16)
    c = ramp(PALETTES[("arcane", "physical", "fire", "frost", biome or "infernal")[k]])
    for i, y in enumerate((5, 8, 10)):
        off = (t + i) % 4
        d.line((off, y, 8, y), c[1])
        d.line((off + 2, y, 9, y), c[2])
    if k == 1:
        d.line((2, 8, 12, 8), c[0], 2)
        d.rectangle((5, 4, 6, 11), "#ffbe65")
        d.polygon([(6, 6), (11, 6), (15, 8), (11, 9), (6, 9)], c[1])
        d.line((7, 7, 14, 7), c[3])
    else:
        w = 5 if k in (0, 4) else 3
        d.polygon([(3, 8), (9, 7 - w), (13, 5), (15, 8), (12, 11), (9, 8 + w)], c[0])
        d.polygon([(4, 8), (9, 8 - w), (14, 8), (9, 7 + w)], c[1])
        d.polygon([(7, 8), (9, 5), (13, 8), (9, 10)], c[2])
        star(d, (10, 8), 1 + t % 2, c)
        if k == 4:
            d.line([(5, 3), (10, 1), (14, 4)], "#ff6250", 2)
            d.line([(5, 12), (10, 14), (14, 11)], "#ff6250", 2)
    return im


def mote(i, _):
    """Eight baked colors for Canvas. Match PARTICLE_COLORS in scenes.ts."""
    im, d = canvas(4, 4)
    colors = (
        "#b7edcb",
        "#ffb369",
        "#b5f1ec",
        "#f19a8b",
        "#ffe09b",
        "#a2bcd3",
        "#bbd397",
        "#e9cf82",
    )
    forms = (
        "..23.233132..1..",
        "...2.123.323.11.",
        ".2..2322.32..2..",
        "23..232..12...1.",
        "..2..32.2332..2.",
        "..3..322122.1...",
        ".23.233212...1..",
        "...2.132132.1...",
    )
    for j, n in enumerate(forms[i]):
        if n != ".":
            d.point(
                (j % 4, j // 4), ["", colors[i] + "80", colors[i], "#fff3cf"][int(n)]
            )
    return im


def paint(root):
    save(root, "forest/particles", sheet(4, 4, 8, 1, mote))
    for k in PALETTES:
        save(
            root, "pixel/skills/" + k, sheet(48, 48, 8, 2, lambda x, y: frame(k, x, y))
        )
    for b in (*REALMS, None):
        path = "worlds/" + b if b else "forest"
        save(
            root, path + "/projectiles", sheet(16, 16, 5, 4, lambda x, y: bolt(b, x, y))
        )
