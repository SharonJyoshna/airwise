/** Rendering layer: textContent only, so model output can never inject HTML. */
import { buildActions } from "./actions.js";
import { currentScore, scoreMessage, baseScore } from "./score.js";

const $ = (id) => document.getElementById(id);

function make(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function actionCard(action, onToggle) {
  const card = make("button", "item");
  card.type = "button";
  card.setAttribute("aria-pressed", "false");
  const text = make("span");
  text.append(make("span", "item-title", action.title));
  if (action.effect) text.append(make("span", "item-effect", action.effect));
  text.append(make("span", `tag ${action.cls}`, action.tag));
  card.append(make("span", "box"), text);
  card.addEventListener("click", () => {
    const on = card.getAttribute("aria-pressed") !== "true";
    card.setAttribute("aria-pressed", String(on));
    onToggle(action, on);
  });
  return card;
}

export function renderPlan(plan) {
  $("result").dataset.band = plan.band;
  $("place").textContent = `${plan.place} right now`;
  $("aqi").textContent = plan.aqi;
  $("band").textContent = `AQI: ${plan.band}`;
  $("summary").textContent = plan.summary;

  const done = new Set();
  const actions = buildActions(plan);
  const refresh = () => {
    const saved = [...done].reduce((sum, a) => sum + a.weight, 0);
    const score = currentScore(plan.aqi, saved);
    $("score").textContent = score;
    $("bar").style.width = `${score}%`;
    $("scoreMsg").textContent = scoreMessage(done.size, baseScore(plan.aqi) - score);
  };
  $("actions").replaceChildren(
    ...actions.map((a) => actionCard(a, (action, on) => {
      on ? done.add(action) : done.delete(action);
      refresh();
    })),
  );
  $("plan").hidden = false;
  refresh();
  $("result").focus();
}
