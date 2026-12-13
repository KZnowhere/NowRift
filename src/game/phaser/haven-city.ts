import { cityTiles, groundCover } from "../presentation/terrain";
import Phaser from "phaser";
import atlas from "../../../public/assets/haven/city-atlas.json";
import mapData from "../../../public/assets/haven/city-map.json";
import {
  CITY,
  cityLighting,
  districtAt,
  npcPosition,
  type Point,
  type CityMilestones,
} from "../world/city";
import { validPosition } from "../world/content";
import type { Preferences } from "../../state/settings";
import { drawCityGround } from "./city-ground";
import { regionalCity, type CityLayout } from "../world/regional-city";
import { regionalTerrain } from "../world/regional-terrain";
import type { RegionId } from "../world/regions";
import type { QuestGiverStates } from "../quests/presentation";

const sockets: Record<string, number[][]> = atlas.sockets;

/** World presentation only. Economy, collisions, rewards and session ownership stay authoritative elsewhere. */
export class HavenCity {
  readonly labels: { id: string; text: Phaser.GameObjects.Text }[] = [];
  readonly sprites: Phaser.GameObjects.Image[] = [];
  readonly landmarks = new Map<string, Phaser.GameObjects.Image>();
  private questMarkers = new Map<string, Phaser.GameObjects.Image>();
  private questStates: QuestGiverStates = {};
  private readonly tileLayers: number;
  private readonly cover: ReturnType<typeof groundCover>;
  private readonly plants: Phaser.GameObjects.Image[] = [];
  private trees: { image: Phaser.GameObjects.Image; variant: number }[] = [];
  private residents: {
    image: Phaser.GameObjects.Image;
    data: (typeof CITY.npcs)[number];
  }[] = [];
  private loops: { image: Phaser.GameObjects.Image; kind: number }[] = [];
  private sceneryLoops: { image: Phaser.GameObjects.Image; frames: number }[] =
    [];
  private seals: Phaser.GameObjects.Image[] = [];
  private blooms: Phaser.GameObjects.Image[] = [];
  private motes: Phaser.GameObjects.Graphics;
  private dark: Phaser.GameObjects.Graphics;
  private readonly sources: { x: number; y: number; frame: number }[] = [];
  private readonly lights: Phaser.GameObjects.Image[] = [];
  private renderFrames = 0;
  private lastCull = 0;
  private culledView = { x: -1e9, y: -1e9, width: 0, height: 0 };
  private lastPaint = 0;
  private lastClock = 0;
  private guardians = 0;
  private questClaimed = false;
  private extractions = 0;
  private cameraTime: number | null = null;
  private lighting = cityLighting(Date.now());
  private visibleMotes = 0;
  private frames = 0;
  private dayBanner: Phaser.GameObjects.Image;
  private layout: CityLayout;
  constructor(
    private scene: Phaser.Scene,
    private region: RegionId = "central",
  ) {
    this.layout = regionalCity(region);
    // Native 12 × 18 original pixel glyphs, shared by every giver. No font blur.
    for (const [kind, rows] of Object.entries({
      available: [
        "0011100",
        "0011100",
        "0011100",
        "0011100",
        "0011100",
        "0000000",
        "0011100",
      ],
      ready: [
        "0111110",
        "1100011",
        "0000011",
        "0001110",
        "0011000",
        "0000000",
        "0011000",
      ],
      active: [
        "0000000",
        "0000000",
        "0000000",
        "1101101",
        "1101101",
        "0000000",
        "0000000",
      ],
    })) {
      const key = "quest-marker-" + kind;
      if (scene.textures.exists(key)) continue;
      const texture = scene.textures.createCanvas(key, 12, 18)!;
      const ctx = texture.context;
      ctx.fillStyle = "#172a2d";
      ctx.fillRect(0, 0, 12, 18);
      ctx.fillStyle =
        kind === "ready"
          ? "#9ee2cf"
          : kind === "active"
            ? "#a0aea0"
            : "#ffe095";
      rows.forEach((row, y) =>
        [...row].forEach((v, x) => {
          if (v === "1") ctx.fillRect(x + 2, y * 2 + 2, 1, 2);
        }),
      );
      texture.refresh();
    }
    const layers =
      region === "central"
        ? mapData.layers
        : regionalTerrain(this.layout, region).layers;
    const display = cityTiles(layers);
    this.cover = groundCover(display);
    this.tileLayers = Object.keys(display).length;
    drawCityGround(scene, this.texture("city-tiles"), display);
    const masonry = scene.add.graphics().setDepth(-9950);
    for (const wall of this.layout.boundaries)
      masonry
        .fillStyle(0x596e67)
        .fillRect(wall.x, wall.y, wall.w, wall.h)
        .lineStyle(4, 0xb5b99a)
        .lineBetween(wall.x, wall.y, wall.x + wall.w, wall.y);
    for (const rail of this.layout.rails) {
      masonry
        .fillStyle(0x69533d)
        .fillRect(rail.x, rail.y, rail.w, rail.h)
        .lineStyle(2, 0xc5aa76)
        .lineBetween(rail.x, rail.y, rail.x + rail.w, rail.y + rail.h);
      const length = Math.max(rail.w, rail.h);
      for (let i = 0; i < length; i += 24)
        masonry
          .fillStyle(0xa28b60)
          .fillRect(
            rail.x + (rail.w > rail.h ? i : 0),
            rail.y + (rail.h > rail.w ? i : 0) - 12,
            8,
            22,
          );
    }
    for (const bridge of this.layout.bridges) {
      masonry.lineStyle(4, 0xc4aa7d);
      if (bridge.h > bridge.w)
        masonry
          .lineBetween(bridge.x, bridge.y, bridge.x, bridge.y + bridge.h)
          .lineBetween(
            bridge.x + bridge.w,
            bridge.y,
            bridge.x + bridge.w,
            bridge.y + bridge.h,
          );
      else
        masonry
          .lineBetween(bridge.x, bridge.y, bridge.x + bridge.w, bridge.y)
          .lineBetween(
            bridge.x,
            bridge.y + bridge.h,
            bridge.x + bridge.w,
            bridge.y + bridge.h,
          );
    }
    for (const arcade of this.layout.arcades)
      this.image(arcade.x, arcade.y, "haven-" + arcade.art);
    for (const structure of this.layout.structures)
      this.image(structure.x, structure.y, "haven-" + structure.art);
    for (const landmark of this.layout.landmarks) {
      const image = this.image(landmark.x, landmark.y, "haven-" + landmark.art);
      if (landmark.kind === "npc") image.setScale(1.6);
      this.landmarks.set(landmark.id, image);
      if (landmark.kind !== "treasure")
        this.labels.push({
          id: landmark.id,
          text: scene.add
            .text(landmark.entrance.x, landmark.entrance.y + 17, "", {
              fontFamily: "monospace",
              fontSize: "10px",
              color: "#e1d7b3",
              backgroundColor: "#1a2a26cc",
              padding: { x: 5, y: 4 },
            })
            .setOrigin(0.5, 0)
            .setDepth(landmark.y + 2),
        });
    }
    for (const prop of this.layout.props) {
      const tree = !prop.art && prop.frame >= 56;
      const variant =
        tree &&
        this.scene.textures.exists("region-" + this.region + "-city-trees") &&
        (Math.floor(prop.x / 32) + Math.floor(prop.y / 32)) % 5 === 0
          ? 3
          : prop.frame - 56;
      const image = this.image(
        prop.x,
        prop.y,
        "haven-" + (prop.art ?? (tree ? "city-trees" : "city-props")),
        tree ? variant * 4 : prop.frame,
      );
      if (tree) this.trees.push({ image, variant });
      if (prop.light) {
        const pole = prop.frame === 1 || prop.frame === 35;
        this.sources.push({
          x: prop.x + (pole ? 16 : 0),
          y: prop.y - (pole ? 64 : 43),
          frame: prop.light === "rift" ? 3 : prop.light === "fire" ? 2 : 0,
        });
      }
      if (prop.ground) image.setDepth(-9940);
      if (prop.animate) this.sceneryLoops.push({ image, frames: prop.animate });
    }
    const forge = this.layout.landmarks.find((l) => l.kind === "blacksmith");
    for (const effect of this.layout.effects) {
      // Attach the ember and smoke loops to the kiln and chimney in the new art.
      const facade = forge && this.landmarks.get(forge.id);
      const anchor =
        forge && facade && Math.abs(effect.x - forge.x) < 160 && effect.kind < 2
          ? effect.kind === 0
            ? { x: forge.x + facade.width / 2, y: forge.y - 28, scale: 1 }
            : {
                x: forge.x - facade.width + 52,
                y: forge.y - facade.height * 2 + 22,
                scale: 2,
              }
          : effect;
      const image = this.image(
        anchor.x,
        anchor.y,
        "haven-city-fx",
        effect.kind * 8,
      )
        .setScale(anchor.scale)
        .setDepth(effect.depth);
      this.loops.push({ image, kind: effect.kind });
    }
    for (const npc of this.layout.npcs) {
      const image = this.image(
        npc.home.x,
        npc.home.y,
        "haven-city-residents",
        npc.variant * 16,
      )
        .setOrigin(0.5, 0.75)
        .setScale(1.6);
      this.residents.push({ image, data: npc });
    }
    for (const point of this.layout.guardianSeals)
      this.seals.push(
        this.image(point.x, point.y, "haven-city-props", 33).setVisible(false),
      );
    for (const point of this.layout.gardenBlooms)
      this.blooms.push(
        this.image(point.x, point.y, "haven-city-props", 30).setVisible(false),
      );
    this.dayBanner = this.image(
      this.layout.questBanner.x,
      this.layout.questBanner.y,
      "haven-city-props",
      44,
    ).setVisible(false);
    this.motes = scene.add.graphics().setDepth(60000);
    this.dark = scene.add.graphics().setDepth(1e7);
  }
  private texture(art: string) {
    const key = `region-${this.region}-${art}`;
    return this.scene.textures.exists(key) ? key : `haven-${art}`;
  }
  private image(x: number, y: number, key: string, frame = 0) {
    const image = this.scene.add
      .image(
        x,
        y,
        key.startsWith("haven-") ? this.texture(key.slice(6)) : key,
        frame,
      )
      .setOrigin(0.5, 1)
      .setScale(2)
      .setDepth(y);
    // Light attachment points come from the same production pass as the facade.
    for (const [frame, dx, dy] of sockets[image.texture.key] ?? [])
      this.sources.push({ frame, x: x + dx * 2, y: y + dy * 2 });
    this.sprites.push(image);
    return image;
  }
  setMilestones(milestones: CityMilestones) {
    this.guardians = milestones.guardians;
    this.questClaimed = milestones.questClaimed;
    this.extractions = milestones.extractions;
    this.dayBanner.setVisible(milestones.questClaimed);
    this.landmarks
      .get("cache")
      ?.setTint(milestones.cacheClaimed ? 0x829485 : 0xffffff);
  }
  setQuestStates(states: QuestGiverStates) {
    this.questStates = states;
    for (const [id, state] of Object.entries(states)) {
      const landmark = this.layout.landmarks.find((l) => l.id === id);
      if (!landmark) continue;
      let image = this.questMarkers.get(id);
      if (!image) {
        image = this.scene.add
          .image(
            landmark.entrance.x,
            landmark.entrance.y - 62,
            "quest-marker-available",
          )
          .setScale(2)
          .setDepth(landmark.y + 4);
        this.questMarkers.set(id, image);
      }
      image.setVisible(state !== "none");
      if (state !== "none") image.setTexture("quest-marker-" + state);
    }
  }
  setTime(phase: number) {
    if (!Number.isFinite(phase) || phase < 0 || phase >= 1)
      throw new Error("Invalid city clock");
    this.cameraTime = phase * 1_200_000;
  }
  navigation(position: Point) {
    return {
      district: districtAt(position, this.layout.districts).id,
      night: this.lighting.night,
      npcs: this.residents.map(({ data, image }) => ({
        id: data.id,
        name: data.name,
        x: image.x,
        y: image.y,
      })),
    };
  }
  describe(position: Point) {
    return {
      district: districtAt(position, this.layout.districts).id,
      lighting: { ...this.lighting },
      tileLayers: this.tileLayers,
      sprites: this.sprites.length + this.plants.length,
      questMarkers: [...this.questMarkers].map(([id, image]) => ({
        id,
        state: this.questStates[id],
        visible: image.visible,
        texture: image.texture.key,
      })),
      visibleSprites:
        this.sprites.filter((s) => s.visible).length +
        this.plants.filter((s) => s.visible).length,
      motes: this.visibleMotes,
      moteLimit: 72,
      guardians: this.guardians,
      extractions: this.extractions,
      frames: this.frames,
      renderFrames: this.renderFrames,
      lights: this.lights.filter((l) => l.visible).length,
      effects: this.loops.map(({ image, kind }) => ({
        kind,
        frame: Number(image.frame.name),
        depth: image.depth,
        visible: image.visible,
      })),
      fps: this.scene.game.loop.actualFps,
      textureBytes: this.scene.textures
        .getTextureKeys()
        .reduce((bytes, key) => {
          const image = this.scene.textures.get(key).getSourceImage() as {
            width?: number;
            height?: number;
          };
          return bytes + (image.width ?? 0) * (image.height ?? 0) * 4;
        }, 0),
      camera: {
        x: this.scene.cameras.main.worldView.x,
        y: this.scene.cameras.main.worldView.y,
        width: this.scene.cameras.main.worldView.width,
        height: this.scene.cameras.main.worldView.height,
      },
      residents: this.residents.map(({ data, image }) => ({
        id: data.id,
        x: image.x,
        y: image.y,
        frame: Number(image.frame.name),
        visible: image.visible,
      })),
    };
  }
  update(time: number, position: Point, prefs: Preferences) {
    this.renderFrames++;
    const clock = this.cameraTime ?? Date.now(),
      view = this.scene.cameras.main.worldView;
    if (time - this.lastClock > 100) {
      this.lastClock = time;
      this.frames++;
      this.lighting = cityLighting(clock);
      for (const [id, image] of this.questMarkers)
        image.setVisible(
          this.questStates[id] !== "none" && view.contains(image.x, image.y),
        );
      const still = prefs.reducedEffects || prefs.quality === "low";
      const phase = still ? 0 : Math.floor(time / 390);
      for (const { image, variant } of this.trees) {
        if (!image.visible) continue;
        image.setFrame(
          variant * 4 + (still ? 0 : (phase + Math.floor(image.x / 32)) % 4),
        );
        image.setAlpha(
          image.y > position.y &&
            image.y - position.y < image.displayHeight &&
            Math.abs(image.x - position.x) < image.displayWidth * 0.46
            ? 0.32
            : 1,
        );
      }
      let slot = 0;
      const limit =
        prefs.quality === "low" ? 20 : prefs.quality === "medium" ? 54 : 84;
      const texture = this.texture("understory");
      for (
        let row = Math.max(0, Math.floor(view.top / 32) - 1);
        row < Math.min(this.cover.length, Math.ceil(view.bottom / 32) + 2) &&
        slot < limit;
        row++
      ) {
        for (const plant of this.cover[row]) {
          if (plant.x < view.left - 32 || plant.x > view.right + 32) continue;
          const image = (this.plants[slot] ??= this.scene.add
            .image(0, 0, texture)
            .setOrigin(0.5, 1)
            .setDepth(-9955));
          image
            .setVisible(true)
            .setPosition(plant.x, plant.y)
            .setFrame(plant.kind * 4 + (still ? 0 : (phase + plant.phase) % 4));
          if (++slot === limit) break;
        }
      }
      for (; slot < this.plants.length; slot++)
        this.plants[slot].setVisible(false);
      for (const { image, kind } of this.loops)
        if (image.visible)
          image.setFrame(
            kind * 8 +
              (prefs.reducedEffects
                ? 0
                : Math.floor(time / (kind === 0 ? 110 : 170)) % 8),
          );
      for (const { image, frames } of this.sceneryLoops)
        if (image.visible)
          image.setFrame(still ? 0 : Math.floor(time / 140) % frames);
      for (const { image, data } of this.residents) {
        const pose = npcPosition(data, prefs.reducedEffects ? 300_000 : clock);
        if (validPosition(pose, this.region))
          image
            .setPosition(Math.round(pose.x), Math.round(pose.y))
            .setDepth(pose.y);
        const facing = ["down", "right", "up", "left"].indexOf(pose.facing),
          frame =
            pose.moving && !prefs.reducedEffects
              ? 1 + (Math.floor(time / 160) % 3)
              : 0;
        image.setFrame(data.variant * 16 + facing * 4 + frame);
      }
      for (let i = 0; i < 4; i++) {
        this.seals[i].setVisible(i < this.guardians);
        this.blooms[i].setVisible(i < this.extractions);
      }
      this.landmarks
        .get("mara")
        ?.setFrame(prefs.reducedEffects ? 0 : Math.floor(time / 180) % 4);
    }
    const jumped =
      Math.abs(view.x - this.culledView.x) > 96 ||
      Math.abs(view.y - this.culledView.y) > 96 ||
      view.width !== this.culledView.width ||
      view.height !== this.culledView.height;
    if ((jumped || time - this.lastCull > 220) && view.width) {
      this.lastCull = time;
      this.culledView = {
        x: view.x,
        y: view.y,
        width: view.width,
        height: view.height,
      };
      for (const sprite of this.sprites) {
        const conditional = this.seals.includes(sprite)
          ? this.seals.indexOf(sprite) < this.guardians
          : this.blooms.includes(sprite)
            ? this.blooms.indexOf(sprite) < this.extractions
            : sprite === this.dayBanner
              ? this.questClaimed
              : true;
        sprite.setVisible(
          conditional &&
            sprite.x + sprite.displayWidth / 2 > view.left - 64 &&
            sprite.x - sprite.displayWidth / 2 < view.right + 64 &&
            sprite.y > view.top - 64 &&
            sprite.y - sprite.displayHeight < view.bottom + 64,
        );
      }
      for (const label of this.labels)
        label.text.setVisible(
          label.text.x > view.left - 130 &&
            label.text.x < view.right + 130 &&
            label.text.y > view.top - 40 &&
            label.text.y < view.bottom + 40 &&
            Math.hypot(label.text.x - position.x, label.text.y - position.y) <
              360,
        );
    }
    if (!jumped && time - this.lastPaint < (prefs.quality === "low" ? 200 : 90))
      return;
    this.lastPaint = time;
    const { daylight, darkness } = this.lighting;
    const dusk = 4 * daylight * (1 - daylight);
    this.dark.clear();
    if (darkness > 0.005)
      this.dark
        .fillStyle(0x151f41, darkness * 0.92)
        .fillRect(
          view.x - 96,
          view.y - 96,
          view.width + 192,
          view.height + 192,
        );
    if (dusk > 0.05)
      this.dark
        .fillStyle(0xff9750, 0.09 * dusk)
        .fillRect(
          view.x - 96,
          view.y - 96,
          view.width + 192,
          view.height + 192,
        );
    const low = prefs.quality === "low",
      capLights = low ? 8 : prefs.quality === "medium" ? 22 : 38;
    let slot = 0;
    for (const { x, y, frame } of this.sources) {
      if (
        x < view.left - 64 ||
        x > view.right + 64 ||
        y < view.top - 64 ||
        y > view.bottom + 64
      )
        continue;
      const emission =
        frame === 1
          ? 0.72 * (1 - daylight)
          : (frame === 0 ? 0.75 : 1) * (1 - daylight * 0.73);
      if (emission < 0.05 || (low && frame === 0)) continue;
      const flicker =
        low || prefs.reducedEffects || frame === 1
          ? 1
          : 0.9 + 0.1 * Math.sin(Math.floor(time / 130) * 1.7 + x + 2 * y);
      const image = (this.lights[slot] ??= this.scene.add
        .image(0, 0, "haven-city-lights")
        .setDepth(1e7 + 1));
      image
        .setVisible(true)
        .setFrame(frame)
        .setScale(frame === 0 ? 1 : frame === 1 ? 1.5 : 2)
        .setPosition(x, y)
        .setAlpha(emission * flicker * (0.56 + 0.44 * prefs.glow));
      if (++slot === capLights) break;
    }
    for (; slot < this.lights.length; slot++)
      this.lights[slot].setVisible(false);
    this.motes.clear();
    this.visibleMotes = 0;
    if (prefs.reducedEffects) return;
    const cap = Math.round(
      (low ? 18 : prefs.quality === "medium" ? 56 : 72) * prefs.particles,
    );
    for (let i = 0; i < cap; i++) {
      const d = this.layout.districts[i % this.layout.districts.length],
        x = Math.round(
          d.center.x +
            Math.sin(i * 31.7) * 150 +
            Math.sin(time / 2600 + i) * 12,
        ),
        y = Math.round(
          d.center.y -
            ((i * 39 + time * (d.id === "emberforge" ? 0.035 : 0.009)) % 190),
        );
      if (x < view.left || x > view.right || y < view.top || y > view.bottom)
        continue;
      const color =
        d.id === "emberforge"
          ? 0xeeb872
          : d.id === "garden"
            ? 0xc4acd3
            : d.id === "gate"
              ? 0x9bdacd
              : 0xbcc898;
      if (d.id === "garden" || d.id === "grove") {
        this.motes
          .fillStyle(this.region === "northeast" ? 0xf4af45 : 0xffadab, 0.8)
          .fillRect(x, y, 4, 2)
          .fillRect(x + (i % 2 ? 3 : -1), y - 2, 2, 2);
      } else this.motes.fillStyle(color, 0.45).fillRect(x, y, 2 + (i % 2), 2);
      this.visibleMotes++;
    }
  }
}
