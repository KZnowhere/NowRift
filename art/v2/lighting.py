"""Stepped, translucent light fields and sockets in native sprite coordinates."""

import json
from PIL import Image
from studio import canvas, sheet, save


def light(frame, _):
    im, d = canvas(64, 64)
    # Normal alpha, no blur, runtime blend-mode changes or per-light shaders.
    palette = [(255, 176, 65), (255, 194, 82), (255, 111, 36), (83, 246, 221)]
    for r, a in [(31, 7), (25, 12), (19, 21), (15, 31), (11, 45), (7, 58)]:
        d.ellipse((32 - r, 32 - r, 31 + r, 31 + r), palette[frame] + (a,))
    if frame == 0:
        d.rectangle((30, 29, 33, 34), (255, 236, 142, 139))
    elif frame == 1:
        for x in (26, 30, 34):
            for y in (26, 31, 36):
                d.rectangle((x, y, x + 2, y + 2), (255, 208, 101, 109))
    elif frame == 2:
        d.polygon(
            [(24, 32), (28, 28), (29, 33), (33, 24), (39, 34), (37, 37), (26, 37)],
            (255, 201, 74, 82),
        )
    else:
        d.polygon([(32, 9), (42, 32), (32, 54), (21, 32)], (148, 255, 224, 77))
    return im


def sockets(root):
    # [frame, native x and y relative to bottom-centre]. Never infer gameplay
    # positions from these decorative attachments.
    points = {
        "haven-city-portal": [[3, 0, -95], [0, -54, -73], [0, 54, -73]],
        "haven-city-waypoint": [[3, 0, -30]],
        "haven-city-crystal": [[3, 0, -62]],
    }
    for path in sorted(
        [
            *root.glob("regions/*/*.png"),
            *root.glob("haven/city-stall-*.png"),
            root / "haven/city-shelter.png",
        ]
    ):
        region = path.parent.name
        k = path.stem
        key = ("haven-" if region == "haven" else f"region-{region}-") + k
        with Image.open(path) as im:
            w, h = im.size
        c = w // 2
        if k.startswith("city-stall"):
            points[key] = [[0, 9 - c, -41], [0, c - 10, -41]]
        elif (k.startswith("city-") or region == "central") and k not in (
            "city-tiles",
            "city-trees",
            "city-residents",
            "understory",
        ):
            y = -38 if h >= 108 else -31
            lamps = [-17, 17] if w < 105 else [15 - c, c - 16]
            points[key] = [[0, x, y] for x in lamps]
            if w >= 96:
                for s in (-1, 1):
                    kiln = k == "city-forge" and s == 1
                    points[key].append(
                        [2 if kiln else 1, s * (c // 2), -25 if kiln else -30]
                    )
    return points


def paint(root):
    save(root, "haven/city-lights", sheet(64, 64, 4, 1, light))
    atlas = root / "haven/city-atlas.json"
    meta = json.loads(atlas.read_text())
    meta["lights"] = dict(path="city-lights.png", cell=[64, 64], columns=4, frames=4)
    meta["sockets"] = sockets(root)
    atlas.write_text(json.dumps(meta, indent=2) + "\n")


def overview(stage):
    """Recompose the cached poster from live overrides and the authored city."""
    root = stage / "public/assets"
    haven = root / "haven"
    city = json.loads((stage / "src/game/world/city-layout.json").read_text())
    layers = json.loads((haven / "city-map.json").read_text())["layers"]
    out, d = canvas(city["width"] // 2, city["height"] // 2)
    tiles = Image.open(haven / "city-tiles.png").convert("RGBA")

    def cell(im, f, w, h):
        x, y = f % (im.width // w) * w, f // (im.width // w) * h
        return im.crop((x, y, x + w, y + h))

    for name in ["ground", "terrain", "structures", "foreground"]:
        for row, values in enumerate(layers[name]):
            for col, i in enumerate(values):
                if i >= 0:
                    out.alpha_composite(cell(tiles, i, 16, 16), (16 * col, 16 * row))
    for kind, color in (("boundaries", "#596e67"), ("rails", "#8b7954")):
        for r in city[kind]:
            x, y, w, h = [r[k] // 2 for k in ("x", "y", "w", "h")]
            d.rectangle((x, y, x + w, y + h), color)
            d.line((x, y, x + w, y), "#c6ab78", 2)
    props = Image.open(haven / "city-props.png").convert("RGBA")
    trees = Image.open(root / "regions/central/city-trees.png").convert("RGBA")
    for obj in sorted(
        city["landmarks"] + city["structures"] + city["arcades"] + city["props"],
        key=lambda o: o["y"],
    ):
        if "art" in obj:
            file = obj["art"] + ".png"
            regional = root / "regions/central" / file
            with Image.open(regional if regional.exists() else haven / file) as src:
                im = src.convert("RGBA")
            if file == "npc.png":
                im = cell(im, 0, im.height, im.height)
        else:
            i = obj["frame"]
            im = (
                cell(trees, (i - 56) * 4, 96, 128)
                if i >= 56
                else cell(props, i, 32, 48)
            )
        out.alpha_composite(
            im, (obj["x"] // 2 - im.width // 2, obj["y"] // 2 - im.height)
        )
    save(
        root,
        "haven/terrain",
        out.resize((out.width // 2, out.height // 2), Image.Resampling.NEAREST),
    )
