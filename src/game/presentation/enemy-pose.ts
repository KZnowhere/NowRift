import type { EnemyKind } from "../content/forest";
type Actor = {
  kind: EnemyKind;
  speed: number;
  hit?: number;
  charge?: { delay: number };
  contact: number;
  attack?: number;
};

/** No attack is inferred from a looping sprite clock. At 4× a 600 ms boss tell
 * still gets 150 ms of wall time, and the hazard/corridor has its own renderer. */
export function enemyPose(e: Actor, campaign: boolean) {
  const threat =
    e.kind === "boss" ||
    e.kind === "caster" ||
    (campaign && e.kind === "elite");
  const until = e.charge?.delay ?? (threat ? e.attack : undefined);
  if (until !== undefined && until <= 0.6)
    return until > 0.22 ? "windup" : "attack";
  if ((e.hit ?? 0) > 0) return "hit";
  if (e.contact > 0.55 && e.contact <= 0.7) return "attack";
  return e.speed > 0 ? "walk" : "idle";
}
