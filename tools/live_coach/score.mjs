// How a number becomes a grade (Muzzy, 2026-12-25): on the expected value at that moment = A. Ahead goes up, behind goes down.
// Expected = the community average: the middle half of real junglers at that second, averaged. All five grades work this way.
import { json, secondMinute } from "./build.mjs";
export const BANDS = [["S+", 95], ["S", 85], ["A", 65], ["B", 40], ["C", 20], ["D", 8], ["F", 0]];
export const letter = (v) => BANDS.find((b) => v >= b[1])[0];
const ON_PAR = 75, AHEAD = 20, BEHIND = 32; // points for one normal-sized lead or deficit
// The smallest gap that counts as normal-sized, so one kill or one camp early on doesn't swing a grade
const FLOOR = { items: 0.25, vim: 100, kda: 1.5, farm: 5, objectives: 1 };
export const people = json("tools/live_coach/humans.json");
const flat = (v) => Array(21).fill(v);
const minutes = [{ items: flat(0), vim: flat(500), kda: flat(0), farm: flat(0), objectives: flat(0) }, ...people.minutes]; // 0:00 = 500 Vim, nothing else
export const quant = (what, q, t) => {
  const m = Math.min(minutes.length - 1, Math.max(0, t / 60)), i = Math.floor(m), a = minutes[i][what][q], b = (minutes[i + 1] ?? minutes[i])[what][q];
  return secondMinute(what, a, b, t) ?? a + (b - a) * (m - i);
};
export const expected = (what, t) => { let s = 0; for (let q = 5; q <= 15; q++) s += quant(what, q, t); return s / 11; };
const spread = (what, t) => Math.max(FLOOR[what], (quant(what, 15, t) - quant(what, 5, t)) / 1.35);
// Before 1:00 the starting items are neither a lead nor a deficit: everyone buys them, some a few seconds later
export const lead = (what, value, t) => (what === "items" && t < 60 ? 0 : (value - expected(what, t)) / spread(what, t));
export const score = (z) => Math.max(0, Math.min(100, ON_PAR + z * (z > 0 ? AHEAD : BEHIND)));

// Objectives: three leads added up.
//   taken    bindings + wells + Parasites against the usual count by now
//   workers  our spirit well workers against a usual team's (8 more a minute until the wells are staffed)
//   first    our first binding against the usual time; also behind while they have one and we don't
export const usualWorkers = (t) => Math.min((8 * t) / 60, people.wells.workers);
export const usualFirst = people.wells.firstBinding;
// How many bindings a usual team has taken by second t
export const usualBindings = (t) => { const b = [0, ...people.bindings], m = Math.min(b.length - 1, t / 60), i = Math.floor(m); return b[i] + ((b[i + 1] ?? b[i]) - b[i]) * (m - i); };
export function objectiveLead({ taken, workers, first, theyHaveFirst }, t) {
  const clamp = (v) => Math.max(-1.5, Math.min(1.5, v));
  const late = first != null ? (usualFirst - first) / 300 : Math.min(t > usualFirst ? (usualFirst - t) / 300 : 0, theyHaveFirst ? -0.7 : 0);
  return 0.6 * lead("objectives", taken, t) + 0.5 * clamp((workers - usualWorkers(t)) / 8) + 0.5 * clamp(late);
}
