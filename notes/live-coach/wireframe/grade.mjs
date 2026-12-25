// Grades a recorded "This PC" match every 5 seconds, the way the Live Coach would, for the wireframe.
//   node notes/live-coach/wireframe/grade.mjs <match folder> [<match folder> ...]   -> prints a summary, writes matches.json here
// First guesses for Muzzy to react to: every number he may want to change is in RULES.
import fs from "node:fs";
import path from "node:path";
import { parseRecord } from "../../../tools/live_feed/feed.mjs";

const ROOT = path.join(import.meta.dirname, "../../..");
const json = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const RULES = {
  // A grade is your place among real human junglers at this minute: 65 = better than 65% of them. Never bots (Muzzy, 2026-12-25).
  bands: [["S+", 95], ["S", 85], ["A", 65], ["B", 40], ["C", 20], ["D", 8], ["F", 0]],
  weights: { build: 25, vim: 25, fights: 20, farm: 15, objectives: 15 },
  // Build has no human table yet: worth held / worth the sim's build holds at this minute -> the same 0-100
  build: [[0.3, 0], [0.5, 8], [0.68, 20], [0.82, 40], [0.95, 65], [1.05, 85], [1.15, 95], [1.3, 100]],
  objectivePoints: { parasite: 3, well: 2, binding: 1 }, // score = our team's share of the points taken so far, pulled to 50 early on
  lowHealth: 0.3, healedAgain: 0.6, holdSeconds: 5,
};
const at = (pts, x) => {
  if (x <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (x <= pts[i][0]) {
    const [a, b] = [pts[i - 1], pts[i]];
    return a[1] + ((b[1] - a[1]) * (x - a[0])) / (b[0] - a[0]);
  }
  return pts.at(-1)[1];
};
const letter = (s) => (s === null ? "-" : RULES.bands.find(([, min]) => s >= min)[0]);

const ids = json("data/game_ids.json"), itemFile = json("data/items.json");
const items = new Map((Array.isArray(itemFile) ? itemFile : Object.values(itemFile).find(Array.isArray)).map((i) => [i.name, i]));
const humans = json("notes/live-coach/wireframe/humans.json").minutes;
// Your place, 0-100, among human junglers at second t (ties share the middle).
const place = (what, value, t) => {
  const m = Math.min(humans.length, Math.max(1, t / 60)), i = Math.floor(m) - 1, f = m - 1 - i;
  const q = humans[i][what].map((v, k) => v + ((humans[i + 1]?.[what][k] ?? v) - v) * f);
  const under = q.findIndex((v) => v >= value);
  if (under < 0) return 100;
  const over = q.findLastIndex((v) => v <= value);
  if (over >= under) return ((under + over) / 2) * 5;
  return under === 0 ? 0 : (under - 1 + (value - q[under - 1]) / (q[under] - q[under - 1])) * 5;
};
const middle = (what, t) => { const m = Math.min(humans.length, Math.max(1, t / 60)), i = Math.floor(m) - 1; return humans[i][what][10] + ((humans[i + 1]?.[what][10] ?? humans[i][what][10]) - humans[i][what][10]) * (m - 1 - i); };
const nameOf = (v) => v?.name ?? v;
const worths = json("results/coach_worth.json").shapers, builds = json("results/basic_builds.json").goals;

function grade(dir) {
  const file = fs.readdirSync(dir).find((n) => /^matchrec_/.test(n));
  const recs = fs.readFileSync(path.join(dir, file), "utf8").split(/\r?\n/).filter(Boolean).map(parseRecord).filter(Boolean);
  const me = recs.find((r) => r.type === "P" && !r.bot), key = recs.filter((r) => r.type === "P");
  const shaper = nameOf(ids.shapers[me.noun]), sk = shaper.toLowerCase(), goal = `${sk}_basic`;
  const plan = builds[goal], anchors = worths[sk].anchors.map((a) => a.t);
  const table = worths[sk].items, row = (n) => (Array.isArray(table) ? table.find((x) => x.item === n) : table[n]);
  // What an item is worth to this shaper at this minute, in Vim (parts not in the table: their price).
  const worth = (n, t) => {
    const e = row(n)?.goals?.[goal]?.by_anchor, price = items.get(n)?.cost_total ?? 0;
    return price * (e ? at(anchors.map((a, i) => [a, e[i]]), t) : 1);
  };
  const planWorth = (t) => {
    const total = (n) => plan.basic_build.slice(0, n).reduce((s, i) => s + worth(i, t), 0);
    return at([[0, 380], [275, 1500], ...plan.buy_times.map((b, i) => [b, total(i + 1)])], t);
  };
  const owned = [], buys = [];
  const drop = (n) => { const i = owned.indexOf(n); if (i >= 0) owned.splice(i, 1); return i >= 0; };
  const useParts = (n) => { for (const p of items.get(n)?.builds_from ?? []) if (!drop(p)) useParts(p); };
  const partsValue = (n, pool) => (items.get(n)?.builds_from ?? []).reduce((s, p) => {
    const i = pool.indexOf(p);
    if (i >= 0) { pool.splice(i, 1); return s + items.get(p).cost_total; }
    return s + partsValue(p, pool);
  }, 0);
  const real = (n) => items.has(n) && items.get(n).tier_generic !== "consumable";

  const c = { k: 0, d: 0, a: 0, cs: 0 }, pts = [0, 0, 0], wells = {}, bind = {}, camps = {}, log = [];
  let para = { state: "U" }, lastHit = null, now = null, next5 = 0, order = null, cand = null, candSince = 0, low = false;
  const rows = [], orders = [];
  const step = (t) => {
    const hp = now.hp / now.hpMax, atBase = Math.hypot(now.x + 232 * (me.team === 1 ? 1 : -1), now.y + 229 * (me.team === 1 ? 1 : -1)) < 25;
    low = hp < RULES.lowHealth || (low && hp < RULES.healedAgain);
    const want = plan.basic_build.find((i) => !owned.includes(i));
    // the biggest step towards the next item he can pay for now
    let buy = null;
    if (want && owned.filter((n) => items.get(n).tier_generic === "final").length < 6) {
      const cost = items.get(want).cost_total - partsValue(want, [...owned]);
      const part = (items.get(want).builds_from ?? [])[0];
      if (now.vim >= cost) buy = want;
      else if (part && !owned.includes(part) && items.get(part).cost_total >= 900 && t > 200 && now.vim >= items.get(part).cost_total - partsValue(part, [...owned])) buy = part;
    }
    const camp = Object.values(camps).filter((k) => k.state === "A" && k.x * (me.team === 1 ? 1 : -1) + k.y * (me.team === 1 ? 1 : -1) < 20)
      .sort((a, b) => Math.hypot(a.x - now.x, a.y - now.y) - Math.hypot(b.x - now.x, b.y - now.y))[0];
    if (now.state === "D") return ["dead", "Wait", "You're down"];
    if (atBase && buy) return ["buy", `Buy ${buy}`, `${Math.floor(now.vim)} Vim in hand`];
    if (low && !atBase) return ["back", "Back off", `Health ${Math.round(hp * 100)}%`];
    if (buy) return ["back", "Go back", `Buy ${buy}`];
    if (para.state === "A" && t - para.since < 45) return ["parasite", "Parasite", "It just came up"];
    if (t >= 900 && t < 945) return ["well", "Spirit well", "Wells just unlocked"];
    if (t < 85) return ["camp", "Get to your first camp", "Camps open at 1:30"];
    if (camp) return ["camp", "Farm", "Nearest camp is up"];
    return ["gank", "Look for a fight", "Your camps are down"];
  };
  let lastSec = -1;
  for (const r of recs) {
    if (r.type === "E" && r.kind === "kill") {
      if (r.killer === me.seat) { c.k++; log.push([r.ms, "kill"]); }
      if (r.victim === me.seat) { c.d++; log.push([r.ms, "death"]); }
      if (r.assists.includes(me.seat)) c.a++;
    } else if (r.type === "E" && r.kind === "death") {
      if (Number(r.fields[3]) === me.seat && ["Jungle", "Minions"].includes(r.fields[0]) && ["0", "1", "3"].includes(r.fields[1])) c.cs++;
      if (r.fields[0] === "Objectives" || r.fields[0] === "Parasite") lastHit = r;
    } else if (r.type === "E" && r.kind === "item" && r.seat === me.seat && r.result === "done") {
      const n = nameOf(ids.items[r.item]);
      if (!real(n)) continue;
      if (r.action === "purchase") { useParts(n); owned.push(n); buys.push([r.ms, n]); } else if (r.action === "sell") drop(n);
    } else if (r.type === "K") camps[r.camp] = r;
    else if (r.type === "O") {
      if (r.state === "D" && para.state === "A") { // whose kill: the last objective death's killer
        const seat = Number(lastHit?.fields[3]), team = key.find((p) => p.seat === seat)?.team ?? 0;
        pts[team] += RULES.objectivePoints.parasite;
        log.push([r.ms, team === me.team ? "parasite won" : "parasite lost", lastHit?.fields.join(","), lastHit?.ms]);
      }
      if (r.state !== para.state) para = { state: r.state, since: r.ms / 1000 };
    } else if (r.type === "Q") {
      if (wells[r.well] && wells[r.well] !== r.owner) { pts[r.owner] += RULES.objectivePoints.well; log.push([r.ms, r.owner === me.team ? "well won" : "well lost"]); }
      wells[r.well] = r.owner;
    } else if (r.type === "T" && r.fields[2] === "B") {
      const [id, team, , state] = r.fields;
      if (bind[id] === "A" && state !== "A") { pts[3 - team] += RULES.objectivePoints.binding; log.push([r.ms, Number(team) === me.team ? "binding lost" : "binding won"]); }
      bind[id] = state;
    } else if (r.type === "S" && r.seat === me.seat) {
      now = r;
      const t = r.ms / 1000, sec = Math.floor(t);
      if (sec === lastSec) continue;
      lastSec = sec;
      const o = step(t), id = o[1] + (o[0] === "back" ? o[2].replace(/\d+%/, "") : "");
      if (id !== cand) { cand = id; candSince = t; }
      if (id !== order && t - candSince >= (order === null ? 0 : RULES.holdSeconds)) { order = id; orders.push([Math.round(t), ...o]); }
      if (t < next5) continue;
      next5 += 5;
      const hold = owned.reduce((s, n) => s + worth(n, t), 0), bar = planWorth(t), vb = middle("vim", t), fb = middle("farm", t);
      const got = pts[me.team], all = pts[1] + pts[2];
      const s = {
        build: t < 275 ? null : at(RULES.build, hold / bar), vim: place("vim", r.vimTotal, t), farm: t < 120 ? null : place("farm", c.cs, t),
        fights: c.k + c.d ? place("fights", c.k - c.d, t) : null,
        objectives: all ? (100 * (got + 1)) / (all + 2) : null,
      };
      let sum = 0, w = 0;
      for (const [k, v] of Object.entries(s)) if (v !== null) { sum += v * RULES.weights[k]; w += RULES.weights[k]; }
      const f = (v) => (v === null ? null : Math.round(v));
      rows.push([Math.round(t), f(s.build), f(s.vim), f(s.fights), f(s.farm), f(s.objectives), f(sum / w), r.level, r.hp, r.hpMax, r.vim, r.vimTotal,
        Math.round(vb), Math.round(hold), Math.round(bar), c.k, c.d, c.a, c.cs, Math.round(fb), got, all - got]);
    }
  }
  const mean = [1, 2, 3, 4, 5, 6].map((i) => { const v = rows.map((x) => x[i]).filter((x) => x !== null); return v.length ? Math.round(v.reduce((a, b) => a + b) / v.length) : null; });
  return { shaper, won: recs.some((r) => r.type === "E" && r.kind === "end" && Number(r.fields[0]) === me.team), seconds: rows.at(-1)[0], plan: plan.basic_build.map((n, i) => [plan.buy_times[i], n]), buys: buys.map(([ms, n]) => [Math.round(ms / 1000), n, items.get(n).tier_generic]), log: log.map((l) => [Math.round(l[0] / 1000), ...l.slice(1)]), orders, rows, mean };
}

const out = process.argv.slice(2).map(grade);
for (const m of out) {
  console.log(`\n${m.shaper} won=${m.won} ${m.seconds}s  mean ${m.mean.map((v) => letter(v) + " " + v).join(" | ")}  orders ${m.orders.length}`);
  for (const t of [150, 300, 450, 600, 900, 1200, 1500, 1800, 2100]) { const r = m.rows.find((x) => x[0] >= t); if (r) console.log(t, r.slice(1, 7).map((v) => letter(v) + ":" + v).join(" "), "|", r.slice(7).join(" ")); }
  console.log("objectives", m.log.filter((l) => !/kill|death/.test(l[1])).map((l) => l.join(" ")).join("; "));
  console.log("orders", m.orders.map((o) => o.slice(0, 1) + " " + o[2] + "/" + o[3]).join("; "));
}
for (const m of out) m.log = m.log.map((l) => l.slice(0, 2));
fs.writeFileSync(path.join(import.meta.dirname, "matches.json"), JSON.stringify({ bands: RULES.bands, weights: RULES.weights, junglers: json("notes/live-coach/wireframe/humans.json").junglers, matches: out }));
const here = (n) => path.join(import.meta.dirname, n);
fs.writeFileSync(here("index.html"), fs.readFileSync(here("page.html"), "utf8").replace("/*DATA*/null", () => fs.readFileSync(here("matches.json"), "utf8")));
