"""Carpentry, shopfronts, gilding and wayfinding for Riverlight."""

from PIL import Image, ImageDraw
from studio import canvas, save
from land import ramp
import math, random

ink = "#221e30"
gold = ramp("5c3431 985332 cc8240 f8be60 ffe8a0")
wood = ramp("372132 5c3030 874332 b66338 e0944d")
slate = ramp("282230 453440 665155 967363 c59b77")
roof = {
    "north": "162937 1c4049 235962 358085 67ae9a",
    "northeast": "4f2834 8b4140 b05b3f d98046 f4ae5d",
    "central": "481e33 75243a a23735 d35232 f78442",
    "south": "563042 964142 c75a45 df7750 ffad62",
}
cloth = {
    "north": "#dd493c",
    "northeast": "#4f5194",
    "central": "#1e9291",
    "south": "#199d9c",
}
mint = ramp("14273b 1e4654 22646c 36979a 8ee1be")


def post(d, x, t, b, p=wood, w=5):
    d.rectangle((x - w // 2, t, x + w // 2, b), ink)
    for i, c in enumerate([p[3], p[2], p[1]]):
        d.line((x - 1 + i, t + 1, x - 1 + i, b - 1), c)
    for y in [t + 2, b - 5]:
        d.rectangle((x - w // 2 - 1, y, x + w // 2 + 1, y + 3), p[0])
        d.line((x - w // 2, y + 1, x + w // 2, y + 1), gold[3])
        d.line((x - w // 2, y + 2, x, y + 2), gold[2])


def lamp(d, x, y, c="#cd3535"):
    d.line((x, y - 8, x, y + 16), gold[1])
    d.rectangle((x - 2, y - 1, x + 2, y + 10), ink)
    d.rounded_rectangle((x - 4, y + 1, x + 4, y + 9), 3, c, ink)
    d.rectangle((x - 2, y + 2, x + 2, y + 7), "#ff9940")
    d.rectangle((x - 1, y + 2, x, y + 6), "#ffed92")
    for dx in (-1, 1):
        d.line((x + dx, y + 11, x + dx, y + 14), c)
    d.line((x - 2, y, x + 2, y), gold[3])
    d.line((x - 2, y + 9, x + 2, y + 9), gold[3])


def masonry(d, l, y, r, b, p=slate):
    rng = random.Random(l + y)
    d.rectangle((l, y, r, b), p[0])
    for j in range(y, b, 6):
        x = l - 6 * ((j - y) // 6 % 2)
        while x < r:
            end = min(x + 11, r - 1)
            left = max(x, l + 1)
            if end >= left:
                d.rectangle((left, j + 1, end, min(j + 5, b)), rng.choice(p[1:3]))
                d.line((left, j + 1, end, j + 1), p[3])
                if end - left > 4:
                    d.line((left, j + 2, left + 2, j + 2), p[2])
            x += 13


def crown(d, x, y, w, h, p, up=1):
    # Foreshortened courses of curved tiles, receding to a gilded ridge.
    for dy in range(h + 1):
        f = dy / h
        span = round(w * (0.53 + 0.47 * f**1.55))
        shade = (1, 2, 2, 3, 2)[dy % 5]
        d.line((x - span, y + dy, x + span, y + dy), p[shade])
        for j in range(-span + 2, span - 1, 6):
            d.point((x + j, y + dy), p[max(0, shade - 1)])
            if dy % 5 in (2, 3):
                d.line((x + j + 1, y + dy, x + j + 2, y + dy), p[shade + 1])
    for dy, c in enumerate([ink, wood[1], wood[3], gold[3], gold[1], ink]):
        d.line((x - w, y + h + dy, x + w, y + h + dy), c)
    for j in range(x - w + 3, x + w - 1, 6):
        d.rectangle((j, y + h + 1, j + 2, y + h + 2), wood[0])
        d.point((j + 1, y + h + 1), gold[2])
    for sign in (-1, 1):
        u = x + sign * w
        v = y + h
        d.polygon(
            [
                (x + sign * int(w * 0.5), y),
                (u, v - 4),
                (u, v + 2),
                (x + sign * int(w * 0.36), y),
            ],
            p[1],
        )
        for i, c in enumerate([ink, gold[2], gold[4], gold[1]]):
            d.line(
                (
                    x + sign * int(w * 0.5),
                    y + i,
                    x + sign * (w - 12),
                    v - 7 + i,
                    u,
                    v + i,
                ),
                c,
            )
        if up:
            d.polygon(
                [
                    (u - sign * 15, v + 2),
                    (u + sign * 2, v - 4),
                    (u + sign * 4, v - 15),
                    (u - sign * 4, v - 7),
                ],
                gold[1],
                ink,
            )
            d.line(
                (u - sign * 14, v, u - sign * 3, v - 6, u + sign * 4, v - 15),
                gold[3],
                2,
            )
            d.line((u - sign * 7, v - 4, u, v - 7, u + sign * 4, v - 16), gold[4])
            d.line((u - sign * 3, v - 9, u - sign * 3, v - 13), gold[3])
    d.rectangle((x - w // 2 - 2, y - 3, x + w // 2 + 2, y), ink)
    for i in range(x - w // 2, x + w // 2, 4):
        d.line((i, y - 2, i + 2, y - 2), gold[3])


def pediment(d, c, y, w, h, p, goldedge=True):
    a = y + h
    tri = [
        (c - w, a),
        (c - w // 2, a - h // 3),
        (c, y),
        (c + w // 2, a - h // 3),
        (c + w, a),
    ]
    d.polygon([(x, v + 5) for x, v in tri], ink)
    d.polygon(tri, wood[0], ink)
    for dx in range(-w + 3, w - 2, 3):
        top = round(y + 4 + abs(dx / w) ** 0.74 * h)
        if top < a:
            d.line((c + dx, top, c + dx, a), wood[2])
    edge = gold if goldedge else p
    for dy, col in enumerate([ink, edge[4], edge[2], edge[1], ink]):
        d.line([(x, v + dy - 2) for x, v in tri], col)
    d.line((c - w, a + 1, c + w, a + 1), edge[3], 2)
    d.line((c, y + 5, c, a), edge[3])
    d.polygon([(c - 5, a - 6), (c, a - 14), (c + 5, a - 6), (c, a - 1)], p[2], gold[3])
    d.line((c, a - 10, c, a - 5), gold[4], 2)
    for s in [-1, 1]:
        d.line(
            (c + 5 * s, y + 4, c + 2 * s, y - 1, c - s * 4, max(1, y - 6)), edge[3], 2
        )
        for j in range(1, 4):
            u = c + s * (5 + j * 3)
            d.line((u, a - 2, u - 3 * s, a - 9 + j * 2), edge[2])
            d.point((u, a - 2), edge[4])


def window(d, x, y, p=wood, w=7, h=17, arched=False):
    top = y - h
    d.rectangle((x - w - 2, top - 2, x + w + 2, y + 1), ink)
    if arched:
        d.pieslice((x - w - 3, top - w, x + w + 3, top + w + 2), 180, 360, ink, p[3], 2)
        for i in [-4, 0, 4]:
            d.line((x, top, x + i, top - 4), gold[3])
    for u in range(x - w + 1, x + w, 4):
        for j, color in enumerate(["#faca6c", "#df8548", "#914441"]):
            v = top + 2 + j * (h - 2) // 3
            d.rectangle((u, v, min(u + 2, x + w - 1), v + max(1, h // 3 - 1)), color)
    for v in (top + 5, top + 11):
        d.line((x - w, v, x + w, v), ink)
    d.rectangle((x - w - 3, y, x + w + 3, y + 2), p[1])
    d.line((x - w - 3, y, x + w + 3, y), p[4])
    for s in (-1, 1):
        u = x + s * (w + 3)
        d.rectangle((u - 2, top, u + 2, y - 1), p[0])
        for v in range(top + 1, y - 1, 3):
            d.line((u - 1, v, u + 1, v), p[3])


def sign(d, c, y, k, color):
    d.rectangle((c - 11, y - 8, c + 11, y + 8), ink, gold[2])
    d.rectangle((c - 9, y - 6, c + 9, y + 6), wood[0], color)
    if k == "forge":
        d.polygon(
            [
                (c - 7, y - 3),
                (c + 7, y - 3),
                (c + 4, y),
                (c + 1, y + 1),
                (c + 4, y + 4),
                (c - 4, y + 4),
                (c - 2, y + 1),
            ],
            gold[3],
        )
    elif k == "inn":
        d.ellipse((c - 4, y - 4, c + 4, y + 4), gold[3])
        d.ellipse((c, y - 5, c + 5, y + 1), wood[0])
    elif k == "market":
        d.ellipse((c - 4, y - 4, c + 4, y + 4), gold[3])
        d.rectangle((c - 1, y - 1, c + 1, y + 1), ink)
    elif k == "workshop":
        d.ellipse((c - 4, y - 1, c + 4, y + 4), mint[4])
        d.rectangle((c - 1, y - 4, c + 1, y), gold[3])
    else:
        d.polygon(
            [
                (c - 6, y - 3),
                (c, y),
                (c + 6, y - 3),
                (c + 4, y + 1),
                (c, y + 4),
                (c - 4, y + 1),
            ],
            gold[3],
        )


def kiln(d, x, y, w):
    masonry(d, x - w, y - 24, x + w, y)
    for r, c in [(w - 1, ink), (w - 3, slate[3]), (w - 5, ink), (w - 7, "#ad3331")]:
        d.ellipse((x - r, y - 15 - r, x + r, y - 15 + r), c)
        d.rectangle((x - r, y - 15, x + r, y - 2), c)
    for t, col in [(0, "#ee4e20"), (4, "#ffa52c"), (8, "#fff488")]:
        d.polygon(
            [
                (x - 8 + t // 2, y - 4),
                (x - 7 + t // 2, y - 14 + t),
                (x - 4, y - 11 + t // 2),
                (x + 1, y - 22 + t),
                (x + 4, y - 10 + t // 2),
                (x + 7 - t // 3, y - 14 + t),
                (x + 8 - t // 2, y - 4),
            ],
            col,
        )
    d.rectangle((x - w - 2, y - 2, x + w + 2, y + 1), ink)
    for i in range(x - 8, x + 9, 4):
        d.line((i, y - 6, i, y), ink)
    d.line((x - w, y - 1, x + w, y - 1), gold[2])


def awning(d, l, r, y, color):
    d.rectangle((l - 2, y - 1, r + 2, y + 15), ink)
    for j, x in enumerate(range(l, r - 6, 7)):
        a, b, c = (
            (color, "#fff0b0", "#d69465")
            if j % 2
            else ("#f3cc85", "#fff6bd", "#af6442")
        )
        d.rectangle((x, y, x + 6, y + 11), a)
        d.line((x, y, x, y + 11), c)
        d.line((x + 1, y + 2, x + 5, y + 2), b)
        d.rounded_rectangle((x, y + 9, x + 6, y + 14), 2, a)
        d.line((x + 1, y + 13, x + 5, y + 13), c)


def pot(d, x, y, green=False):
    d.ellipse((x - 6, y - 11, x + 6, y), wood[1], ink)
    d.ellipse((x - 5, y - 10, x + 2, y - 2), wood[3])
    d.rectangle((x - 5, y - 11, x + 5, y - 9), wood[0])
    d.line((x - 4, y - 11, x + 4, y - 11), gold[3])
    if green:
        for i in range(-2, 3):
            u = x + i * 4
            v = y - 20 + abs(i) * 3
            d.line((x, y - 11, u, v), "#294038", 4)
            d.line((x, y - 12, u, v), "#619447", 2)
            d.line((u - 1, v - 2, u + 2, v - 2), "#bec956")
        d.rectangle((x - 4, y - 20, x - 2, y - 18), "#ff8963")


def building(region, name, w, h, variant=0):
    im, d = canvas(w, h)
    k = name.replace("city-", "")
    shop = k.startswith("market")
    k = (
        "market"
        if shop
        else "workshop"
        if k in ["greenhouse", "conservatory"]
        else "guild"
        if k == "maproom"
        else k
    )
    seed = sum(map(ord, name)) + variant
    c = w // 2
    l = 13
    r = w - 14
    b = h - 12
    y = b - (38 if h >= 108 else 31)
    north = region == "north"
    ne = region == "northeast"
    south = region == "south"
    p = ramp(roof[region])
    col = cloth[region]
    if k in ["workshop", "cooling-shed", "home-blue", "wardrobe"] or variant:
        p = mint
    if k in ["home-thatch", "home-slope", "foundry-wing"]:
        p = gold
    if k in ["inn", "home-red", "market"] and north:
        p = ramp(roof["central"])
    if k in ["guild", "store"] and not north:
        p = ramp("272542 45365c 694766 915879 c78579")
    d.ellipse((4, b - 8, w - 4, h - 1), "#121c31a0")
    d.rectangle((l - 4, b - 5, r + 4, b + 4), ink)
    wall = wood
    if ne:
        wall = ramp("552738 853d35 b46142 dc9056 fbc077")
    if south:
        wall = ramp(
            [
                "453446 966054 d58970 f7b98a ffe5b7",
                "274551 417179 74a896 a6d4ae fce4b6",
                "49304b 8e5058 d58077 f4b198 ffdfae",
            ][seed % 3]
        )
    if south or ne:
        masonry(d, l, y - 19, r, b, wall)
    else:
        d.rectangle((l, y - 12, r, b), wood[0])
        for x in range(l + 2, r - 3, 5):
            d.rectangle((x, y - 10, x + 3, b - 2), wood[1 + (x // 5) % 2])
            d.line((x, y + 5, x, b - 7), wood[3] if x < c else wood[2])
    d.rectangle((l - 2, b - 6, r + 2, b + 1), slate[1])
    d.line((l - 2, b - 6, r + 2, b - 6), gold[2], 2)
    for u in [l + 1, r - 1, c - 13, c + 13]:
        post(d, u, y - 5, b + 1, mint if south else wall, 7 if ne else 5)
    # Deep inset, hinged panels and walkable sill.
    d.rectangle((c - 10, b - 29, c + 10, b), ink)
    for s in [-1, 1]:
        u = c + s * 7
        d.rectangle((u - 2, b - 27, u + 2, b - 2), wood[2], wood[1])
        d.line((u, b - 26, u, b - 3), wood[3])
        d.point((u - s * 3, b - 12), gold[4])
        for yy in [b - 23, b - 6]:
            d.line((u - 2, yy, u + 2, yy), gold[1])
    for j in range(3):
        xx = 11 + j * 3
        v = b + j * 3
        d.rectangle((c - xx, v, c + xx, v + 2), slate[1])
        d.line((c - xx, v, c + xx, v), slate[4])
        d.line((c - 5, v, c + 5, v), col if j < 2 else gold[3])
    if w >= 96:
        for s in [-1, 1]:
            xx = c + s * ((r - c + 14) // 2)
            if k == "forge" and s == 1:
                kiln(d, xx, b, min(17, (r - c - 14) // 2))
            else:
                window(
                    d,
                    xx,
                    b - 10,
                    mint if south else wall,
                    min(10, (r - c - 24) // 2),
                    16,
                    south,
                )
    if south:
        top = y - 24
        d.rectangle((l, top, r, y + 1), wall[3])
        for xx in [c - 21, c, c + 21] if w > 110 else [c]:
            window(d, xx, y - 4, mint, 5, 12, True)
        d.rectangle((l - 5, y, r + 5, y + 5), mint[0])
        for xx in range(l - 3, r + 4, 5):
            d.line((xx, y - 8, xx, y), mint[1], 2)
        d.line((l - 4, y - 8, r + 4, y - 8), gold[3], 2)
        d.line((l - 4, y + 2, r + 4, y + 2), wall[4])
        crown(d, c, max(7, top - 20), c - 8, min(20, top - 7), p, 0)
        if w > 104:
            d.pieslice(
                (c - 21, top - 38, c + 21, top - 4), 180, 360, wall[3], wall[4], 3
            )
            d.ellipse((c - 7, top - 33, c + 7, top - 19), mint[2], wall[4], 2)
            d.line((c - 3, top - 27, c, top - 23, c + 4, top - 29), gold[3])
    elif ne and k not in ["home-gallery", "home-slope", "wardrobe", "market"]:
        for j in range(3):
            v = y - 11 - j * 11
            u = l + j * 6
            masonry(d, u, v, w - u, v + 10, wall)
            d.rectangle((u - 4, v + 5, w - u + 4, v + 9), wall[0])
            d.line((u - 4, v + 5, w - u + 4, v + 5), wall[4], 2)
            for xx in range(u + 3, w - u - 2, 7):
                d.polygon([(xx - 2, v + 4), (xx, v), (xx + 2, v + 4)], gold[3])
        for u in [c - 30, c + 30, c] if w > 120 and k in ["guild", "inn"] else [c]:
            end = max(3, y - (66 if u == c else 53))
            for j, v in enumerate(range(y - 35, end, -6)):
                width = 13 - j * 2
                d.rectangle((u - width, v - 6, u + width, v), wall[1], wall[0])
                d.line((u - width, v - 4, u + width, v - 4), wall[3], 2)
                d.line((u - 1, v - 6, u - 1, v - 1), gold[3])
            d.polygon(
                [(u - 4, end), (u, max(1, end - 10)), (u + 4, end)], gold[3], wall[0]
            )
        for u in [l, r]:
            masonry(d, u - 6, y - 14, u + 6, b, wall)
            d.rectangle((u - 8, y - 13, u + 8, y - 8), wall[1], gold[3])
        d.rectangle((l, y - 3, r, y + 3), ink)
        for xx in range(l + 6, r - 2, 7):
            d.polygon([(xx - 3, y), (xx, y - 3), (xx + 3, y), (xx, y + 3)], gold[2])
    else:
        tiers = 3 if north and w > 120 and k != "market" else 2 if w > 90 else 1
        base = max(11, y - (54 if tiers == 3 else 45 if tiers == 2 else 26))
        if k.startswith("home-") or k == "cooling-shed":
            base += 5
        for j in range(tiers):
            pos = base + int((y - base) * j / tiers)
            crown(
                d,
                c,
                pos,
                c - 7 - (tiers - 1 - j) * 9,
                int((y - base) / tiers),
                p,
                not ne,
            )
        if k != "market" and k != "home-thatch":
            pediment(
                d,
                c,
                max(8, base - 7),
                min(32, w // 4),
                y - base + 8,
                p,
                north or not ne,
            )
        if k == "guild" and w > 120:
            for u in [l + 14, r - 14]:
                pediment(d, u, y - 22, 19, 22, p)
    if k in ["forge", "foundry-wing"]:
        u = l + 13
        masonry(d, u - 8, 13, u + 8, y + 2)
        for v in [10, 16, 27]:
            d.rectangle((u - 11, v, u + 11, v + 4), slate[1], ink)
            d.line((u - 10, v + 1, u + 10, v + 1), slate[4])
        d.rectangle((u - 4, 21, u + 4, 24), ink)
        for xx in [u - 3, u, u + 3]:
            d.line((xx, 22, xx, 23), "#ff913a")
    if k == "market" or k == "wardrobe":
        for u, v in [(l - 4, c - 10), (c + 10, r + 4)]:
            awning(d, u, v, y + 3, col)
        for u in [l + 8, r - 8]:
            d.rectangle((u - 9, b - 10, u + 9, b + 1), wood[1], ink)
            d.line((u - 9, b - 8, u + 9, b - 8), gold[3])
            for j in range(4):
                d.ellipse(
                    (u - 8 + j * 4, b - 14, u - 4 + j * 4, b - 10),
                    ["#d75a42", "#b9cb5f", "#f5b251", "#8ebe58"][j],
                )
    if k in ["guild", "inn", "workshop", "maproom", "wardrobe"]:
        for xx in [l - 3, r + 3]:
            d.polygon(
                [
                    (xx - 5, y),
                    (xx + 5, y),
                    (xx + 5, y + 27),
                    (xx, y + 23),
                    (xx - 5, y + 27),
                ],
                col,
                ink,
            )
            d.line((xx - 3, y + 11, xx, y + 16, xx + 3, y + 11), gold[4])
    if not k.startswith("home") and k not in ["cooling-shed", "foundry-wing"]:
        sign(d, c, y + 4, k, col)
    for xx in [c - 17, c + 17] if w < 105 else [l + 2, r - 2]:
        lamp(d, xx, y + 7, col)
    for xx in [l + 4, r - 6]:
        pot(d, xx, b + 3, k not in ["forge", "foundry-wing"])
    return im


def paint(root):
    fixtures(root)
    for region in roof:
        folder = root / "regions" / region
        for file in sorted(folder.glob("*.png")):
            name = file.stem
            if name in [
                "city-tiles",
                "city-trees",
                "city-residents",
                "city-stall",
                "city-stall-resources",
                "city-stall-supplies",
            ] or not (name.startswith("city-") or region == "central"):
                continue
            with Image.open(file) as old:
                w, h = old.size
            save(folder, name, building(region, name, w, h))


def stall(w, region, stock):
    im, d = canvas(w, 80)
    c = w // 2
    d.ellipse((3, 64, w - 4, 78), "#12152988")
    d.rectangle((10, 27, w - 11, 71), wood[0], ink)
    for x in [9, w - 10]:
        post(d, x, 19, 72)
    d.rectangle((13, 52, w - 14, 68), wood[2], ink)
    for x in range(15, w - 15, 5):
        d.line((x, 55, x, 66), wood[1])
    col = {
        "armor": "#5573a1",
        "helmet": "#43817b",
        "pants": "#b05b58",
        "boots": cloth[region],
        "resources": "#995241",
        "supplies": "#8f52a0",
    }[stock]
    awning(d, 5, w - 5, 18, col)
    sign(d, c, 13, "market", col)
    d.rectangle((8, 52, w - 9, 56), wood[1], ink)
    d.line((9, 53, w - 10, 53), gold[3])
    for x in [c - 14, c, c + 14]:
        if stock == "supplies":
            d.rectangle((x - 2, 38, x + 2, 45), gold[2], ink)
            d.ellipse(
                (x - 5, 41, x + 5, 51), ["#ce5260", "#64beb6", "#afa2da"][x % 3], ink
            )
            d.line((x - 2, 43, x - 3, 46), "#ffeebb", 2)
        elif stock == "resources":
            pot(d, x, 51, x == c)
        elif stock in ["boots", "pants"]:
            d.rectangle((x - 4, 38, x + 4, 47), col, ink)
            for u in [x - 3, x + 2]:
                d.rectangle((u - 1, 45, u + 2, 51), wood[3], ink)
            d.line((x - 4, 40, x + 4, 40), gold[3])
        else:
            d.rounded_rectangle((x - 5, 39, x + 5, 51), 5, mint[2], gold[3])
            d.rectangle((x - 5, 44, x + 5, 47), ink if stock == "helmet" else slate[3])
            d.line((x, 39, x, 49), gold[3], 2)
    for x in [9, w - 10]:
        lamp(d, x, 34, col)
    return im


def monument(w, h, gate=False):
    im, d = canvas(w, h)
    c = w // 2
    p = mint
    d.ellipse((1, h - 10, w - 2, h - 1), "#12234077")
    if gate:
        for rad, col in [
            (61, ink),
            (57, slate[2]),
            (51, gold[2]),
            (49, p[0]),
            (42, p[2]),
            (39, p[4]),
            (37, p[0]),
        ]:
            d.ellipse((c - rad, 82 - rad * 1.32, c + rad, 82 + rad * 1.32), col)
        for i in range(18):
            t = math.pi * i / 9
            x = round(c + math.cos(t) * 53)
            y = round(82 + math.sin(t) * 72)
            d.polygon(
                [(x - 8, y), (x, y - 9), (x + 8, y), (x, y + 9)], slate[1], gold[2]
            )
            d.polygon([(x - 3, y), (x, y - 5), (x + 3, y), (x, y + 5)], p[4])
        for j in range(4):
            d.arc(
                (c - 33 + j * 4, 36 + j * 5, c + 33 - j * 4, 130 - j * 5),
                j * 110,
                j * 110 + 160,
                p[2 + j % 2],
                2,
            )
        for x in [26, w - 26]:
            masonry(d, x - 10, 84, x + 10, h - 14)
            post(d, x, 83, h - 14, slate, 13)
            d.polygon([(x - 13, 88), (x, 61), (x + 13, 88)], mint[2], gold[3])
            d.line((x - 10, 86, x, 68, x, 87), gold[4], 2)
            lamp(d, x, 98)
    for j in range(3):
        off = 2 + j * (8 if gate else 2)
        y = h - 8 - j * 4
        d.polygon(
            [
                (off, y),
                (off + 4, y - 4),
                (w - off - 4, y - 4),
                (w - off, y),
                (w - off - 3, y + 5),
                (off + 3, y + 5),
            ],
            slate[1],
            ink,
        )
        d.line((off + 2, y, w - off - 2, y), gold[3])
    cy = 81 if gate else (h - 11) // 2
    a, b = (13, 26) if gate else (w // 4, (h - 14) // 2)
    d.polygon(
        [
            (c, cy - b),
            (c + a, cy - 2),
            (c + a // 2, cy + b // 2),
            (c, cy + b),
            (c - a, cy),
        ],
        p[2],
        ink,
    )
    d.polygon([(c, cy - b + 2), (c, cy + b - 2), (c - a + 1, cy)], p[4])
    d.polygon([(c - a + 1, cy), (c, cy - b + 3), (c, cy - 1)], "#eaffd5")
    d.polygon([(c, cy - 2), (c + a - 1, cy - 2), (c, cy + b - 2)], "#3988ae")
    d.line((c - a, cy, c, cy + 4, c + a, cy - 2), "#b0fff1")
    if w > 40:
        d.line((c, cy - b + 2, c + 2, cy - 4, c, cy + b - 2), "#caffef", 2)
        d.line((c - a + 3, cy - 3, c - 6, cy - 8, c - 2, cy - b + 9), "#fffbd6", 2)
        d.line((c + a - 2, cy, c + 5, cy - 5, c + 2, cy - b + 5), "#5fd4bc", 2)
        for j in [0, 1, 2]:
            x = c - 5 + j * 5
            d.polygon(
                [(x, cy + 5), (x + 2, cy + 9), (x, cy + 12), (x - 2, cy + 9)], gold[4]
            )
    for s in [-1, 1]:
        x = c + s * (a + 2)
        d.polygon(
            [(x, cy + 3), (x + s * 3, cy + 8), (x, cy + b - 2), (c, cy + b + 1)],
            gold[2],
            gold[4],
        )
    return im


def fixtures(root):
    haven = root / "haven"
    save(haven, "city-shelter", building("central", "inn", 128, 112, 1))
    for file in haven.glob("city-stall-*.png"):
        save(haven, file.stem, stall(72, "central", file.stem.split("-")[-1]))
    for region in ["north", "northeast", "south"]:
        for stock in ["boots", "resources", "supplies"]:
            name = "city-stall" if stock == "boots" else "city-stall-" + stock
            save(root / "regions" / region, name, stall(80, region, stock))
    for name, w, h in [
        ("city-portal", 160, 176),
        ("city-waypoint", 32, 48),
        ("city-crystal", 80, 112),
    ]:
        save(haven, name, monument(w, h, name == "city-portal"))
    with Image.open(haven / "city-props.png") as old:
        atlas = old.convert("RGBA")
    for i in [0, 1, 3, 4, 8, 9, 10, 16, 35]:
        im, d = canvas(32, 48)
        d.ellipse((2, 38, 31, 46), "#11192d77")
        if i in [1, 35]:
            post(d, 11, 5, 44)
            d.line((6, 4, 25, 4, 25, 10), ink, 3)
            d.line((6, 3, 25, 3), gold[3])
            d.line((12, 14, 21, 5), wood[2], 2)
            lamp(d, 24, 11, "#d83839" if i == 1 else mint[3])
        if i == 0 or i == 16:
            for x in [4, 27]:
                post(d, x, 22 if i == 16 else 33, 43)
            for y in [25, 33] if i == 16 else [26, 30, 34]:
                d.rectangle((1, y, 30, y + 3), wood[2], ink)
                d.line((2, y, 29, y), wood[4])
        if i in [3, 9]:
            d.rounded_rectangle((6, 20, 26, 43), 5, wood[2], ink)
            for x in [8, 11, 16, 21, 24]:
                d.line((x, 25, x, 41), wood[1])
            for y in [26, 36]:
                d.rectangle((6, y, 26, y + 3), slate[1], ink)
                d.line((7, y + 1, 18, y + 1), slate[4])
            d.ellipse((6, 17, 26, 25), wood[1] if i == 3 else mint[2], gold[3], 2)
        if i in [4, 10]:
            d.rectangle((4, 22, 28, 42), wood[2], ink, 2)
            for x in range(8, 28, 4):
                d.line((x, 24, x, 41), wood[1])
            for x in [5, 27]:
                d.line((x, 23, 32 - x, 40), wood[4], 2)
            d.polygon([(4, 22), (9, 16), (25, 16), (28, 22)], wood[3], ink)
            if i == 10:
                for x in [9, 15, 20]:
                    d.polygon(
                        [(x - 2, 20), (x + 1, 12 + x % 5), (x + 6, 19)],
                        slate[0],
                        slate[2],
                    )
        if i == 8:
            d.polygon(
                [
                    (1, 23),
                    (29, 23),
                    (24, 30),
                    (19, 32),
                    (19, 37),
                    (24, 41),
                    (7, 41),
                    (12, 36),
                    (11, 31),
                    (4, 29),
                ],
                slate[1],
                ink,
            )
            d.polygon([(1, 23), (6, 20), (31, 20), (28, 24)], "#c3c2a3")
            d.line((4, 25, 23, 25), "#71818a", 2)
            d.line((9, 39, 19, 39), "#7a7b87", 2)
        atlas.paste(im, ((i % 8) * 32, (i // 8) * 48))
    save(haven, "city-props", atlas)
