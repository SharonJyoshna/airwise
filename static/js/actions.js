/** Turns the API plan into a flat list of tickable actions. */
import { WEIGHTS } from "./score.js";

const KINDS = {
  routine: { tag: "Health", cls: "tag-health" },
  indoor: { tag: "Indoor air", cls: "tag-indoor" },
  alternative: { tag: "Low emission", cls: "tag-green" },
};

const words = (s) => new Set(s.toLowerCase().replace(/[^a-z0-9 ]/g, "").split(" ").filter((w) => w.length > 3));

/** Find the impact explanation whose choice best matches this action title. */
export function findEffect(title, impact = []) {
  const mine = words(title);
  let best = { score: 0, effect: "" };
  impact.forEach((entry) => {
    const overlap = [...words(entry.choice || "")].filter((w) => mine.has(w)).length;
    if (overlap > best.score) best = { score: overlap, effect: entry.effect };
  });
  return best.score >= 2 ? best.effect : "";
}

export function buildActions(plan) {
  const groups = [
    ["routine", plan.daily_routine],
    ["indoor", plan.indoor_hacks],
    ["alternative", plan.sustainable_alternatives],
  ];
  return groups.flatMap(([kind, titles]) =>
    (titles || []).map((title) => ({
      title,
      effect: findEffect(title, plan.impact),
      weight: WEIGHTS[kind],
      ...KINDS[kind],
    })),
  );
}
