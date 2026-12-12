"""Modular paper dolls. One joint definition drives player and town gestures."""

from PIL import Image, ImageDraw, ImageOps
from studio import canvas, save, sheet
from land import ramp
from town import gold, wood, ink, cloth
from pathlib import Path
import importlib.util

spec = importlib.util.spec_from_file_location(
    "rig", Path(__file__).resolve().parents[2] / "scripts/character-layers.py"
)
rig = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rig)
cloth_tones = {
    "ember": ramp("371f38 702338 a83440 df5142 ffab60"),
    "moss": ramp("142938 1c4948 2a6c55 4a9364 a5cc70"),
    "tide": ramp("1c2541 273f68 3260a0 508fc1 89d8d3"),
}
hair = ramp("251d31 412434 643436 8a4e3c c37a45 f4b768")
skins = {
    "pale": "874848 c88171 edab8f ffd1b1 ffe6c3",
    "warm": "733836 b26142 da8854 f7ad72 ffc989",
    "umber": "46233a 763637 9a523f c87748 e8a164",
}


def rest(im, f):
    # Same pixel transform across clothing, hands and headgear.
    out = Image.new("RGBA", (48, 48))
    if f == 19:
        out.alpha_composite(im.crop((0, 0, 48, 34)), (0, 8))
        out.alpha_composite(im.crop((0, 34, 48, 48)), (3, 35))
    else:
        a = im.rotate(57 if f == 20 else 90, Image.Resampling.NEAREST)
        out.alpha_composite(a, (0, 8 if f == 20 else 10))
    return out


def part(base, hero, name, dr, f):
    if dr == 3:
        return ImageOps.mirror(part(base, hero, name, 1, f))
    if f in (19, 20, 21):
        return rest(part(base, hero, name, dr, 0), f)
    im = base.crop((f * 48, dr * 48, f * 48 + 48, dr * 48 + 48))
    w, y, lean, stride, arm = rig.frame_geometry(hero, f)
    c = 24 + lean
    side = dr == 1
    back = dr == 2
    l = c - w + (3 if side else 0)
    r = c + w
    typ = name.split("-")[0]
    suffix = name.split("-")[-1]
    if typ in ["body", "skin", "face", "hair", "inner", "back"]:
        im = Image.new("RGBA", (48, 48))
    d = ImageDraw.Draw(im)
    if typ == "body":
        d.polygon(
            [
                (l + 2, 18 + y),
                (r - 2, 18 + y),
                (r + 1, 23 + y),
                (r, 32 + y),
                (c + 5, 35),
                (c - 6, 35),
                (l - 1, 30 + y),
            ],
            ink,
        )
        d.rounded_rectangle((c - 8, 5 + y, c + 7, 20 + y), 6, ink)
        for x, h in [(c - 7, stride), (c + 2, -stride)]:
            d.rounded_rectangle((x, 32, x + 5, 43 - max(0, h)), 2, ink)
    elif typ == "skin":
        a, b, m, h, sun = ramp(skins[suffix])
        d.rounded_rectangle((c - 7, y + 7, c + 6, y + 19), 4, b)
        d.rectangle((c - 3, 17 + y, c + 2, 21 + y), a)
        d.rounded_rectangle((c - 6, y + 9, c + 5 + side, y + 18), 3, m)
        if not back:
            d.rounded_rectangle(
                (c - 4 + side * 4, y + 10, c + 4 + side * 2, y + 18), 2, h
            )
            d.rectangle((c + 5, y + 12, c + 7, y + 15), m)
            d.line((c + 1 + side * 5, y + 15, c + 2 + side * 5, y + 15), sun)
            d.point((c - 5, y + 15), b)
        for x, dy in [(l - 2, -arm // 3), (r + 2, arm)]:
            d.rounded_rectangle((x - 2, 25 + y + dy, x + 2, 31 + y + dy), 1, ink)
            d.rectangle((x - 1, 26 + y + dy, x + 1, 30 + y + dy), b)
            d.rectangle((x - 1, 26 + y + dy, x + 1, 28 + y + dy), h)
            d.point((x + 1, 29 + y + dy), m)
    elif typ == "face" and not back:
        eyes = [c + 4] if side else [c - 4, c + 3]
        for x in eyes:
            if f not in (3, 18):
                d.rectangle((x, y + 12, x + 1, y + 14), ink)
                d.point((x, y + 12), "#fff6dc")
                d.point((x + 1, y + 14), "#664555")
                d.line((x - 1, 11 + y, x + 1, 11 + y), hair[1])
            else:
                d.line((x - 1, 14 + y, x + 2, 13 + y), ink)
            if suffix == "vigil":
                d.line((x - 1, y + 10, x + 2, 11 + y), hair[0])
        if suffix == "scar":
            d.line((c - 5, y + 13, c - 3, y + 16), "#a4504b")
        d.line((c - 1 + side * 5, y + 17, c + 1 + side * 5, y + 17), "#864038")
    elif typ == "hair":
        a, b, m, lite, sun, tip = hair
        points = [
            (-9, 14),
            (-10, 8),
            (-7, 8),
            (-8, 4),
            (-4, 5),
            (-2, 2),
            (4, 3),
            (7, 6),
            (9, 11),
            (6, 10),
            (7, 13),
            (4, 11),
            (2, 9),
            (-2, 12),
            (-1, 9),
            (-6, 12),
            (-6, 16),
        ]
        if suffix == "crest":
            points[3:7] = [(-8, 1), (-3, 4), (1, 1), (1, 4), (6, 2)]
        if suffix == "braid":
            points[3:7] = [(-7, 5), (-4, 3), (1, 3), (6, 4)]
        d.polygon([(c + u, max(0, y + v)) for u, v in points], m, a)
        d.line((c - 7, y + 8, c - 3, y + 6, c + 3, y + 5, c + 6, y + 7), lite, 2)
        d.line((c - 6, y + 7, c - 3, y + 5, c, y + 5), sun)
        for u in [-4, 1, 4]:
            d.line((c + u, 6 + y, c + u - 2, 8 + y), sun if u < 2 else lite)
        if back or side:
            v = c + 6 if back else c - 1
            d.rounded_rectangle((c - 8, y + 8, v, y + 17), 3, b)
            for u in range(c - 6, v - 1, 3):
                d.line((u, y + 8, u + 1, y + 14, u - 1, y + 16), m, 2)
        if suffix == "braid":
            for j in range(6):
                u = c - 7 - j % 2 + (7 if back else 0) + int(stride * j / 7)
                v = y + 12 + j * 2
                d.rectangle((u - 2, v, u + 2, v + 3), a)
                d.line((u - 1, v, u + 1, v + 1), lite, 2)
                d.point((u, v), sun)
            d.line((u - 2, v + 2, u + 2, v + 2), gold[3])
        if suffix == "crest":
            d.line((c - 7, y + 9, c - 3, y + 8, c + 5, y + 8), gold[2])
    elif typ == "inner":
        a, b, m, h, sun = cloth_tones[suffix]
        d.polygon(
            [
                (l, 21 + y),
                (c - 3, 19 + y),
                (c + 4, 19 + y),
                (r, y + 21),
                (r - 1, 28 + y),
                (r + 2, y + 36),
                (c, y + 33),
                (l - 2, y + 36),
                (l + 1, y + 27),
            ],
            b,
            ink,
        )
        d.polygon(
            [
                (l + 1, y + 21),
                (c - 2, 21 + y),
                (r - 2, y + 24),
                (c + 3, y + 32),
                (l + 2, 31 + y),
            ],
            m,
        )
        d.line((l + 3, 22 + y, l + 4, 30 + y, l + 2, 34 + y), h, 2)
        for x, dy in [(l - 2, -arm // 3), (r + 2, arm)]:
            d.line((l if x < l else r, 23 + y, x, y + 25 + dy), ink, 7)
            d.rounded_rectangle((x - 3, 20 + y + dy, x + 2, 26 + y + dy), 2, a)
            d.rectangle((x - 2, 21 + y + dy, x + 1, 24 + y + dy), m)
            d.line((x - 1, y + 21 + dy, x + 1, y + 21 + dy), h)
            d.line((x - 2, y + 25 + dy, x + 1, y + 25 + dy), gold[2])
        if hero == "wanderer":
            d.line((l + 1, 21 + y, r - 2, 30 + y), wood[0], 4)
            d.line((l + 1, 21 + y, r - 2, 30 + y), gold[2], 2)
        elif hero == "sentinel":
            d.polygon(
                [
                    (c - 5, 22 + y),
                    (c + 6, 22 + y),
                    (c + 4, y + 28),
                    (c, 31 + y),
                    (c - 4, 28 + y),
                ],
                "#49637a",
                ink,
            )
            d.line((c - 4, y + 23, c, 26 + y, c + 4, 23 + y), "#b5d0cc", 2)
        else:
            d.line((r - 1, 21 + y, c, 28 + y, c - 3, 30 + y), sun, 3)
        d.line((l + 2, y + 21, c, y + 23, r - 1, 21 + y), a, 3)
        d.line((l + 2, y + 20, c, y + 22, r - 1, 20 + y), h, 2)
        d.rectangle((l, y + 31, r, y + 33), wood[0])
        d.line((l, y + 31, r, y + 31), wood[3])
        d.rectangle((c - 2, 30 + y, c + 1, y + 33), wood[1], gold[3])
    elif typ == "back":
        a, b, m, h, sun = cloth_tones[suffix]
        tail = stride + (-3 if f in (11, 12, 16) else 0)
        if hero == "strider":
            d.polygon(
                [
                    (c + 4, 19 + y),
                    (l - 3, 19 + y),
                    (l - 8 + tail, 26 + y),
                    (l - 5 + tail, 26 + y),
                    (l - 10 + tail, 35 + y),
                    (l - 2, 32 + y),
                ],
                m,
                ink,
            )
            d.line((l - 1, 22 + y, l - 6 + tail, 30 + y), sun)
        else:
            d.polygon(
                [
                    (l + 1, y + 18),
                    (r - 1, y + 18),
                    (r + 5 + tail, y + 36),
                    (c + tail, 40 + y),
                    (l - 6 + tail, y + 36),
                ],
                b,
                ink,
            )
            for j in [-1, 0, 1]:
                x = c + j * w
                u = x + tail + j * 2
                d.polygon(
                    [
                        (x - 2, y + 20),
                        (u - 3, y + 35),
                        (u + 2, y + 37),
                        (x + 2, y + 21),
                    ],
                    m,
                )
                d.line((u - 3, y + 35, u + 1, y + 36), gold[3])
            d.line((l + 1, y + 20, l - 3 + tail, y + 32), h, 2)
    else:
        world = next((s for s in rig.MATERIALS if s in name), "forest")
        a, m, h, gem = rig.MATERIALS[world]
        if typ == "armor":
            for u in [l + 1, r - 1]:
                d.polygon(
                    [
                        (u - 4, 23 + y),
                        (u - 2, 19 + y),
                        (u + 2, 19 + y),
                        (u + 4, 23 + y),
                        (u, 25 + y),
                    ],
                    m,
                    ink,
                )
                d.line((u - 3, 22 + y, u - 1, 20 + y, u + 2, 20 + y), h)
                d.point((u, 23 + y), gem)
            d.line((c - 5, 23 + y, c, 26 + y, c + 5, 23 + y), a, 2)
            d.line((c - 4, 22 + y, c, 25 + y, c + 4, 22 + y), h)
            d.polygon(
                [(c, y + 23), (c + 2, 26 + y), (c, 29 + y), (c - 2, 26 + y)], gem, a
            )
            d.point((c, 25 + y), "#fff2cb")
        elif typ == "head":
            d.line((c - 7, y + 9, c, y + 10, c + 6, y + 9), a, 2)
            d.line((c - 7, y + 8, c, y + 9, c + 6, y + 8), h)
            d.polygon([(c, y + 4), (c + 2, 7 + y), (c, y + 10), (c - 2, y + 7)], gem, a)
        elif typ in ["outfit", "legwear", "boots", "pants"]:
            for j, (x, lift) in enumerate([(c - 7, stride), (c + 2, -stride)]):
                if side and j == 0 and typ in ["legwear", "outfit"]:
                    x += 2
                v = 39 - max(0, lift)
                if typ in ["outfit", "boots"]:
                    d.line((x, v + 3, x + 4, v + 3), a)
                    d.line((x, v + 2, x + 2, v + 2), h)
                    d.point((x + 1, v), gem)
                else:
                    d.line((x + 1, v - 2, x + 3, v - 1), ink)
                    d.point((x + 1, v - 3), m)
        elif typ == "gloves":
            for u, v in [(l - 1, 27 + y), (r + 2, 27 + y + arm)]:
                d.line((u - 2, v - 1, u + 1, v - 1), h)
                d.point((u, v), gem)
        elif typ in ["neck", "ring"]:
            u, v = (c, 25 + y) if typ == "neck" else (r + 2, 29 + y + arm)
            d.point((u, v), "#fff4ca")
            d.point((u + 1, v + 1), gem)
    return im


def paint(root):
    for path in sorted((root / "characters/layers").glob("*/*.png")):
        name = path.stem
        hero = path.parent.name
        with Image.open(path) as src:
            base = src.convert("RGBA")
        atlas = sheet(48, 48, 26, 4, lambda f, dr: part(base, hero, name, dr, f))
        save(path.parent, name, atlas)
    towns(root)


def towns(root):
    from functools import lru_cache

    @lru_cache(maxsize=80)
    def atlas(hero, part):
        with Image.open(root / "characters/layers" / hero / (part + ".png")) as im:
            return im.convert("RGBA")

    def resident(region, i, dr, pose):
        hero = rig.CHARACTERS[(i + 1) % 3]
        outfit = ["moss", "tide", "ember"][(i + list(cloth).index(region)) % 3]
        skin = ["warm", "umber", "pale"][(i // 2 + 1) % 3]
        # Roles use village row IDs from city-layout and regional-city.ts.
        smith = i in ([0, 13] if region == "central" else [2, 3])
        hat = i in (
            [2, 3, 8, 9, 11, 12] if region == "central" else [0, 1, 4, 5, 10, 11]
        )
        watch = i in ([4, 5, 16] if region == "central" else [8, 9])
        parts = [
            "body",
            "skin-" + skin,
            "pants-base",
            "inner-" + outfit,
            "outfit-boots-forest-1",
            "face-" + ("vigil" if watch else "calm"),
            "hair-" + ["short", "braid", "crest"][i % 3],
        ]
        if watch:
            parts += ["armor-frozen-1", "head-frozen-0"]
        im, d = canvas(48, 48)
        d.ellipse((10, 39, 38, 46), "#13162968")
        for key in parts:
            im.alpha_composite(
                atlas(hero, key).crop(
                    (pose * 48, dr * 48, pose * 48 + 48, dr * 48 + 48)
                )
            )
        y = rig.frame_geometry(hero, pose)[1]
        x = 24
        color = cloth[region]
        if hat:
            d.polygon(
                [(9, 10 + y), (24, 1 + y), (39, 10 + y), (30, 12 + y), (15, 12 + y)],
                gold[2],
                ink,
            )
            d.line((12, 9 + y, 23, 3 + y, 32, 7 + y), gold[4], 2)
            d.line((13, 10 + y, 35, 10 + y), color, 2)
            if dr != 2:
                d.rectangle((29, 25 + y, 37, 31 + y), wood[1], gold[3])
        if smith:
            d.rectangle((18, 24 + y, 29, 35 + y), wood[2], wood[0])
            d.line((19, 23 + y, 28, 31 + y), gold[3], 2)
            d.rectangle((17, 6 + y, 30, 8 + y), color, ink)
            d.line((13, 26 + y, 13, 38 + y), wood[3], 2)
            d.rectangle((9, 21 + y, 17, 26 + y), "#879899", ink)
        elif not watch:
            d.line((16, 22 + y, 30, 30 + y), color, 3)
            d.line((16, 21 + y, 30, 29 + y), gold[3])
            if not hat:
                d.rectangle((9, 24 + y, 18, 31 + y), "#ebcf93", wood[0])
                d.line((11, 27 + y, 16, 27 + y), wood[1])
        return im

    for r in cloth:
        npc = sheet(
            48, 48, 16, 18, lambda f, i: resident(r, i, f // 4, [0, 5, 6, 8][f % 4])
        )
        save(root / "regions" / r, "city-residents", npc)
        if r == "central":
            save(root / "haven", "city-residents", npc)

    def mara(f, _):
        frame = [0, 1, 2, 3, 10, 18, 19, 20, 21, 22][f]
        if frame in (19, 20, 21):
            return rest(mara(0, 0), frame)
        im, d = canvas(48, 48)
        for part in [
            "back-ember",
            "body",
            "skin-umber",
            "pants-forest",
            "inner-ember",
            "boots-forest-0",
            "face-calm",
            "hair-braid",
        ]:
            im.alpha_composite(
                atlas("wanderer", part).crop((frame * 48, 0, (frame + 1) * 48, 48))
            )
        y = rig.frame_geometry("wanderer", frame)[1]
        d.polygon(
            [(18, 23 + y), (30, 23 + y), (33, 36 + y), (16, 36 + y)], "#acba92", ink
        )
        d.rectangle((21, 29 + y, 28, 33 + y), "#568475")
        d.line((20, 24 + y, 19, 34 + y), "#fff4cb")
        d.ellipse((22, 21 + y, 25, 24 + y), gold[3], wood[1])
        return im

    save(root / "haven", "npc", sheet(48, 48, 10, 1, mara))
