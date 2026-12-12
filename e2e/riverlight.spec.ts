import { expect, test } from "@playwright/test";
import { effectBudget } from "../src/game/presentation/vfx";

test("150 targets keep the live sprite budget at all three speeds and graphics presets", async ({
  page,
}, info) => {
  test.skip(!process.env.NOWRIFT_E2E, "Uses the practice stress fixture.");
  test.setTimeout(90000);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/");
  await page
    .getByRole("button", { name: "Practice & legacy tools", exact: true })
    .click();
  await page
    .getByRole("button", { name: /Fire Orb/ })
    .first()
    .click();
  await page.getByRole("button", { name: /START NEW RUN/ }).click();
  await expect(page.locator(".game-state")).toContainText("LIVE RUN");
  await page.evaluate(() => {
    const test = window.__NOWRIFT_TEST__!;
    test.scenario("stress");
    const g = test.state();
    g.obstacles = [];
    g.weapon.delay = 0.13;
    g.weapon.cooldown = 0;
    g.weapon.projectiles = 5;
    for (const e of g.enemies) {
      e.attack = e.contact = 999;
      e.speed = 0;
      e.hp = e.maxHp = 1e7;
    }
  });
  const samples = [];
  for (const quality of ["medium", "high", "low", "reduced"] as const) {
    const reducedEffects = quality === "reduced";
    const preset = reducedEffects ? "low" : quality;
    await page.getByRole("button", { name: "Settings", exact: true }).click();
    await page
      .getByLabel("Graphics quality", { exact: true })
      .selectOption(preset);
    await page
      .getByLabel("Reduced effects", { exact: true })
      .setChecked(reducedEffects);
    await page.getByRole("button", { name: "DONE", exact: true }).click();
    const cap = effectBudget({ quality: preset, reducedEffects, particles: 1 });
    for (const speed of [1, 2, 4]) {
      await page
        .getByRole("button", {
          name: "Combat speed " + speed + "x",
          exact: true,
        })
        .click();
      await expect
        .poll(() =>
          page.evaluate(() => window.__NOWRIFT_TEST__!.state().battleSpeed),
        )
        .toBe(speed);
      const sample = await page.evaluate(async () => {
        const game = window.__NOWRIFT_TEST__!,
          start = performance.now();
        let peak = 0,
          sprites = 0,
          invalid = 0;
        do {
          await new Promise(requestAnimationFrame);
          const fx = game.vfx!();
          peak = Math.max(peak, fx.active);
          sprites = Math.max(sprites, fx.spriteCount);
          if (
            fx.spriteCount > fx.active ||
            fx.frames.some((f) => !Number.isInteger(f) || f < 0 || f >= 16)
          )
            invalid++;
        } while (performance.now() - start < 650);
        return { peak, sprites, invalid, targets: game.state().enemies.length };
      });
      expect(sample.peak).toBeLessThanOrEqual(cap);
      expect(sample.sprites).toBeGreaterThan(0);
      expect(sample.invalid).toBe(0);
      expect(sample.targets).toBe(150);
      samples.push({ quality, speed, cap, ...sample });
    }
  }
  await info.attach("effect-peaks.json", {
    body: JSON.stringify(samples, null, 2),
    contentType: "application/json",
  });
  console.log("Riverlight effect peaks", JSON.stringify(samples));
  expect(errors).toEqual([]);
});
