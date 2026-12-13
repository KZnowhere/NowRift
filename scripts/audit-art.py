"""Snapshot runtime contracts and master artwork at the revision under review."""

import csv, json, subprocess, sys
from pathlib import Path
from PIL import Image

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "work/audit")
folder.mkdir(parents=True, exist_ok=True)
assets, cities = json.loads(
    subprocess.check_output(
        [
            "node_modules/.bin/tsx",
            "-e",
            """
import {ASSETS} from './src/game/presentation/assets';
import {REGION_IDS} from './src/game/world/regions';
import {regionalCity} from './src/game/world/regional-city';
console.log(JSON.stringify([ASSETS,REGION_IDS.map(id=>[id,regionalCity(id)])]));
""",
        ]
    )
)
index = {a["path"]: a for a in assets}
used = set()
manifest = Path("art/v2/sources.json")
sources = json.loads(manifest.read_text())["sources"] if manifest.exists() else {}
for region, city in cities:
    names = ["city-tiles", "city-fx", "city-props", "city-trees", "city-residents"]
    if sources:
        names.extend(["city-lights", "understory"])
    names += [
        obj["art"]
        for kind in ["landmarks", "structures", "arcades", "props"]
        for obj in city[kind]
        if "art" in obj
    ]
    for name in names:
        path = f"/assets/regions/{region}/{name}.png"
        if path not in index:
            path = "/assets/haven/" + name + ".png"
        if path not in index:
            print("Unresolved", region, path)
        used.add(path)


def audit(a):
    p = a["path"]
    k = a["category"]
    n = Path(p).stem
    if a["audit"] == "UNUSED":
        return (
            k,
            "generate-haven" if "/haven/" in p else "character-art",
            "retired",
            "retain for compatibility",
        )
    if "/layers/" in p:
        outfit = n.startswith(("legwear", "pants-base", "outfit-boots"))
        return (
            (
                "equipment"
                if n.startswith(
                    (
                        "legwear",
                        "outfit",
                        "boots",
                        "head",
                        "gloves",
                        "neck",
                        "armor",
                        "ring",
                    )
                )
                else "player"
            ),
            "generate-outfitters" if outfit else "character-layers",
            "CharacterRig + CharacterPreview via appearance.ts",
            "synchronise grip, contours and material ramps",
        )
    if k == "weapon":
        return (
            k,
            "generate-weapon-evolution" if "evolution" in p else "character-layers",
            "CharacterRig + WeaponSprite + CharacterPreview",
            "distinct tier outlines, protect grip",
        )
    if k == "item":
        return (
            k,
            "generate-outfitters"
            if n == "outfitters"
            else "generate-items + enrich-environment + generate-outfitters",
            "ItemIcon + RpgScreen",
            "match worn finish",
        )
    if "/haven/" in p or "/regions/" in p:
        source = (
            "generate-regions"
            if "/regions/" in p
            else "generate-haven-city"
            if n.startswith("city-") or n == "terrain"
            else "enrich-environment"
            if n in ["npc", "forge", "inn", "store", "workshop", "market", "wardrobe"]
            else "generate-haven"
        )
        user = (
            "HavenCity"
            if p in used
            else "PreloadScene + journey.css"
            if n == "portal"
            else "fallback / offline only"
        )
        kind = (
            "vegetation"
            if "tree" in n or n == "understory"
            else "tileset"
            if n == "city-tiles"
            else "map"
            if n == "terrain"
            else "NPC"
            if k == "character"
            else "ambient"
            if k == "vfx"
            else "props"
            if n
            in [
                "chest",
                "board",
                "city-props",
                "dummy",
                "harbor-boat",
                "rice-terrace",
                "coastal-cliff",
            ]
            else "architecture"
        )
        return (
            kind,
            source,
            user,
            dict(
                vegetation="separate species, crown planes and roots",
                tileset="cluster paving and blend banks",
                map="sync composition",
                NPC="occupation, profile and gait",
                ambient="readable low-cost loops",
                props="contact shadows and rim lighting",
                architecture="vary eaves, trades and recessed openings",
            )[kind],
        )
    if "/interactions/" in p:
        return (
            "ambient",
            "enrich-environment",
            "CinematicLanding.module.css"
            if n == "portal"
            else "fallback / offline only",
            "preserve existing loop",
        )
    if "/skills/" in p or n == "projectiles":
        return (
            "combat effects",
            "generate-effects",
            "CombatVfx + GameScene",
            "separate attack and impact gestures",
        )
    if k == "branding":
        return k, "generate-branding.mjs", "manifest + React shell", "preserve brand"
    source = (
        "generate-assets"
        if n in ["player", "key-art", "icons", "particles"]
        else "world-art"
    )
    user = (
        "WorldMap + HavenGame"
        if n == "preview"
        else "globals.css + React shell"
        if n in ["player", "key-art", "icons"]
        else "GameScene + world-renderer"
    )
    return (
        k,
        source,
        user,
        {
            "enemy": "readable wind-up, recoil and collapse",
            "boss": "unique elemental gesture and crown",
            "prop": "facets and contact shade",
            "terrain": "break repeat, keep hazard contrast",
            "vfx": "bound pool",
        }.get(k, "retain identity"),
    )


seen = {}
with (folder / "inventory.csv").open("w") as fh:
    out = csv.writer(fh, lineterminator="\n")
    out.writerow(
        "path id category dimensions cell grid pivot texture consumer source construction status review duplicateOf".split()
    )
    for a in assets:
        kind, src, user, review = audit(a)
        if a["path"] in sources:
            src = sources[a["path"]]
            if src.endswith("/plaza.py") and a["key"] == "haven-city-props":
                src = "art/v2/town.py + " + src
            if a["key"] == "haven-terrain":
                user = "service worker / offline poster"
            if a["key"] == "haven-city-lights":
                review = "attach native sockets and cap the visible pool"
        dup = seen.setdefault(a["sha256"], a["path"])
        production = (
            "layered animated"
            if "/layers/" in a["path"]
            else "animated"
            if a.get("animations")
            or kind in ["ambient", "NPC", "vegetation"]
            and a["frameCount"] > 1
            else a["kind"]
        )
        status = (
            "unused"
            if user == "retired"
            else "fallback"
            if "offline" in user
            else "keep"
            if review.startswith(("retain", "preserve"))
            else "refine"
        )
        if a["path"] in sources and status not in ("unused", "fallback"):
            status = "V2"
        out.writerow(
            [
                "public" + a["path"],
                a["id"],
                kind,
                f"{a['width']}x{a['height']}",
                f"{a['frameWidth']}x{a['frameHeight']}",
                f"{a['columns']}x{a['rows']}",
                a["pivot"],
                a["key"],
                user,
                src if "." in src else src + ".py",
                "procedural " + production,
                status,
                review,
                dup if dup != a["path"] else "",
            ]
        )
    for p in sorted(
        [
            *Path("art").rglob("*.svg"),
            *Path("art").rglob("*.png"),
            *Path("public").rglob("*.webp"),
        ]
    ):
        size = "32x32" if p.suffix == ".svg" else "%dx%d" % Image.open(p).size
        landing = "landing" in str(p)
        src = (
            "prepare-landing-assets.mjs"
            if p.suffix == ".webp"
            else "art/landing/README.md"
            if landing
            else "generate-" + p.parent.name + ".py"
        )
        out.writerow(
            [
                p,
                p.stem,
                "landing" if landing else "equipment master",
                size,
                size,
                "1x1",
                "n/a",
                "DOM / source",
                "CinematicLanding" if landing else p.parent.name + " atlas review",
                src,
                "derivative"
                if p.suffix == ".webp"
                else "image master"
                if landing
                else "procedural SVG",
                "keep" if landing else "V2" if sources else "refine",
                "retain provenance" if landing else "synchronise atlas",
                "",
            ]
        )
    for path, shape, source, user in [
        (
            "public/assets/haven/city-map.json",
            "112x94",
            "generate-haven-city.py",
            "HavenCity",
        ),
        (
            "src/game/world/city-layout.json",
            "3584x3008",
            "authored layout",
            "city.ts + atlas",
        ),
    ]:
        out.writerow(
            [
                path,
                Path(path).stem,
                "map",
                shape,
                "16x16 @2",
                "5 layers" if "map" in path else "world units",
                "top left",
                "data",
                user,
                source,
                "layout",
                "keep",
                "freeze collision and landmarks",
                "",
            ]
        )
print(len(assets), "runtime PNGs;", len(assets) - len(seen), "byte duplicates")
