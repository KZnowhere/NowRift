# NowRift • Riverlight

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

[Canopy study](studies/groves.png). Crown planes, bark, roots, vines, fruit, blossom and fronds at 96 × 128. Ground cover uses 32 × 32 native plants, reeds, fungi and reflective ripples. Each visible window reuses at most 20, 54 or 84 ground sprites. Selection is by map cell. The camera can change which plants fit the limit. Trees in front of the player fade in both modes. The northern waterfall keeps its existing four-frame loop. Captured four cities and practice after the change. Typecheck, asset checks and 34 tests passed. Inspection of the death pool also corrected the initial audit's description of enemy collapse.

## M06 | Characters

[Pose study](studies/actors.png). Repainted 327 modular sheets and the resident and Mara strips. Retained Mara's original braid, apron, brooch, skin and palette. All equipment still resolves through the saved appearance and weapon instances. Preview strips now use the actual frame list and joint positions, including reversed respawn. The old independent idle bob and a half-step rounding mismatch could slip the grip. The new pixel test samples 828 hand positions across three archetypes, three skin palettes, four directions and 23 held frames. Death frames hide the held layer. A clean rebuild, typecheck, all 70 presentation tests and the four-city and combat capture passed. NPC props are decorative and schedule data is unchanged.

## M07 | Bestiary

[Species](studies/enemies.png) · [Guardian strips](studies/bosses.png). Rebuilt all 20 named regional species, four guardians, practice aliases and the campaign preview compositions. Frame 8 breathes, 9 prepares, 4 releases, 5 recoils and 6–7 break apart. Enemy poses read attack and charge countdowns. A separate high-depth graphics pass still draws real hazard coordinates. Enemies outside the padded view skip sprite work. Combat captures, typecheck, asset validation and 148 presentation and campaign tests passed. Countdown sampling covers 1×, 2× and 4× at 30 Hz. The end-of-battle overlay can interrupt the final death animation.

## M08 | The arsenal

[Four families and six tiers](studies/arsenal.png). Recut the 24 vector sources and atlas, the practice variants and the 16 Outfitters pieces. The historical tool cells and protected legacy item cells stay intact. Unowned catalogue entries can now show their family at base tier. Owned instances, previews and both scenes use the existing resolver, grip and +3 breakpoints. The production rebuild, typecheck, 74 presentation tests and practice, mobile and guardian captures passed. High-tier ornaments share a 32 px cell so they gain complexity within the old reach.

## M09 | Feedback

[Spells and seals](studies/effects.png). Twelve 48 px atlases. Every release and impact still has eight frames. Iron and ember arcs use the actual heading and radius. The line shows the exact upgraded arc, while the sprite follows the base 1.8 or 2.9 radian sweep. Four regional seals, a critical cross, tiered tip sparkle and new travelling bolts use presentation data only. Bolts keep the five original 16 px columns in row zero and add three rows. Hostile shots have a red rim and draw above spell art. Training also uses the new frames.

The initial fire-orb stress capture hid much of the guardian. Overlapping impacts now share brightness by 24 px cell. Cosmetic pulses sit below warnings, the true hazard circles and charge lanes retain their own graphics pass. The timeline caps are still 20 for reduced effects and 32, 64 and 96 by quality. Rechecked the guardian, 150-enemy practice and mobile compositions. Typecheck, asset checks and 149 presentation and campaign tests passed.
