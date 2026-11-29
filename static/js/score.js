/** Exposure-score maths: a simple, transparent estimate shown to the user. */
export const WEIGHTS = { routine: 12, indoor: 8, alternative: 5 };

export function baseScore(aqi) {
  return Math.min(100, Math.round(aqi / 3));
}

export function currentScore(aqi, savedPoints) {
  return Math.max(8, baseScore(aqi) - savedPoints);
}

export function scoreMessage(doneCount, pointsDown) {
  if (!doneCount) return "Nothing done yet. Tap actions below to lower it.";
  const s = doneCount > 1 ? "s" : "";
  return `${doneCount} action${s} done: exposure down ${pointsDown} points.`;
}
