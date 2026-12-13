import { test, expect } from "vitest";
import { enemyPose } from "./enemy-pose";
import { ASSETS, assetAnimationFrame } from "./assets";
test("every species resolves anticipation, recoil and collapse on the ten-frame strip", () => {
  const all = ASSETS.filter(
    (a) => a.category === "enemy" || a.category === "boss",
  );
  expect(all).toHaveLength(30);
  for (const a of all) {
    expect(a.frameCount).toBe(10);
    expect(
      ["windup", "attack", "hit", "death"].map((p) =>
        assetAnimationFrame(a.key, p, 0),
      ),
    ).toEqual([9, 4, 5, 6]);
    expect(assetAnimationFrame(a.key, "death", 210)).toBe(7);
  }
});
test.each([1, 2, 4])(
  "boss countdown visits both warning poses at 30Hz and %ix",
  (speed) => {
    const e = { kind: "boss" as const, speed: 14, contact: 0, hit: 0.1 };
    const poses = new Set<string>();
    for (let n = 0; n < 30 / speed; n++)
      poses.add(enemyPose({ ...e, attack: 1 - (n * speed) / 30 }, true));
    expect(poses).toEqual(new Set(["hit", "windup", "attack"]));
    expect(enemyPose({ ...e, charge: { delay: 0.45 } }, true)).toBe("windup");
  },
);
