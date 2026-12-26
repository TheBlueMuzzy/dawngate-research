// Items and what they build from, the guide's build, and the five graded numbers. Shared by engine.mjs and humans.mjs.
import fs from "node:fs";
import path from "node:path";
export const ROOT = path.join(import.meta.dirname, "../..");
export const json = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
export const at = (pts, x) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [a, b] = [pts[i - 1], pts[i]];
    return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]);
  }
  return pts.at(-1)[1];
};
// The averages are known once a minute. Between 1:00 and 2:00 a straight line would be wrong: camps open at 1:30 and the first one
// pays at about 1:50. Until then nobody can farm, and Vim only drips in, the same for everyone (measured: 504 at 1:00, 600 at 1:50).
const FIRST_PAY = 110, DRIP = 96 / 50;
// one, two: the value at 1:00 and at 2:00. Returns the value at second t, or null when a straight line is fine.
export function secondMinute(what, one, two, t) {
  if (t <= 60 || t >= 120 || !["vim", "farm"].includes(what)) return null;
  const drip = (s) => (what === "vim" ? Math.min(two, one + (s - 60) * DRIP) : one);
  return t <= FIRST_PAY ? drip(t) : drip(FIRST_PAY) + ((two - drip(FIRST_PAY)) * (t - FIRST_PAY)) / (120 - FIRST_PAY);
}
const file = json("data/items.json");
export const items = new Map((Array.isArray(file) ? file : Object.values(file).find(Array.isArray)).map((i) => [i.name, i]));
export const guide = json("site/src/data/guide.json");
const worths = json("results/coach_worth.json").shapers; // per shaper, one duel judge: only for the guide's own build
const styleWorths = json("results/style_worth.json").styles; // per playstyle, judged by what that style is for (tools/style_worth.py)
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
// The guide's six items for one shaper, the items worth considering for him (pool), and what an item bought at second t
// is worth to him at second `now` (sim's table; null = not in it). An item that grows counts what it will have grown to.
// The build comes from the playstyle he picked (playstyles.json), with only that style's swaps.
// style: its id, "guide" for the guide's own build, or nothing = the first style that has a build.
const styles = json("tools/live_coach/playstyles.json");
export function planFor(shaper, style) {
  const ready = (styles[shaper] ?? []).filter((s) => s.full), picked = style === "guide" ? null : ready.find((s) => s.id === style) ?? ready[0];
  const g = picked ? { ...guide.builds_sim[shaper], ...picked } : guide.builds_sim[shaper], goal = `${shaper}_basic`;
  if (!g?.full || !worths[shaper]) return null;
  const mine = picked && styleWorths[`${shaper}:${picked.id}`];
  const anchors = mine ? mine.anchors : worths[shaper].anchors.map((a) => a.t), table = worths[shaper].items;
  const line = (ys, x) => at(anchors.map((a, i) => [a, ys[i]]), x);
  const worth = (n, t, now = t) => {
    const e = mine ? mine.items[n] : table[n]?.goals?.[goal];
    return e?.by_anchor ? items.get(n).cost_total * Math.max(line(e.by_anchor, now), e.to_end ? line(e.to_end, t) : 0) : null;
  };
  const passive = (n) => (mine ? Math.max(0, mine.items[n].passive) : table[n].goals[goal].passive_worth); // what its passive alone is worth to him, in Vim
  // The enemy the table was measured against: how much Vim of the usual items (Armor and Magic Resistance) he had
  return { ...g, worth, passive, enemyItems: mine ? mine.enemy_items : 7000, style: picked?.name ?? "Guide Build", pool: picked ? [...picked.full, ...picked.swaps] : Object.keys(table).filter((n) => table[n].in_basic_pool) };
}

// What the playstyle screen shows for one shaper: [{ id, name, line, full }], full = null when there is no build yet.
// There is always one to click: a shaper without any build of his own gets the guide's.
export function stylesFor(shaper) {
  const own = (styles[shaper] ?? []).map(({ id, name, line, full }) => ({ id, name, line, full: full ?? null }));
  return own.some((s) => s.full) ? own : [{ id: "guide", name: "Guide Build", line: styles.guide_line[shaper] ?? "The build from the guide.", full: guide.builds_sim[shaper].full }, ...own];
}

// The five grades (Muzzy, 2026-12-25), one number each:
export const GRADES = ["items", "vim", "kda", "farm", "objectives"];
const LEGENDARY = 2800; // an average legendary's price: a part counts as its share of one
export const itemCount = (held) => held.reduce((s, n) => s + (isFinal(n) ? 1 : items.get(n).cost_total / LEGENDARY), 0);
export const kdaScore = (k, d, a) => k + 0.8 * a - d; // "assists can just count nearly the same as kills"
// Muzzy's idea (2026-12-25): Parasite pays all five players of the team that takes it, so the Vim tells who took it and when.
// Bounty at second t: 150 / 250 / 350 a stage + 5 a level (data/parasite.json).
const bounty = (t) => (t >= 1500 ? 350 : (t >= 900 ? 250 : 150) + 5 * Math.min(20, Math.max(1, Math.floor((t - (t >= 900 ? 930 : 330)) / 30) + 2)));
// gold: the five players' Vim per minute. paid: the team's Parasite Vim per player over the whole match, which is exact:
// a match page's lowest goldFromObjective minus 50 for each well. Returns the minutes that add up to it and fit the jumps best.
export function parasiteTakes(gold, paid) {
  if (paid < 155) return [];
  const n = Math.min(...gold.map((g) => g.length)), low = Array.from({ length: n }, (_, i) => (i ? Math.min(...gold.map((g) => g[i] - g[i - 1])) : 0));
  const jump = (i) => { const near = [i - 2, i - 1, i + 1, i + 2].filter((j) => j > 0 && j < n).map((j) => low[j]).sort((a, b) => a - b); return low[i] - (near[Math.floor((near.length - 1) / 2)] ?? 0); };
  const best = []; // best[minute] = sum -> { score, takes }
  for (let i = 0; i < n; i++) {
    const row = new Map(i ? best[i - 1] : [[0, { score: 0, takes: [] }]]);
    // its level is fixed when the fight starts, so the bounty can be up to a minute and a half behind the clock
    if (i >= 5) for (let b = bounty(Math.max(300, i * 60 - 90)); b <= bounty(i * 60 + 60); b += 5) {
      const j = jump(i), fit = Math.abs(j) - Math.abs(j - b);
      for (const [sum, v] of best[i - 5]) if (sum + b <= paid && !(row.get(sum + b)?.score >= v.score + fit)) row.set(sum + b, { score: v.score + fit, takes: [...v.takes, i] });
    }
    best.push(row);
  }
  return best.at(-1).get(paid)?.takes ?? null; // null = nothing adds up
}
// His final assists, minute by minute: an assist pays Vim, so they go to the minutes his teammates killed someone and his Vim jumped.
export function assistLine(gold, mateKills, ownKills, assists) {
  const step = gold.map((g, i) => (i ? g - gold[i - 1] : 0)), quiet = step.filter((_, i) => i > 2 && !mateKills[i] && !ownKills[i]).sort((a, b) => a - b), usual = quiet[Math.floor(quiet.length / 2)] ?? 0;
  const share = mateKills.map((k, i) => (k ? k * Math.max(0.05, Math.min(1, (step[i] - usual - ownKills[i] * 250) / (120 * k))) : 0)), all = share.reduce((a, b) => a + b, 0) || 1;
  let sum = 0;
  return share.map((x) => (sum += (assists * x) / all));
}
// The five numbers minute by minute, from a public match page. Objectives = bindings + spirit wells + Parasites his team took.
export function lineOf(m, seat) {
  const t = m.timeline, lineFor = (n) => t.seats.find((x) => (x.seat ?? x.index) === n), line = lineFor(seat.seat), n = t.sec.length;
  if (!line) return null;
  const kills = t.events.filter((e) => e.kind === "kill"), team = m.seats.filter((s) => s.team === seat.team), mates = new Set(team.filter((s) => s !== seat).map((s) => s.seat));
  const perMinute = (f) => { const out = Array(n).fill(0); for (const e of kills.filter(f)) out[Math.min(n - 1, t.sec.findIndex((x) => x * 1000 >= e.ms) + (t.sec.at(-1) * 1000 < e.ms ? n : 0))]++; return out; };
  const assists = assistLine(line.gold, perMinute((e) => mates.has(e.a)), perMinute((e) => e.a === seat.seat), seat.assists);
  const wells = t.events.filter((e) => e.a === seat.team && e.kind === "well").length;
  const paid = Math.min(...team.map((s) => s.stats.goldFromObjective ?? 0)) - 50 * wells;
  const parasites = (parasiteTakes(team.map((s) => lineFor(s.seat).gold), paid) ?? []).map((i) => ({ ms: t.sec[i] * 1000 }));
  const taken = [...parasites, ...t.events.filter((e) => e.a === seat.team && (e.kind === "well" || (e.kind === "structure" && e.b === 9)))]; // 9 = binding
  const bag = new Bag(), todo = seat.purchases.filter((p) => isItem(p.name)).sort((a, b) => a.ms - b.ms);
  return t.sec.map((sec, i) => {
    const ms = sec * 1000, past = kills.filter((e) => e.ms <= ms), count = (f) => past.filter(f).length;
    while (todo.length && todo[0].ms <= ms) { const p = todo.shift(); if (p.kind === "buy") bag.buy(p.name); else bag.drop(p.name); }
    return [itemCount(bag.held), line.gold[i], kdaScore(count((e) => e.a === seat.seat), count((e) => e.b === seat.seat), assists[i]), line.cs[i], taken.filter((e) => e.ms <= ms).length];
  });
}
