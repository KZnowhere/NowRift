# Riverlight sources

The new game artwork is original NowRift work released under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), following the existing gameplay art licenses. The reference titles informed the art direction only. The existing logo, identity marks and cinematic masters remain separate. See [landing sources](../landing/README.md) for their provenance.

## Editing

Use Python 3.11+ with the Pillow version in [requirements-art.txt](../../scripts/requirements-art.txt) and the project's locked Node dependencies. Start at the repository root.

1. Run `npm run assets:preview` for an isolated build in `work/preview`. Inspect the painted cells on light and dark backgrounds. Confirm contact and hand points at native scale before publishing.
2. Run `npm run assets:generate` to publish changed assets and rebuild the TypeScript index. Run `npm run assets:verify` to repeat the build in a clean staging directory, compare bytes and check the runtime contracts.
3. The landing WebPs have their own workflow. Run `npm run assets:landing` after updating the captured source screens or the desert preview. This also refreshes the derivative hashes.
4. Review [the art direction and in-game comparisons](../../docs/visual-v2/README.md) and run the tests there. Commit the drawing changes with their generated artifacts.

[The source manifest](sources.json) maps public PNG URLs to their last V2 drawing pass. The main publisher runs the legacy base passes in a temporary directory, then calls [studio.py](studio.py). Legacy CLI entry points also go through the publisher. The composite town prop atlas uses both town and plaza passes. The cached overview combines regional and city sources. Gear SVGs, the item atlas and weapon metadata come from the equipment generators under `scripts/`.

| Edit | Drawing pass | Native contract |
| --- | --- | --- |
| Ground surfaces and banks | land.py | City cells 16 px, campaign cells 32 px |
| Districts, arcades and shops | town.py | Bottom-center origin, existing footprints |
| Regional trees and ground cover | grove.py | 96 × 128 crowns, 32 × 32 plants |
| Heroes, equipment layers, residents | actors.py | Modular 48 px cells, 26 columns per facing |
| Enemy and guardian poses | bestiary.py | Ten 32 px or 64 px cells, recoil flash in cell 5 |
| Spell seals, arcs, shots and motes | effects.py | 48 px casts, 16 px bolts, 4 px flecks |
| Public squares and expedition gate | plaza.py | Reuse the existing landmark boxes |
| Regional landmarks and animated water | scenery.py | Native frames from the asset registry |
| Facade lights and town overview | lighting.py | Four 64 px masks and local offsets |
| Held items and tiers | [weapon generator](../../scripts/generate-weapon-evolution.py) | 32 px cells with grip at (16, 24) |
| Outfitters catalogue | [outfitters generator](../../scripts/generate-outfitters.py) | 32 px icon cells |

Each pass must be deterministic. Keep the runtime paths, original CC0 notices and authored data intact. Any future external contribution should retain its master, license, author and import recipe separately from the generated output.
