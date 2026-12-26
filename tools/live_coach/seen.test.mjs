// node --test tools/live_coach/seen.test.mjs
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";
import { Advisor, TUNE, pierceGain } from "./advisor.mjs";
import { Bag, ROOT, guide, json, planFor } from "./build.mjs";
import { coach, usual } from "./engine.mjs";
import { LastSeen } from "./seen.mjs";
import { parseRecord, visibleTo } from "../live_feed/feed.mjs";

// The enemy is on team 2; his team (1) sees them when seenBy has the 2
const FOG = 4, SIGHT = 6;
const watch = () => { const foe = { seat: 7, team: 2, name: "Nissa", kills: 0 }, seen = new LastSeen(1, [foe]); return { foe, buy: (ms, n) => seen.item(7, ms, "purchase", n), sell: (ms, n) => seen.item(7, ms, "sell", n), at: (ms, seenBy, level, state = "A") => seen.look({ seat: 7, ms, seenBy, level, state }) }; };

test("bought in the fog: unknown until his team sees them again", () => {
  const w = watch();
  w.at(1000, SIGHT, 3); w.buy(2000, "Power"); w.at(2200, FOG, 4);
  assert.deepEqual([w.foe.held, w.foe.level], [[], 3]);
  w.at(9000, SIGHT, 6);
  assert.deepEqual([w.foe.held, w.foe.level], [["Power"], 6]);
  w.buy(9500, "Life"); w.sell(9600, "Power"); w.at(9700, FOG, 7);
  assert.deepEqual([w.foe.held, w.foe.level], [["Power"], 6]); // still what they had when last seen
  w.at(20000, SIGHT, 8);
  assert.deepEqual(w.foe.held, ["Life"]);
});
test("a dead enemy shopping isn't seen, whatever the recorder says", () => {
  const w = watch();
  w.buy(1000, "Power"); w.at(1200, SIGHT, 5, "D");
  assert.deepEqual([w.foe.held, w.foe.level], [[], 1]);
});
test("piercing: Rage gets better against more item Armor, flat penetration worse, and Magic Resistance items only help magic", () => {
  assert.ok(pierceGain("Rage", 50, 150, false) > pierceGain("Rage", 50, 30, false));
  assert.equal(pierceGain("Rage", 50, 0, false), 0);
  assert.ok(pierceGain("Destruction", 50, 150, false) < pierceGain("Destruction", 50, 30, false));
  assert.equal(pierceGain("Betrayal", 50, 50, false), 0);
  assert.ok(pierceGain("Betrayal", 50, 50, true) > 0);
});

const team = (...gear) => gear.map((held, i) => ({ name: "Unknown " + i, kills: 1, level: 12, held }));
// The enemy team's items at the end of his first match with the coach: about the usual share of Armor and Magic Resistance
const NORMAL = [["Ambition", "Destruction", "Pursuit"], ["Chaos", "Destruction"], ["Dominance"], ["Prosperity", "Rebirth"], ["Adamance", "Ambition"]];
const TANKS = Array(5).fill(["Order", "Adamance", "Equilibrium"]);
const start = (sk, foes, style) => { const bag = new Bag(), plan = planFor(sk, style), a = new Advisor(sk, plan, foes, bag, "Resilience"); return { a, bag, plan, row: () => a.slots.map((s) => s.n) }; };

test("enemies with a normal mix of items: every shaper keeps the guide's build", () => {
  for (const sk of Object.keys(guide.builds_sim)) {
    const s = start(sk, team(...NORMAL));
    s.plan.full.forEach((n, i) => { for (let t = 300 + i * 200; t < 500 + i * 200; t += 10) s.a.look(t, 0); s.bag.buy(n); s.a.bought(n, 500 + i * 200); });
    assert.deepEqual(s.row(), s.plan.full, sk);
  }
});
test("enemies stacking Armor bring in Rage for a physical shaper, without a word about them", () => {
  const s = start("salous", team(...TANKS));
  for (let t = 301; t < 900; t += 5) s.a.look(t, 0);
  assert.ok(s.row().includes("Rage"), s.row().join());
  assert.deepEqual(s.row().slice(0, 3), s.plan.core);
  assert.ok(!/enem|their|armor|tank/i.test(s.a.why), s.a.why);
  assert.ok(start("desecrator", team(...TANKS), "dot").a.match("Rage") < 0); // he deals magic: their Armor doesn't matter to him
  assert.ok(start("desecrator", team(...TANKS), "speedy-cc-tank").a.match("Rage") <= 0); // and as a tank he isn't there for damage at all
});
test("a change has to be better than the guide's item for that place, not just than what stands there now", () => {
  const s = start("basko", team(...TANKS)), seen = new Set();
  for (let t = 301; t < 900; t += 5) { s.a.look(t, 0); s.row().forEach((n) => seen.add(n)); }
  assert.ok(seen.has("Rage"));
  assert.ok(!seen.has("Divinity"), "Divinity rates high on its own, but nothing in this match speaks for it");
});
test("the enemy with clearly more items counts for more", () => {
  const { a } = start("salous", team(["Order", "Adamance"], [], [], [], []));
  assert.ok(a.weight(a.foes[0]) > 1.2 * a.weight(a.foes[1]));
});

// The real proof that nothing leaks: move every enemy buy to the moment his team next saw that enemy. The coach may not notice.
const RAW = path.join(ROOT, "results/live_feed/raw"), dir = fs.existsSync(RAW) && fs.readdirSync(RAW).sort().map((d) => path.join(RAW, d)).at(-1);
test("a real match with every hidden enemy buy moved to when it was seen gives exactly the same coach", { skip: !dir && "no recording here", timeout: 60000 }, () => {
  const lines = fs.readFileSync(path.join(dir, fs.readdirSync(dir).find((n) => /^matchrec_/.test(n))), "utf8").split(/\r?\n/).filter(Boolean);
  const seats = {}, waiting = {}, moved = []; let me = null, held = 0;
  const known = new Set(Object.keys(json("data/game_ids.json").items));
  for (const l of lines) {
    if (l[0] === "P") { const r = parseRecord(l); seats[r.seat] = r; if (!r.bot) me = r; }
    if (/^E\t\d+\titem\t/.test(l)) { const r = parseRecord(l); if (seats[r.seat].team !== me.team && known.has(r.item)) { (waiting[r.seat] ??= []).push(l); held++; continue; } }
    if (l[0] === "S") {
      const r = parseRecord(l);
      if (waiting[r.seat]?.length && r.state !== "D" && visibleTo(me.team, seats[r.seat].team, r.seenBy)) for (const w of waiting[r.seat].splice(0)) moved.push(w.replace(/^E\t\d+/, "E\t" + r.ms));
    }
    moved.push(l);
  }
  assert.ok(held > 30);
  const run = (all) => { const c = coach(usual([])); for (const l of all) c.add(l); return c.view(); };
  // With the coach set to change its mind at the slightest thing, or a leak could go unnoticed
  const calm = { ...TUNE };
  Object.assign(TUNE, { switchGain: 0, gearSoft: 1, flex: 0 });
  try { assert.deepEqual(run(moved), run(lines)); } finally { Object.assign(TUNE, calm); }
});
