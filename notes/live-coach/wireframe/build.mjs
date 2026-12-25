// Items and what they build from, the guide's build, and the five graded numbers. Shared by grade.mjs and humans.mjs.
import fs from "node:fs";
import path from "node:path";
export const ROOT = path.join(import.meta.dirname, "../../..");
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
const worths = json("results/coach_worth.json").shapers;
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
// The guide's six items for one shaper, and what an item is worth to him at second t (sim's table; null = not in it).
export function planFor(shaper) {
  const g = guide.builds_sim[shaper], goal = `${shaper}_basic`;
  if (!g?.full || !worths[shaper]) return null;
  const anchors = worths[shaper].anchors.map((a) => a.t), table = worths[shaper].items;
  const worth = (n, t) => {
    const e = (Array.isArray(table) ? table.find((x) => x.item === n) : table[n])?.goals?.[goal]?.by_anchor;
    return e ? items.get(n).cost_total * at(anchors.map((a, i) => [a, e[i]]), t) : null;
  };
  return { ...g, worth };
}

// The five grades (Muzzy, 2026-12-25), one number each:
export const GRADES = ["items", "vim", "kda", "farm", "objectives"];
const LEGENDARY = 2800; // an average legendary's price: a part counts as its share of one
export const itemCount = (held) => held.reduce((s, n) => s + (isFinal(n) ? 1 : items.get(n).cost_total / LEGENDARY), 0);
export const kdaScore = (k, d, a) => k + 0.8 * a - d; // "assists can just count nearly the same as kills"
// Those numbers minute by minute, from a public match page.
// Assist times aren't public: his final assists are spread over his teammates' kills. Parasite isn't public either:
// objectives = bindings + spirit wells his team took.
export function lineOf(m, seat) {
  const t = m.timeline, line = t.seats.find((x) => (x.seat ?? x.index) === seat.seat);
  if (!line) return null;
  const kills = t.events.filter((e) => e.kind === "kill"), mates = new Set(m.seats.filter((s) => s.team === seat.team && s.seat !== seat.seat).map((s) => s.seat));
  const taken = t.events.filter((e) => e.a === seat.team && (e.kind === "well" || (e.kind === "structure" && e.b === 9))); // 9 = binding
  const theirs = kills.filter((e) => mates.has(e.a)).length || 1;
  const bag = new Bag(), todo = seat.purchases.filter((p) => isItem(p.name)).sort((a, b) => a.ms - b.ms);
  return t.sec.map((sec, i) => {
    const ms = sec * 1000, past = kills.filter((e) => e.ms <= ms), n = (f) => past.filter(f).length;
    while (todo.length && todo[0].ms <= ms) { const p = todo.shift(); if (p.kind === "buy") bag.buy(p.name); else bag.drop(p.name); }
    const assists = (seat.assists * n((e) => mates.has(e.a))) / theirs;
    return [itemCount(bag.held), line.gold[i], kdaScore(n((e) => e.a === seat.seat), n((e) => e.b === seat.seat), assists), line.cs[i], taken.filter((e) => e.ms <= ms).length];
  });
}
