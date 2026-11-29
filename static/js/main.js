import { fetchAdvice } from "./api.js";
import { renderPlan } from "./render.js";

const form = document.getElementById("f");
const status = document.getElementById("status");
const submit = document.getElementById("submit");

function readProfile() {
  return {
    city: form.city.value,
    home: form.elements.home.value,
    fuel: form.elements.fuel.value,
    commute: form.elements.commute.value,
    groups: [...form.querySelectorAll("[name=g]:checked")].map((c) => c.value),
  };
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  submit.disabled = true;
  status.textContent = "Checking air quality and building your plan…";
  try {
    renderPlan(await fetchAdvice(readProfile()));
    status.textContent = "Plan ready.";
  } catch (error) {
    status.textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});

document.querySelectorAll("[data-city]").forEach((btn) => {
  btn.addEventListener("click", () => {
    form.city.value = btn.dataset.city;
    form.requestSubmit();
  });
});

// "Just me" can't be combined with other people in the household (children, older adults).
const box = (value) => form.querySelector(`[name=g][value=${value}]`);
const alone = box("alone");
const housemates = [box("children"), box("elderly")];
alone.addEventListener("change", () => {
  if (alone.checked) housemates.forEach((c) => { c.checked = false; });
});
housemates.forEach((c) => c.addEventListener("change", () => {
  if (c.checked) alone.checked = false;
}));
