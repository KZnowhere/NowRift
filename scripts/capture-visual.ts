/** Run against a NEXT_PUBLIC_E2E=1 build, in a disposable browser context. */
import { chromium, expect, type Page } from "@playwright/test";
import { mkdirSync, writeFileSync } from "node:fs";
import { existsSync } from "node:fs";
import { cityStation, enterCity, placeCity } from "../e2e/helpers/city";
import { waitForHavenInput } from "../e2e/helpers/haven";
import { regionalCity } from "../src/game/world/regional-city";
import type { RegionId } from "../src/game/world/regions";

const dest = process.argv[2] || "work/review";
mkdirSync(dest, { recursive: true });
const samples: object[] = [];
async function shoot(page: Page, name: string, benchmark = false) {
  await page.waitForTimeout(550);
  await page.screenshot({
    path: dest + "/" + name + ".png",
    animations: "disabled",
  });
  console.log(name);
  if (!benchmark || !process.env.MEASURE) return;
  const metrics = await page.evaluate(async () => {
    const firstFrame =
      window.__NOWRIFT_HAVEN__?.city().renderFrames ??
      window.__NOWRIFT_TEST__?.metrics?.().frames ??
      0;
    const start = performance.now(),
      gaps: number[] = [];
    let last = start;
    do {
      const t = await new Promise<number>(requestAnimationFrame);
      if (last !== start) gaps.push(t - last);
      last = t;
    } while (last - start < 3000);
    const city = window.__NOWRIFT_HAVEN__?.city(),
      fx = window.__NOWRIFT_TEST__?.vfx?.();
    const finalFrame =
      city?.renderFrames ?? window.__NOWRIFT_TEST__?.metrics?.().frames ?? 0;
    return {
      sceneFps:
        Math.round(((finalFrame - firstFrame) * 10000) / (last - start)) / 10,
      lights: city?.lights,
      fps: Math.round((gaps.length * 10000) / (last - start)) / 10,
      p95: gaps.sort((a, b) => a - b)[Math.floor(gaps.length * 0.95)],
      sprites: city?.visibleSprites,
      textureBytes: city?.textureBytes,
      effects: fx?.active,
      enemies: window.__NOWRIFT_TEST__?.state().enemies.length,
    };
  });
  samples.push({ name, ...page.viewportSize(), ...metrics });
  writeFileSync(
    dest + "/samples.json",
    JSON.stringify(samples, null, 2) + "\n",
  );
}
async function main() {
  process.env.NOWRIFT_E2E = "1";
  const browser = await chromium.launch({
    executablePath:
      process.env.PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH ||
      (existsSync("/usr/bin/chromium") ? "/usr/bin/chromium" : undefined),
  });
  const desktop = { width: 1280, height: 900 },
    mobile = { width: 390, height: 844 };
  const errors: string[] = [];
  async function open() {
    const page = await browser.newPage({
      baseURL: process.env.GAME_URL || "http://127.0.0.1:3200",
      viewport: desktop,
      serviceWorkers: "block",
    });
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("response", (r) => {
      if (r.status() >= 400 && r.url().includes("/assets/"))
        errors.push(r.url());
    });
    return page;
  }
  try {
    if (!process.env.COMBAT_ONLY) {
      const page = await open();
      await enterCity(page, true);
      let origin: RegionId = "central";
      await shoot(page, "rift-heaven", true);
      for (const region of [
        "central",
        "north",
        "northeast",
        "south",
      ] as const) {
        if (region !== origin) {
          await placeCity(
            page,
            regionalCity(origin).landmarks.find((l) => l.kind === "portal")!
              .entrance,
          );
          await page.keyboard.press("m");
          await page
            .getByRole("button", { name: "Thailand world map", exact: true })
            .click();
          await page.locator('[data-region-marker="' + region + '"]').click();
          await page.locator('[data-region-travel="' + region + '"]').click();
          await expect(
            page.locator(
              '.regional-minimap [data-map-region="' + region + '"]',
            ),
          ).toBeVisible({ timeout: 20000 });
          await waitForHavenInput(page);
          origin = region;
        }
        await page.evaluate(() => window.__NOWRIFT_HAVEN__!.setCityTime(0.25));
        await placeCity(
          page,
          regionalCity(region).landmarks.find((l) => l.kind === "blacksmith")!
            .entrance,
        );
        await shoot(page, region, true);
        if (region === "south" || process.env.MEASURE) {
          await page.setViewportSize(mobile);
          await shoot(page, region + "-mobile", true);
          await page.setViewportSize(desktop);
        }
        if (region === "north") {
          await page.evaluate(() =>
            window.__NOWRIFT_HAVEN__!.setCityTime(0.75),
          );
          await shoot(page, "mountain-night");
        }
      }
      await page.close();
    }
    if (!process.env.CITY_ONLY) {
      const run = await open();
      await run.goto("/");
      await run
        .getByRole("button", { name: "Practice & legacy tools", exact: true })
        .click();
      await run
        .getByRole("button", { name: /Fire Orb/ })
        .first()
        .click();
      await run.getByRole("button", { name: /START NEW RUN/ }).click();
      await expect(run.locator(".game-state")).toContainText("LIVE RUN", {
        timeout: 15000,
      });
      await run.evaluate(() => {
        const t = window.__NOWRIFT_TEST__!;
        t.scenario("stress");
        const g = t.state();
        g.spawnCooldown = 999;
        g.player.invincible = 999;
        g.enemies.forEach((e, i) => {
          const a = i * 2.4,
            r = 100 + Math.sqrt(i) * 19;
          e.x = g.player.x + Math.cos(a) * r;
          e.y = g.player.y + Math.sin(a) * r;
          e.attack = e.contact = 999;
          e.speed = 0;
          e.hp = e.maxHp = 1e6;
        });
        g.weapon.delay = 0.15;
        g.weapon.projectiles = 5;
        g.weapon.cooldown = 0;
      });
      await shoot(run, "combat", true);
      await run.setViewportSize(mobile);
      await shoot(run, "combat-mobile", true);
      await run.setViewportSize(desktop);
      await run.waitForTimeout(700);
      await run.evaluate(() => {
        const t = window.__NOWRIFT_TEST__!;
        t.scenario("boss");
        const g = t.state(),
          boss = g.enemies.find((e) => e.kind === "boss")!;
        boss.x = g.player.x + 170;
        boss.y = g.player.y;
        boss.attack = 0;
        g.player.invincible = 999;
      });
      await run.waitForFunction(
        () => window.__NOWRIFT_TEST__!.state().hazards.length > 0,
      );
      await shoot(run, "guardian");
      await run.close();

      const trip = await open();
      await trip.goto("/");
      await trip
        .getByRole("button", { name: "Practice & legacy tools", exact: true })
        .click();
      await enterCity(trip);
      await cityStation(trip, "portal");
      await trip
        .getByRole("button", { name: "Confirm travel", exact: true })
        .click();
      await expect(trip.locator(".game-state")).toContainText("LIVE RUN", {
        timeout: 15000,
      });
      await expect(trip.locator(".rift-transition")).toHaveCount(0);
      await trip.keyboard.down("a");
      await trip.waitForTimeout(480);
      await trip.keyboard.up("a");
      await shoot(trip, "expedition");
      await trip.close();
    }
    if (errors.length) throw new Error(errors.join("\n"));
  } finally {
    await browser.close();
  }
}
main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
