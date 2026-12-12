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
