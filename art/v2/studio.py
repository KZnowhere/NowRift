"""Riverlight, original NowRift production sources. SPDX-License-Identifier: CC0-1.0"""

from PIL import Image, ImageDraw


def canvas(w, h, color=None):
    im = Image.new("RGBA", (w, h), color)
    return im, ImageDraw.Draw(im)


def sheet(w, h, columns, rows, paint):
    atlas = Image.new("RGBA", (w * columns, h * rows))
    for row in range(rows):
        for col in range(columns):
            frame = paint(col, row)
            if frame.size != (w, h) or frame.mode != "RGBA":
                raise ValueError(f"Wrong cell {col},{row} in {paint}")
            atlas.alpha_composite(frame, (col * w, row * h))
    return atlas


def save(root, path, im):
    file = root / (path + ".png")
    file.parent.mkdir(parents=True, exist_ok=True)
    im.save(file, optimize=True)


def validate(root):
    for path in sorted(root.rglob("*.png")):
        with Image.open(path) as im:
            im.load()
            if not im.getbbox() or max(im.size) > 4096:
                raise ValueError(f"Empty or oversized texture {path}")
            if "layers" in path.parts:
                if im.size != (1248, 192) or im.mode != "RGBA":
                    raise ValueError(f"Invalid 26×4 rig {path}")
                # Some layers disappear when facing away. Entirely opaque frames
                # or missing transparency would hide every underlying body part.
                for row in range(4):
                    for col in range(26):
                        x, y = 48 * col, 48 * row
                        if im.getpixel((x, y))[3] or im.getpixel((x + 47, y))[3]:
                            raise ValueError(f"Invalid gutter {path} at {col},{row}")
            if im.mode == "RGBA" and path.stem == "weapon-evolution":
                for y in range(24, im.height, 32):
                    for x in range(16, im.width, 32):
                        if im.getpixel((x, y))[3] != 255:
                            raise ValueError(f"Missing grip {path}, {x},{y}")


def finish(stage):
    root = stage / "public/assets"
    import land

    land.paint(root)
    import town

    town.paint(root)
    import grove

    grove.paint(root)
    import actors

    actors.paint(root)
    import bestiary

    bestiary.paint(root)
    import effects

    effects.paint(root)
    validate(root)
