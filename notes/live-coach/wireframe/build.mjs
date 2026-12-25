// What a build is worth, and what the guide's build should be worth by now. Shared by grade.mjs and humans.mjs.
import fs from "node:fs";
import path from "node:path";
const ROOT = path.join(import.meta.dirname, "../../..");
export const json = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
export const at = (pts, x) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [a, b] = [pts[i - 1], pts[i]];
    return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]);
  }
  return pts.at(-1)[1];
};
const file = json("data/items.json");
export const items = new Map((Array.isArray(file) ? file : Object.values(file).find(Array.isArray)).map((i) => [i.name, i]));
export const guide = json("site/src/data/guide.json");
const worths = json("results/coach_worth.json").shapers, sims = json("results/basic_builds.json").goals;
export const isItem = (n) => items.has(n) && items.get(n).tier_generic !== "consumable";
export const isFinal = (n) => items.get(n)?.tier_generic === "final";

// The items a player holds: buying an item uses up its parts.
export class Bag {
  held = [];
  drop(n) { const i = this.held.indexOf(n); if (i >= 0) this.held.splice(i, 1); return i >= 0; }
  useParts(n) { for (const p of items.get(n)?.builds_from ?? []) if (!this.drop(p)) this.useParts(p); }
  buy(n) { this.useParts(n); this.held.push(n); }
  // Vim still needed for n, after the parts already held
  cost(n) {
    const pool = [...this.held];
    const parts = (x) => (items.get(x)?.builds_from ?? []).reduce((s, p) => {
      const i = pool.indexOf(p);
      if (i >= 0) { pool.splice(i, 1); return s + items.get(p).cost_total; }
      return s + parts(p);
    }, 0);
    return items.get(n).cost_total - parts(n);
  }
}
// The yardstick for one shaper: the guide's six items, at the minutes the sim says each is finished.
export function planFor(shaper) {
  const g = guide.builds_sim[shaper], goal = `${shaper}_basic`;
  if (!g?.full || !worths[shaper] || !sims[goal]) return null;
  const anchors = worths[shaper].anchors.map((a) => a.t), table = worths[shaper].items, times = sims[goal].buy_times;
  const row = (n) => (Array.isArray(table) ? table.find((x) => x.item === n) : table[n]);
  const worth = (n, t) => {
    const e = row(n)?.goals?.[goal]?.by_anchor;
    return (items.get(n)?.cost_total ?? 0) * (e ? at(anchors.map((a, i) => [a, e[i]]), t) : 1);
  };
  const target = (t) => at([[0, 380], [275, 1500], ...times.map((b, i) => [b, g.full.slice(0, i + 1).reduce((s, n) => s + worth(n, t), 0)])], t);
  return { ...g, times, worth, target, ratio: (held, t) => held.reduce((s, n) => s + worth(n, t), 0) / target(t) };
}
// The same, minute by minute, from a public match page's shopping list
export function buildLine(shaper, purchases, secs) {
  const plan = planFor(shaper);
  if (!plan) return null;
  const bag = new Bag(), todo = purchases.filter((p) => isItem(p.name)).sort((a, b) => a.ms - b.ms);
  return secs.map((t) => {
    while (todo.length && todo[0].ms <= t * 1000) { const p = todo.shift(); if (p.kind === "sell") bag.drop(p.name); else if (p.kind === "buy") bag.buy(p.name); }
    return t < 275 ? null : plan.ratio(bag.held, t);
  });
}
