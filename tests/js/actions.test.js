import assert from "node:assert/strict";
import { test } from "node:test";
import { buildActions, findEffect } from "../../static/js/actions.js";

const plan = {
  daily_routine: ["Wear an N95 mask outdoors"],
  indoor_hacks: ["Run a HEPA purifier overnight"],
  sustainable_alternatives: ["Take the metro to work"],
  impact: [{ choice: "Wear an N95 mask", effect: "Filters fine particles." }],
};

test("findEffect matches by shared words", () => {
  assert.equal(findEffect("Wear an N95 mask outdoors", plan.impact), "Filters fine particles.");
});

test("findEffect returns empty string when nothing matches", () => {
  assert.equal(findEffect("Take the metro to work", plan.impact), "");
});

test("buildActions flattens all three groups with weights and tags", () => {
  const actions = buildActions(plan);
  assert.equal(actions.length, 3);
  assert.deepEqual(actions.map((a) => a.tag), ["Health", "Indoor air", "Low emission"]);
  assert.ok(actions.every((a) => a.weight > 0));
});

test("buildActions tolerates missing sections", () => {
  assert.deepEqual(buildActions({}), []);
});
