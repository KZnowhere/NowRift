/** Native art indices. Never substitute these for collision or campaign material IDs. */
function variant(x: number, y: number, seed: number) {
  let h = Math.imul(x + seed, 0x45d9f3b) ^ Math.imul(y + 73, 0x1b873593);
  h = Math.imul(h ^ (h >>> 16), 0x45d9f3b);
  return (h ^ (h >>> 16)) & 3;
}
function edges(
  data: number[][],
  x: number,
  y: number,
  test: (n: number) => boolean,
) {
  return (
    (test(data[y - 1]?.[x]) ? 1 : 0) |
    (test(data[y]?.[x + 1]) ? 2 : 0) |
    (test(data[y + 1]?.[x]) ? 4 : 0) |
    (test(data[y]?.[x - 1]) ? 8 : 0)
  );
}
export function combatTiles(data: number[][], seed: number) {
  return data.map((row, y) =>
    row.map((material, x) => {
      const mask =
        material === 0
          ? 0
          : edges(data, x, y, (n) => n !== undefined && n !== material);
      return 20 * material + (mask ? 4 + mask : variant(x, y, seed));
    }),
  );
}
type Terrain = {
  ground: number[][];
  terrain: number[][];
  structures: number[][];
};
export function cityTiles<T extends Terrain>(data: T) {
  const material = data.ground.map((row, y) =>
    row.map((v, x) => {
      const overlay = data.terrain[y][x];
      return Math.floor((overlay >= 32 && overlay < 36 ? overlay : v) / 4);
    }),
  );
  const verge = (n: number) => n === 0 || n === 4 || n === 11 || n === 6;
  const structures = material.map((row, y) =>
    row.map((m, x) => {
      if (verge(m) || m === 5) return -1;
      const water = m === 8;
      const mask = edges(material, x, y, (n) =>
        water ? n !== undefined && n !== 8 && n !== 5 : verge(n),
      );
      if (mask) return (water ? 80 : 96) + mask;
      const kerb = water ? 0 : edges(material, x, y, (n) => n === 8);
      return kerb ? 112 + kerb : -1;
    }),
  );
  const ground = data.ground.map((row, y) =>
    row.map((v, x) => v - (v % 4) + variant(x, y, 135)),
  );
  return { ...data, ground, structures };
}

/** Sparse stable cell occupancy, independent of camera, clock and graphics setting. */
export function groundCover(data: Terrain) {
  const rows: { x: number; y: number; kind: number; phase: number }[][] = [];
  for (let y = 0; y < data.ground.length; y++) {
    const row: (typeof rows)[number] = [];
    rows.push(row);
    for (let x = 0; x < data.ground[y].length; x++) {
      const n =
        data.terrain[y][x] >= 32 ? data.terrain[y][x] : data.ground[y][x];
      const mat = n >> 2,
        hash = variant(x, y, 13) * 4 + variant(y, x, 17);
      if (
        (mat === 8 && hash < 3) ||
        ((mat === 0 || mat === 4 || mat === 6 || mat === 11) &&
          hash < (mat === 4 || mat === 11 ? 4 : 2))
      ) {
        row.push({
          x: x * 32 + 16,
          y: y * 32 + 30,
          kind:
            mat === 8
              ? 7
              : mat === 6
                ? 0
                : mat === 11
                  ? 1
                  : variant(y, x, 71) + (variant(x, y, 23) === 0 ? 3 : 0),
          phase: variant(x, y, 37),
        });
      }
    }
  }
  return rows;
}

type Point = { x: number; y: number };
/** An approaching boss can be wider than the tree trunk. Fade the entire
 * crown as soon as it covers the centre or either shoulder. */
export function hidesActor(
  tree: Point & { displayWidth: number; displayHeight: number },
  player: Point,
  boss?: Point,
) {
  const half = tree.displayWidth * 0.48;
  return (
    (tree.y > player.y &&
      tree.y - player.y < tree.displayHeight &&
      Math.abs(tree.x - player.x) < half) ||
    (!!boss &&
      tree.y > boss.y &&
      tree.y - boss.y < tree.displayHeight + 38 &&
      Math.abs(tree.x - boss.x) < half + 40)
  );
}
