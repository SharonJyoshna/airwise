import assert from "node:assert/strict";
import { test } from "node:test";
import { fetchAdvice } from "../../static/js/api.js";

const reply = (ok, body) => async () => ({ ok, json: async () => body });

test("returns the plan on success", async () => {
  const plan = await fetchAdvice({ city: "Delhi" }, reply(true, { aqi: 120 }));
  assert.equal(plan.aqi, 120);
});

test("surfaces the server's error message", async () => {
  await assert.rejects(fetchAdvice({ city: "x" }, reply(false, { error: "Enter a city name." })), /Enter a city name/);
});

test("falls back to a generic message", async () => {
  await assert.rejects(fetchAdvice({ city: "x" }, reply(false, {})), /Something went wrong/);
});

test("turns an aborted request into a friendly message", async () => {
  const aborted = async () => { throw Object.assign(new Error("aborted"), { name: "AbortError" }); };
  await assert.rejects(fetchAdvice({ city: "x" }, aborted), /took too long/);
});

test("sends JSON to the advice endpoint", async () => {
  let seen;
  await fetchAdvice({ city: "Delhi" }, async (url, options) => {
    seen = { url, options };
    return { ok: true, json: async () => ({}) };
  });
  assert.equal(seen.url, "/api/advice");
  assert.equal(JSON.parse(seen.options.body).city, "Delhi");
});
