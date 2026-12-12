# NowRift • Riverlight

[Compare the four forges and the practice guardian](after/comparison.png) · [Watch the four guardians](after/poses.gif) · [Review the milestone captures](studies/milestones.png) · [Inspect the source manifest](../../art/v2/sources.json) · [Read the measurements](#measurements)

The V2 drawing passes cover 502 runtime PNGs, including 327 modular character layers. The equipment generators produce 40 editable SVGs. The [new inventory](after/inventory.csv) also tracks retained artwork, aliases, maps and source images. The project keeps the existing Phaser Canvas renderer and save format.

[![Four guardians performing their idle, walk, attack, hit and collapse poses, with their regional seals](after/poses.gif)](after/guardians.png)

The loop holds each sampled pose for inspection. The game uses its own attack countdowns and event timing. [Open the static frame sheet](after/guardians.png) for a motion-free view.

## Screenshot review

| Scene | Main at 7e8fc90 | Riverlight | Phone comparison |
| --- | --- | --- | --- |
| Rift Heaven arrival | [Before](before/rift-heaven.png) | [After](after/rift-heaven.png) | |
| North · Wiang Mekha | [Before](before/north.png) | [After](after/north.png) | [Before](before/north-mobile.png) · [After](after/north-mobile.png) |
| Northeast · Nakhon Hinsai | [Before](before/northeast.png) | [After](after/northeast.png) | [Before](before/northeast-mobile.png) · [After](after/northeast-mobile.png) |
| Central · Ember & Anvil | [Before](before/central.png) | [After](after/central.png) | [Before](before/central-mobile.png) · [After](after/central-mobile.png) |
| South · Samut Khram | [Before](before/south.png) | [After](after/south.png) | [Before](before/south-mobile.png) · [After](after/south-mobile.png) |
| North at night | [Before](before/mountain-night.png) | [After](after/mountain-night.png) | |
| 150 targets in practice | [Before](before/combat.png) | [After](after/combat.png) | [Before](before/combat-mobile.png) · [After](after/combat-mobile.png) |
| Forest guardian warning | [Before](before/guardian.png) | [After](after/guardian.png) | |
| Regional art sheets | [Before](before/capitals.png) | [After](after/capitals.png) | |
| Poses, equipment and spells | [Before](before/motion.png) | [After](after/motion.png) | |

[Expedition return gate](after/expedition.png) · [Wardrobe](after/wardrobe.png) · [Mobile equipment](after/wardrobe-mobile.png) · [Crafting](after/crafting.png) · [Fire Orb stress](after/pixel-spells-combat.png) · [Mobile stress](after/pixel-spells-mobile.png)

Stage 10 phase changes and hazard boundaries in [Whispering Forest](after/forest-10-boss.png), [Lost Desert](after/desert-10-boss.png), [Frozen Abyss](after/frozen-10-boss.png) and [Infernal Depths](after/infernal-10-boss.png).

## M01 | Audit at 7e8fc90816a29caa745457086e5683eed8c65c8a

[Inventory](before/inventory.csv) covers all 532 runtime PNGs, six landing WebPs, two landing masters, 40 generated equipment SVGs and two authored/derived map data files. The registry uses the public URL as logical ID. Grid entries are columns × rows, pivots are normalized registry defaults. Consumer families are inferred from scene routing, regional overrides, appearance selection and UI references. “Fallback” includes offline-only paths and buildings masked by regional overrides. It does not imply that a file can safely be deleted. SHA-256 matches identify 165 extra byte-identical PNGs, including intentional shared body parts and practice aliases. Keep these paths stable. The landing masters and their derivation are documented in art/landing/README.md. Branding is separate.

[Capitals](before/capitals.png) · [Motion and equipment](before/motion.png) · [Rift Heaven](before/rift-heaven.png) · [Central](before/central.png) · [North](before/north.png) · [Northeast](before/northeast.png) · [South](before/south.png) · [Night](before/mountain-night.png) · [Crowd](before/combat.png) · [Guardian](before/guardian.png) · [Mobile](before/combat-mobile.png) · [Measurements](before/samples.json)

The maps use five city layers including a hidden collision mask. Central water sits on the terrain layer and the other regions put water in ground. The full map and minimap consume layout coordinates independently. Combat uses generated 32 px tile IDs 0–2, with 2 carrying gameplay meaning. The central forge repeats annexes, bright checkerboard paving competes with feet, and circular or triangular crowns repeat across species. Residents share block faces. Regional treasure requests an unregistered cache image in three cities. Enemies have two spare frames. A separate death pool plays two collapse frames after removal. The practice forest has its own keys. Weapon tiers have a good resolver but thin blade profiles. Effects already have bounded playback. The old full generator omits regional overrides.

## Art direction and review gates

- Light from upper left. Use blue-black contours, cool contact shadows, a broad local midtone, a narrow sun plane and isolated ivory highlights. Keep the paving range below the hero's face, sparks and warning edges. Break repetition with joined clusters and deliberate negative space.
- North pairs spruce, mist jade and gold over raised timber. Northeast pairs iron earth, honey sandstone and indigo woven cloth. Central pairs river green, cinnabar and carved gilded wood. South pairs turquoise shutters, apricot plaster, warm clay and curving fronds. Borrow architectural principles only.
- Check entrances and thresholds at the original bottom center, with the player in front and behind. Preserve 16 px city cells at 2×, 32 px wilderness cells, 48 px directional poses and 32 px equipment with a fixed (16,24) grip. Review each family against its predecessor on both dark and light ground. Check silhouette at native size, paired extremities in motion, edge alpha, material contrast and UI cropping.
- Keep magical highlights local. Leave the center of large attacks open and render dangerous boundaries above decoration. Test paused, reduced and crowded playback separately. Keep NPC schedules, maps, encounters and persistent state out of the drawing code.

The baseline used system Chromium in an isolated context, a production compilation with NEXT_PUBLIC_E2E=1, the existing city fixture, real map travel, and practice stress and boss fixtures. Samples record three seconds of requestAnimationFrame cadence in each viewport. They are not hardware benchmarks for phones. The baseline build, assets:check and three asset registry tests passed.

## M02 | Reproducible production

Use Python with scripts/requirements-art.txt and the locked Node dependencies. Run `npm run assets:preview` for a disposable tree under work/preview, `npm run assets:generate` to publish and index, and `npm run assets:verify` for a read-only comparison plus registry checks. Standalone legacy script invocations route through the isolated publisher. Base passes run in a clean staging root in a fixed order, including regional art. The publisher validates images before replacing changed files. Only generated PNG, JSON and SVG outputs move from staging. It never regenerates branding, landing masters or license text. Original V2 drawing code lives under art/v2. Git records source revisions and asset-index.ts records SHA-256, byte size and dimensions.

A clean baseline rebuild reproduced all 571 gameplay artifacts byte for byte. The original split dagger practice icon has an intentional gap between blades. Grip validation applies to the 24 equipped evolution cells. Added grid, pivot and regional reference checks, and resolved three treasure markers to the existing chest texture. Ten asset and animation tests and typecheck passed.

## M03 | Ground and banks

[Tile study](studies/terrain.png). Extended the existing 80 city cells by 48 transparent bank, grass and kerb masks, selected by north/east/south/west neighbours. City rendering reuses the structures layer. Wilderness atlases use 20 cells per material (four interiors and an edge-mask block) at the same 32 px grid. The adapter maps a copy of the campaign layout. Practice uses a 256 px repeat with clustered undergrowth. The serialized city map and simulation stay unchanged. Asset validation, typecheck and 28 city, region and terrain tests passed. The stylized atlas still uses its own symbol palette.

## M04 | Towns and trades

[Trade study](studies/towns.png). Rebuilt regional facades, stalls, service signs, balconies and annexes. The plaza now uses the same crystal motif as the gate and waypoints. Shop inventory still comes from the original landmark. Two extra stall variants per outlying region separate remedies and resources from clothing. The first forge screenshot showed fire hovering beside the new kiln, so the presentation now derives its position from the actual facade dimensions. The prop atlas retains its frame IDs, including unused spare cells. Reviewed the four cities in Phaser and ran 33 focused tests plus the asset checks.

## M05 | Planting

[Canopy study](studies/groves.png). Crown planes, bark, roots, vines, fruit, blossom and fronds at 96 × 128. Ground cover uses 32 × 32 native plants, reeds, fungi and reflective ripples. Each visible window reuses at most 20, 54 or 84 ground sprites. Selection is by map cell. The camera can change which plants fit the limit. Trees in front of the player fade in both modes. The northern waterfall retains its four-frame contract and receives a new strip in M10. Captured four cities and practice after the change. Typecheck, asset checks and 34 tests passed. Inspection of the death pool also corrected the initial audit's description of enemy collapse.

## M06 | Characters

[Pose study](studies/actors.png). Repainted 327 modular sheets and the resident and Mara strips. Retained Mara's original braid, apron, brooch, skin and palette. All equipment still resolves through the saved appearance and weapon instances. Preview strips now use the actual frame list and joint positions, including reversed respawn. The old independent idle bob and a half-step rounding mismatch could slip the grip. The new pixel test samples 828 hand positions across three archetypes, three skin palettes, four directions and 23 held frames. Death frames hide the held layer. A clean rebuild, typecheck, all 70 presentation tests and the four-city and combat capture passed. NPC props are decorative and schedule data is unchanged.

## M07 | Bestiary

[Species](studies/enemies.png) · [Guardian strips](studies/bosses.png). Rebuilt all 20 named regional species, four guardians, practice aliases and the campaign preview compositions. Frame 8 breathes, 9 prepares, 4 releases, 5 recoils and 6–7 break apart. Enemy poses read attack and charge countdowns. A separate high-depth graphics pass still draws real hazard coordinates. Enemies outside the padded view skip sprite work. Combat captures, typecheck, asset validation and 148 presentation and campaign tests passed. Countdown sampling covers 1×, 2× and 4× at 30 Hz. The end-of-battle overlay can interrupt the final death animation.

## M08 | The arsenal

[Four families and six tiers](studies/arsenal.png). Recut the 24 vector sources and atlas, the practice variants and the 16 Outfitters pieces. The historical tool cells and protected legacy item cells stay intact. Unowned catalogue entries can now show their family at base tier. Owned instances, previews and both scenes use the existing resolver, grip and +3 breakpoints. The production rebuild, typecheck, 74 presentation tests and practice, mobile and guardian captures passed. High-tier ornaments share a 32 px cell so they gain complexity within the old reach.

## M09 | Feedback

[Spells and seals](studies/effects.png). Twelve 48 px atlases. Every release and impact still has eight frames. Iron and ember arcs use the actual heading and radius. The line shows the exact upgraded arc, while the sprite follows the base 1.8 or 2.9 radian sweep. Four regional seals, a critical cross, tiered tip sparkle and new travelling bolts use presentation data only. Bolts keep the five original 16 px columns in row zero and add three rows. Hostile shots have a red rim and draw above spell art. Training also uses the new frames.

The initial fire-orb stress capture hid much of the guardian. Overlapping impacts now share brightness by 24 px cell. Cosmetic pulses sit below warnings, the true hazard circles and charge lanes retain their own graphics pass. The timeline caps are still 20 for reduced effects and 32, 64 and 96 by quality. Rechecked the guardian, 150-enemy practice and mobile compositions. Typecheck, asset checks and 149 presentation and campaign tests passed.

## M10 | Light, motion and performance

[Public square](studies/plaza.png) · [Landmarks](studies/landmarks.png) · [Ambient strips](studies/ambience.png) · [Wilderness materials and edges](after/terrain.png)

- Lanterns, windows, kilns and crystals share a four-cell mask sheet. Facade offsets come from the atlas. Dawn and dusk warm the scene, with a cool grade at night. Visible lights are capped at 8, 22 and 38 for Low, Medium and High. Reduced effects removes flicker and drifting motes. Leaves, sparks, water reflections and world-specific snow or embers supply local atmosphere.
- The renderer composites the four visible town layers once in 512 px chunks at native scale. The hidden collision layer stays separate. The scene releases the chunks at teardown. Camera bounds limit scenery, foliage, light and VFX work. Only the visited region and selected appearance are requested for a town, with one starter canopy also retained for offline expeditions.
- The plaza fountain, shrine, market, watchtower, regional landmarks, waterfall, rocks and return gate use the new materials. Guardian occlusion checks cover both shoulders. Baked recoil highlights work with Canvas. The service worker places warmed art in the same cache its fetch handler reads and precaches the starter spells. Four landing derivatives show current gameplay or world art. The two cinematic masters and branding stay intact.
- Expedition review exposed a row stride of eight in a ten-column wilderness atlas. The resulting path broke into disconnected pieces. A new pixel test failed against that output. It now compares four sides of 128 masked tiles with their matching interiors. The corrected tiles preserve every material ID in the campaign data.

## Measurements

[Baseline samples](before/samples.json) · [V2 samples](after/samples.json) · [City, combat, effects, playthrough and stress data](after/benchmarks.json)

Headless Chromium 156 on Linux with a two-CPU quota, using the game's Canvas renderer. The 390 × 844 column uses Chromium's 4× CPU slowdown. City and normal-speed combat rates count browser animation callbacks. The last column gives the 95th percentile frame interval for desktop and throttled viewport respectively, in milliseconds. Longer intervals indicate stutter.

| Sample | Desktop fps | 390 × 844 fps | p95 ms |
| --- | ---: | ---: | ---: |
| Central, 1440 × 1000 desktop | 59.5 | 58.4 | 16.8 / 16.8 |
| North | 58.6 | 46.4 | 16.8 / 50.0 |
| Northeast | 59.4 | 59.2 | 16.8 / 16.8 |
| South | 58.6 | 49.6 | 16.8 / 33.4 |
| 150 enemies at 1×, 1280 × 900 desktop, 8 seconds | 58.8 | 42.0 | 16.8 / 49.9 |

The central city improved from 25.2 to 58.4 fps on the throttled viewport between the earlier M10 tile renderer and the composite cache. The estimated RGBA texture footprint increased from 20.1 to 30.4 MiB. Other cities used about 20.7 MiB. These estimates count texture source dimensions and exclude canvas backing stores, compositor overhead and other browser allocations.

The separate three-second capture series used unthrottled desktop and phone viewports. Scene update counters measured 59.9–60.3 updates/s across Rift Heaven, the four capitals and the 150-target fixture. The earlier baseline contains browser cadence only. The raw city reports include Phaser's internal loop estimate, which runs higher than observed scene updates. The table uses browser intervals for repeatability.

With **both 4× combat speed and 4× CPU throttling**, three M10 runs measured 36.2, 33.5 and 27.1 scene updates/s with 150 enemies. Three further isolated runs on the final instrumented build measured **26.4, 28.2 and 34.4 updates/s**. Each passed the wall-time and memory checks. The median fell below the 30 fps target. Low quality measured 29.6 updates/s with a 30 fps cap in the earlier M10 run. The separate synthetic Fire Orb test sampled 12 combinations of 1×, 2× and 4× speed with Low, Medium, High and Reduced Effects. Peak active counts reached the respective caps of 32, 64, 96 and 20. All samples had valid sprite frames.

## Validation

- The read-only rebuild reproduced all 588 gameplay artifacts. Index and contract checks covered 548 public PNGs, 50 item references, animation bounds, socket positions and pivots. The full unit suite passed 705 tests in 39 files. Typecheck, lint and formatting passed.
- The seeded survival run reached victory at level 23 with 911 kills. Node stress covered 3,600 ticks and 180 enemies with a 0.69 ms p95 simulation cost. This excludes rendering.
- The first local 162-test browser run recorded 159 passes, two failures and one production-only skip. The 320 px night sample and throttled 4× wall-clock assertion failed. The earlier M09 GitHub run also failed the offline town-to-forest trip. M10 updated the grade and offline cache. The timing test now samples both endpoints in a render callback to avoid comparing a stale frame immediately after a click. Its independent wall clock, 50 ms tolerance and game simulation are unchanged.
- All 27 focused browser checks passed, including the three previously failing cases. Another 13 passed after the final hit and portal work, covering the cities, speeds, quality presets, Free Mode, harvesting, extraction, crafting, equipment previews, checkpoint recovery and the offline expedition. A standard production build passed three checks including the Town Map travel and reload case skipped by the instrumented run.
- All six campaign cases passed with the corrected art. These exercised every world across 40 normal missions and the Hard and Nightmare versions of stages 5 and 10, including boss phase changes.
- After the atlas correction, expedition recovery, landing art and Free Mode gathering passed. During concurrent campaign testing the offline timed walk stopped at the courier's letter before reaching the portal. The same offline test then passed twice in isolation, with the original movement and assertions. The last three isolated 4× timing tests also passed. These are separate runs. The entire 162-test suite has not been rerun locally in a single pass on the final commit.

### M10 follow-up | Town Map

[Zoomed local map](after/town-map.png) · [Regional route](after/region-map.png) · [390 px touch layout](after/town-map-mobile.png)

The [first M10 GitHub run](https://github.com/kzabCde/NowRift/actions/runs/49015699501) recorded 160 browser passes, one production-only skip and one failure. The sticky destination panel could intercept a drag on the zoomed map. Local repetition also showed that opening the map immediately after walking could save the previous HUD position. The HUD normally refreshes every 180 ms.

At 900 px and wider, travel controls now sit beside the map. Smaller screens retain the sticky controls above it. Opening the map locks movement and saves the exact position Phaser publishes at that moment. The original pan, zoom, destination and saved-position test passed five consecutive times. Pointer and overflow checks passed at 320, 390, 900, 1024 and 1440 px. The gap between the draggable map and the panel measured 37 px at 900 × 700, 67 px at 1024 × 768 and 46 px at 1440 × 1000.

Six additional browser cases passed, covering travel and stale saves, 320 px Thai touch controls, offline reload and departure, visible travel actions, four-city return and reload, and pinch and drag gestures.

## Limits and review notes

- No physical phone or tablet was available. CPU throttling on a desktop browser does not reproduce device memory pressure, heat or battery constraints. The most demanding test fell below 30 updates/s. The city cache trades about 10.3 MiB for smoother scrolling in the central map.
- Warning circles can overlap during phase three. Their high-contrast edges remain above cosmetic sprites and can cross a guardian's silhouette. A victory overlay can cut short the end of a death sequence. Recheck these encounters on low-end touch hardware at 4×.
- The map and minimap keep their existing illustrative symbols. The staged build retains pre-layered heroes, fallback buildings, title art, interface icons and historical equipment cells for compatibility. Identical files include deliberate aliases and shared layer masks. Source ownership is tracked per PNG, including atlases with retained cells.
- The northern, northeastern and southern cities share some plaza fixtures and interaction signs. Cloth, woodwork, rooflines, paving and species distinguish them. Light weather uses the existing ambient system. Combat, map, quest, save and economy rules have no new dependencies.
- Timing and scene contents vary between browser runs. Practice and progression screenshots use fixtures in disposable contexts. The 150-target spell test fixes health and positioning to isolate the renderer. Campaign tests use objective helpers to reach each encounter. The independent survival playthrough simulates the full run.

## Reproduce the review

Follow [the source guide](../../art/v2/README.md) for pinned tool versions and art generation. Run the normal build for the production-only map case. The instrumented build exposes the project's existing test interface only for local checks.

```sh
npm ci
npm run assets:verify
npm run lint
npm run format:check
npm run test:playthrough
npm run test:stress
npm run build
npm run test:browser -- e2e/city.spec.ts:464
NEXT_PUBLIC_E2E=1 npm run build
NOWRIFT_E2E=1 npm run test:browser
```

The prebuild hook also runs the asset checks, TypeScript and unit tests. To refresh the gallery, start the instrumented server with `npm run start -- --hostname 127.0.0.1 --port 3200` and run the following in another shell.

```sh
MEASURE=1 ./node_modules/.bin/tsx scripts/capture-visual.ts docs/visual-v2/after
python3 scripts/art-sheets.py docs/visual-v2/after
python3 scripts/audit-art.py docs/visual-v2/after
```

The browser suite supplies the inventory, crafting, attack and stage 10 captures under `test-results/`. The original baseline, milestone crops and run-specific benchmark records stay as review evidence. When replacing source captures for the landing page, refresh the WebP derivatives and manifest with `npm run assets:landing`.
