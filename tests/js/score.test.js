import assert from "node:assert/strict";
import { test } from "node:test";
import { baseScore, currentScore, scoreMessage } from "../../static/js/score.js";

test("baseScore scales AQI and caps at 100", () => {
  assert.equal(baseScore(120), 40);
  assert.equal(baseScore(900), 100);
});

test("currentScore subtracts saved points but never goes below 8", () => {
  assert.equal(currentScore(120, 10), 30);
  assert.equal(currentScore(120, 500), 8);
});

test("scoreMessage handles none, one and many actions", () => {
  assert.match(scoreMessage(0, 0), /Nothing done yet/);
  assert.equal(scoreMessage(1, 12), "1 action done: exposure down 12 points.");
  assert.equal(scoreMessage(3, 25), "3 actions done: exposure down 25 points.");
});
