import type Phaser from "phaser";
import { onSceneEnd } from "./lifecycle";

type Layers = Record<
  "ground" | "terrain" | "structures" | "foreground" | "collision",
  number[][]
>;

/** The static layers all precede props and actors. Bake once, in their native
 * order. 512 px chunks bound the source rectangle even at mobile zoom levels.
 * The collision grid remains data only and never enters the color composite. */
export function drawCityGround(
  scene: Phaser.Scene,
  texture: string,
  layers: Layers,
) {
  const source = scene.textures
    .get(texture)
    .getSourceImage() as HTMLImageElement;
  const fields = [
    layers.ground,
    layers.terrain,
    layers.structures,
    layers.foreground,
  ];
  const rows = layers.ground.length,
    cols = layers.ground[0].length;
  const tiles = 32,
    cell = 16,
    columns = source.width / cell;
  const keys: string[] = [];
  const textures = scene.textures;
  const dispose = () => {
    for (const key of keys) if (textures.exists(key)) textures.remove(key);
  };
  onSceneEnd(scene, dispose);
  for (let y = 0; y < rows; y += tiles) {
    for (let x = 0; x < cols; x += tiles) {
      const w = Math.min(tiles, cols - x),
        h = Math.min(tiles, rows - y);
      const key = texture + "-ground-" + x + "-" + y;
      const tile = textures.createCanvas(key, w * cell, h * cell);
      if (!tile) throw new Error("Unable to cache " + key);
      keys.push(key);
      const ctx = tile.context;
      ctx.imageSmoothingEnabled = false;
      for (const grid of fields) {
        for (let j = 0; j < h; j++)
          for (let i = 0; i < w; i++) {
            const id = grid[y + j][x + i];
            if (id < 0) continue;
            ctx.drawImage(
              source,
              (id % columns) * cell,
              Math.floor(id / columns) * cell,
              cell,
              cell,
              i * cell,
              j * cell,
              cell,
              cell,
            );
          }
      }
      tile.refresh();
      scene.add
        .image(x * cell * 2, y * cell * 2, key)
        .setOrigin(0)
        .setScale(2)
        .setDepth(-10000);
    }
  }
}
