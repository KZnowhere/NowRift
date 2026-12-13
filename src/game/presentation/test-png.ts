import { expect } from "vitest";
import { inflateSync } from "node:zlib";
import { readFileSync } from "node:fs";

export function rgba(path: string) {
  const png = readFileSync(path),
    width = png.readUInt32BE(16),
    height = png.readUInt32BE(20),
    chunks: Buffer[] = [];
  expect([png[24], png[25]]).toEqual([8, 6]);
  for (let off = 8; off < png.length; ) {
    const size = png.readUInt32BE(off);
    if (png.toString("ascii", off + 4, off + 8) === "IDAT")
      chunks.push(png.subarray(off + 8, off + 8 + size));
    off += size + 12;
  }
  const raw = inflateSync(Buffer.concat(chunks)),
    stride = width * 4,
    data = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++)
    for (let x = 0; x < stride; x++) {
      const filter = raw[y * (stride + 1)],
        a = x >= 4 ? data[y * stride + x - 4] : 0,
        b = y ? data[(y - 1) * stride + x] : 0,
        c = x >= 4 && y ? data[(y - 1) * stride + x - 4] : 0;
      const p = a + b - c,
        pa = Math.abs(p - a),
        pb = Math.abs(p - b),
        pc = Math.abs(p - c);
      const predictor = [
        0,
        a,
        b,
        Math.floor((a + b) / 2),
        pa <= pb && pa <= pc ? a : pb <= pc ? b : c,
      ][filter];
      if (predictor === undefined) throw new Error("Unsupported PNG filter");
      data[y * stride + x] = (raw[y * (stride + 1) + x + 1] + predictor) & 255;
    }
  return { width, height, data };
}
export function cell(
  image: ReturnType<typeof rgba>,
  x: number,
  y: number,
  size: number,
) {
  const out = Buffer.alloc(size * size * 4);
  for (let row = 0; row < size; row++)
    image.data.copy(
      out,
      row * size * 4,
      ((y + row) * image.width + x) * 4,
      ((y + row) * image.width + x + size) * 4,
    );
  return out;
}
