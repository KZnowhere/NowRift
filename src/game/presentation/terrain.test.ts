import { expect, test } from "vitest";
import mapData from "../../../public/assets/haven/city-map.json";
import { STAGES } from "../campaign/content";
import { constructMap } from "../campaign/maps";
import { regionalTerrain } from "../world/regional-terrain";
import { regionalCity } from "../world/regional-city";
import { REGION_IDS } from "../world/regions";
import { cityTiles, combatTiles } from "./terrain";
import { pixelAsset } from "./assets";
test("city banks stay inside the atlas without changing water, bridges or navigation", () => {
  for (const id of REGION_IDS) {
    const layers =
      id === "central"
        ? mapData.layers
        : regionalTerrain(regionalCity(id), id).layers;
    const copy = structuredClone(layers),
      render = cityTiles(layers);
    expect(layers).toEqual(copy);
    expect(render.collision).toBe(layers.collision);
    expect(render.terrain).toBe(layers.terrain);
    expect(render.ground.flat().map((n) => n >> 2)).toEqual(
      layers.ground.flat().map((n) => n >> 2),
    );
    const count = pixelAsset(
      id === "central" ? "haven-city-tiles" : `region-${id}-city-tiles`,
    )!.frameCount;
    expect(render.structures.flat().every((n) => n >= -1 && n < count)).toBe(
      true,
    );
  }
});
test("combat embellishment is deterministic and preserves every stage material", () => {
  for (const stage of STAGES) {
    const { tiles } = constructMap(stage),
      copy = structuredClone(tiles);
    const render = combatTiles(tiles, stage.environment.seed);
    expect(render).toEqual(combatTiles(tiles, stage.environment.seed));
    expect(tiles).toEqual(copy);
    expect(render.flat().map((n) => Math.floor(n / 20))).toEqual(copy.flat());
    expect(Math.max(...render.flat())).toBeLessThan(
      pixelAsset(stage.worldId + "-tiles")!.frameCount,
    );
  }
});

test("ground cover stays seeded and clear of the bridge decks", async () => {
  const { groundCover } = await import("./terrain");
  for (const id of REGION_IDS) {
    const data = cityTiles(
      id === "central"
        ? mapData.layers
        : regionalTerrain(regionalCity(id), id).layers,
    );
    const a = groundCover(data);
    expect(a).toEqual(groundCover(data));
    const size = pixelAsset(`region-${id}-understory`)!.frameCount;
    expect(a.flat().length).toBeGreaterThan(0);
    expect(
      a
        .flat()
        .every(
          (p) =>
            p.kind * 4 + 3 < size && data.ground[p.y >> 5][p.x >> 5] >> 2 !== 5,
        ),
    ).toBe(true);
  }
});
