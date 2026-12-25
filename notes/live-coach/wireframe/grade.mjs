// Plays a recorded "This PC" match back and works out, every 5 seconds, what the Live Coach would show.
//   node notes/live-coach/wireframe/grade.mjs <match folder> [...]   -> matches.json + index.html (from page.html)
// Everything Muzzy may want to change is in RULES. Grades: 0-100, 50 = a typical real jungler. Never bots (Muzzy, 2026-12-25).
import fs from "node:fs";
import path from "node:path";
import { parseRecord } from "../../../tools/live_feed/feed.mjs";
import { Bag, GRADES, at, guide, isFinal, isItem, itemCount, items, json, kdaScore, lineOf, planFor } from "./build.mjs";

const RULES = {
  bands: [["S+", 95], ["S", 85], ["A", 65], ["B", 40], ["C", 20], ["D", 8], ["F", 0]],
  weights: { items: 20, vim: 20, kda: 20, farm: 20, objectives: 20 },
  firstGrade: { items: 275, vim: 0, kda: 0, farm: 120, objectives: 0 }, // too early to say anything before this second
  farmMore: 25, farmFine: 40, // "Farm more" starts under the first grade number and stops over the second
  eventSeconds: 45, buffSeconds: 20, // how long "Take Parasite" / "Take a spirit well" and "X buff up" stay
  sellGain: 300, // "Sell X for Y" only when Y is worth at least this much Vim more to him
  holdSeconds: 5, soonSeconds: 120,
  magicTeam: 0.6, physicalTeam: 0.4, // share of the enemy team's damage that is magic, counting kills
};
// Muzzy's spell picks, learned at levels 1, 10 and 20 (same as SPELLS in site/src/guide.ts)
const SPELLS = [[1, ["Vanquish"]], [10, ["Blink"]], [20, ["Blitz", "Wither"]]];
const SPELL_NAMES = ["Bastion", "Blink", "Blitz", "Deflect", "Dispel", "Drain", "Exceed", "Stagger", "Stasis", "Tailwind", "Vanquish", "Wither"];
const RANKS = ["Q", "W", "E", "R"], here = (n) => path.join(import.meta.dirname, n);
const ids = json("data/game_ids.json"), nameOf = (v) => v?.name ?? v;
const threat = json("results/coach_threat.json").profiles;
const people = json("notes/live-coach/wireframe/humans.json"), humans = people.minutes;
const minute = (t) => { const m = Math.min(humans.length, Math.max(1, t / 60)), i = Math.floor(m) - 1; return [i, m - 1 - i]; };
const mix = (get, t) => { const [i, f] = minute(t), a = get(humans[i]), b = get(humans[i + 1] ?? humans[i]); return a + ((b ?? a) - a) * f; };
const typical = (what, t) => mix((m) => m[what][10], t);
const ends = (what, t, usual) => [mix((m) => m[what][0], t), Math.max(mix((m) => m[what][20], t), (usual ?? 0) * 1.08)].map((v) => +v.toFixed(1));
// Your place, 0-100, among human junglers at second t (ties share the middle).
const place = (what, value, t) => {
  const q = Array.from({ length: 21 }, (_, k) => mix((m) => m[what][k], t));
  const under = q.findIndex((v) => v >= value), over = q.findLastIndex((v) => v <= value);
  if (under < 0) return 100;
  if (over >= under) return ((under + over) / 2) * 5;
  return under === 0 ? 0 : (under - 1 + (value - q[under - 1]) / (q[under] - q[under - 1])) * 5;
};
// Muzzy's usual: his own finished server matches, by minute (three practice matches, so against bots).
function usual(files) {
  const lines = files.filter((f) => fs.existsSync(f)).map((f) => JSON.parse(fs.readFileSync(f, "utf8")).match).map((m) => lineOf(m, m.seats.find((x) => x.roleName === "Hunter" && !x.bot)));
  return (t) => GRADES.map((_, k) => {
    const v = lines.map((l) => at([[0, 0], ...l.map((r, i) => [(i + 1) * 60, r[k]])], t));
    return v.length ? v.reduce((a, b) => a + b) / v.length : null;
  });
}
const API = process.env.HIS_MATCHES ?? path.join(import.meta.dirname, "../../../results/live_feed/his");
const his = usual([1098, 1096, 1081].map((n) => path.join(API, `games_${n}.json`)));

const CAMP = { Fungus: "fungus", Ugger: "ugger", Fish: "fish", Pig: "pig", Boar: "pig" };
const campOf = (k) => { const f = Object.keys(CAMP).find((x) => k.name.includes(x)); return (k.name.includes("Buff") ? "buff-" : "") + (CAMP[f] ?? "fungus"); };
const CAMP_SAY = { fungus: "Fungus camp", ugger: "Ugger camp", fish: "Fish camp", pig: "Money pigs", "buff-fungus": "Haste buff", "buff-ugger": "Armor buff", "buff-fish": "Power buff" };

function grade(dir) {
  const recs = fs.readFileSync(path.join(dir, fs.readdirSync(dir).find((n) => /^matchrec_/.test(n))), "utf8").split(/\r?\n/).filter(Boolean).map(parseRecord).filter(Boolean);
  const seats = recs.filter((r) => r.type === "P"), me = seats.find((s) => !s.bot), side = me.team === 1 ? 1 : -1;
  const shaper = nameOf(ids.shapers[me.noun]), sk = shaper.toLowerCase(), plan = planFor(sk), G = guide.shapers[sk];
  const foes = seats.filter((s) => s.team !== me.team).map((s) => ({ seat: s.seat, name: nameOf(ids.shapers[s.noun]), kills: 0 }));
  const bag = new Bag(), taken = [0, 0, 0], wells = {}, bind = {}, camps = {}, ranks = [], c = { k: 0, d: 0, a: 0, cs: 0 };
  let para = { state: "U", since: 0 }, now = null, order = null, cand = null, candSince = 0, wellLocks = {}, next5 = 0, lastSec = -1, wellOpen = null, buffUp = null, farmLow = false;
  const rows = [], orders = [], spells = [], soon = [], aims = [], recent = [];

  // The six items to aim for: what he already finished stays, then the core, then the flexible ones for this enemy team.
  const aim = (t) => {
    const known = foes.filter((f) => threat[f.name]), weight = (f) => 1 + f.kills;
    const magic = known.length ? known.reduce((s, f) => s + threat[f.name].magic_share * weight(f), 0) / known.reduce((s, f) => s + weight(f), 0) : 0.5;
    const flex = plan.full.slice(3);
    let why = "";
    const swap = (plan.defence ?? []).find((d) => (magic >= RULES.magicTeam && /MR/.test(d.need)) || (magic <= RULES.physicalTeam && /AR/.test(d.need)));
    if (swap && t > 300 && flex.includes(swap.sell)) { flex[flex.indexOf(swap.sell)] = swap.item; why = `${swap.item} instead of ${swap.sell}: their damage is mostly ${magic >= RULES.magicTeam ? "magic" : "physical"}`; }
    const mine = bag.held.filter(isFinal), slots = [];
    for (const n of plan.core) slots.push({ n, core: 1, own: mine.includes(n) ? 1 : 0 });
    const extra = mine.filter((n) => !plan.core.includes(n));
    for (const n of [...extra, ...flex.filter((x) => !extra.includes(x))]) if (slots.length < 6) slots.push({ n, core: 0, own: extra.includes(n) ? 1 : 0 });
    // his own finds can fill more than the three flexible places: then the last core item he skipped gives way
    for (const n of extra) if (!slots.some((s) => s.n === n)) { const i = slots.findLastIndex((s) => !s.own); if (i >= 0) slots[i] = { n, core: 0, own: 1 }; }
    const next = slots.find((s) => !s.own);
    return { slots, next: next?.n ?? null, why, want: swap && t > 300 ? [swap.item] : [] };
  };
  // The defence swap can come after he bought the item it replaces, and an off-plan item can block a better one.
  const sellFor = (t, a) => {
    const own = bag.held.filter(isFinal);
    if (own.length < 6) return null;
    const worth = (n) => plan.worth(n, t), out = own.filter((n) => worth(n) != null).sort((x, y) => worth(x) - worth(y))[0];
    const want = [...new Set([...a.want, ...plan.full])].filter((n) => !own.includes(n) && worth(n) != null).sort((x, y) => worth(y) - worth(x))[0];
    if (!out || !want || worth(want) - worth(out) < RULES.sellGain) return null;
    return now.vim + Math.floor(items.get(out).cost_total / 2) >= items.get(want).cost_total ? [out, want] : null; // a sale gives half back
  };
  // The only messages he picked (2026-12-25), most fleeting first. Nothing else goes in this box.
  const step = (t, a) => {
    if (para.state === "A" && t - para.since < RULES.eventSeconds) return ["go", "Take Parasite", "It just came up", "camp:parasite"];
    if (wellOpen !== null && t - wellOpen < RULES.eventSeconds) return ["go", "Take a spirit well", "Just unlocked", "camp:well"];
    const learned = spells.map((x) => x[1]), spell = SPELLS[spells.length];
    if (spell && now.level >= spell[0] && t > 5) { const n = spell[1].find((x) => !learned.includes(x)); if (n) return ["rank", `Consider ${n}`, "You can learn a spell", "spell:" + n]; }
    const swap = sellFor(t, a);
    if (swap) return ["buy", `Sell ${swap[0]} for ${swap[1]}`, "Worth more to you now", "item:" + swap[1]];
    if (a.next && t > 200) {
      const part = items.get(a.next).builds_from?.[0], have = `You have ${Math.floor(now.vim).toLocaleString("en-US")} Vim`;
      if (now.vim >= bag.cost(a.next)) return ["buy", `Buy ${a.next}`, have, "item:" + a.next];
      if (part && !bag.held.includes(part) && now.vim >= bag.cost(part)) return ["buy", `Buy ${part}`, `Builds into ${a.next}`, "item:" + part];
    }
    if (buffUp && t - buffUp[1] < RULES.buffSeconds) return ["farm", `${CAMP_SAY[buffUp[0]]} up`, "On your side", "camp:" + buffUp[0]];
    if (farmLow) return ["farm", "Farm more", `${Math.max(1, Math.round(typical("farm", t) - c.cs))} behind other players`, "camp:fungus"];
    return ["none", "", "", null];
  };
  const limit = (k, level) => (k === "R" ? [6, 11, 16].filter((x) => level >= x).length : Math.min(5, Math.ceil(level / 2)));
  // What to start thinking about: [icon, words, second it happens]
  const ahead = (t, a) => {
    const out = [], add = (icon, say, when) => { if (when > t && when - t <= RULES.soonSeconds) out.push([icon, say, Math.round(when)]); };
    if (para.state === "U" && t < 300) add("camp:parasite", "Parasite comes up", 300);
    if (para.state === "D" || (para.state === "U" && t > 300)) add("camp:parasite", "Parasite comes back", (para.died ?? 1e9) + 300);
    add("camp:well", "Spirit wells unlock", 900);
    for (const [, when] of Object.entries(wellLocks)) add("camp:well", "A spirit well unlocks", when);
    if (a.next) {
      const need = bag.cost(a.next) - now.vim, old = recent[0], rate = old && t > old[0] ? (now.vimTotal - old[1]) / (t - old[0]) : 0;
      if (need > 0 && rate > 1) add("item:" + a.next, `You can buy ${a.next}`, t + need / rate);
    }
    for (const k of Object.values(camps)) if (k.state !== "A" && k.name.includes("Buff") && (k.x + k.y) * side < 20 && k.knownMs[me.team]) add("camp:" + campOf(k), `${CAMP_SAY[campOf(k)]} is back`, k.knownMs[me.team] / 1000);
    return out.sort((x, y) => x[2] - y[2]).filter((x, i, all) => all.findIndex((y) => y[1] === x[1]) === i).slice(0, 3);
  };

  for (const r of recs) {
    const t = r.ms / 1000;
    if (r.type === "E" && r.kind === "kill") {
      if (r.killer === me.seat) c.k++;
      if (r.victim === me.seat) c.d++;
      if (r.assists.includes(me.seat)) c.a++;
      const f = foes.find((x) => x.seat === r.killer); if (f) f.kills++;
    } else if (r.type === "E" && r.kind === "death") {
      if (Number(r.fields[3]) === me.seat && ["Jungle", "Minions"].includes(r.fields[0]) && ["0", "1", "3"].includes(r.fields[1])) c.cs++;
    } else if (r.type === "E" && r.kind === "item" && r.seat === me.seat && r.result === "done") {
      const n = nameOf(ids.items[r.item]);
      if (SPELL_NAMES.includes(n) && r.action === "purchase") spells.push([Math.round(t), n]);
      if (isItem(n)) { if (r.action === "purchase") bag.buy(n); else if (r.action === "sell") bag.drop(n); }
    } else if (r.type === "K") {
      if (camps[r.camp] && camps[r.camp].state !== "A" && r.state === "A" && r.name.includes("Buff") && (r.x + r.y) * side < 20) buffUp = [campOf(r), t];
      camps[r.camp] = r;
    }
    else if (r.type === "O") {
      if (r.state === "D" && para.state === "A") para.died = t;
      if (r.state !== para.state) para = { ...para, state: r.state, since: t };
    } else if (r.type === "Q") {
      if (wells[r.well] && wells[r.well] !== r.owner) { taken[r.owner]++; wellLocks[r.well] = t + 240; }
      if (wells[r.well + "locked"] === "1" && r.locked === "0" && r.owner !== me.team) wellOpen = t;
      wells[r.well] = r.owner; wells[r.well + "locked"] = r.locked;
    } else if (r.type === "T" && r.fields[2] === "B") {
      const [id, team, , state] = r.fields;
      if (bind[id] === "A" && state !== "A") taken[3 - team]++;
      bind[id] = state;
    } else if (r.type === "C" && r.seat === me.seat && r.kind === "rankup" && now) {
      const k = RANKS[Number(r.slot) - 3], have = ranks.filter((x) => x[1] === k).length; // slots 3-6 = Q W E R
      if (k && have < limit(k, now.level) && ranks.length < now.level - Math.floor(now.level / 10)) ranks.push([Math.round(t), k]); // the game refuses the rest
    } else if (r.type === "S" && r.seat === me.seat) {
      now = r;
      const sec = Math.floor(t);
      if (sec === lastSec) continue;
      lastSec = sec;
      const farm = t < 300 ? 100 : place("farm", c.cs, t);
      farmLow = farm < (farmLow ? RULES.farmFine : RULES.farmMore);
      const a = aim(t), o = step(t, a), id = o[1] + o[4];
      if (id !== cand) { cand = id; candSince = t; }
      if (id !== order && t - candSince >= (order === null ? 0 : RULES.holdSeconds)) { order = id; orders.push([Math.round(t), ...o]); }
      if (t < next5) continue;
      next5 += 5;
      recent.push([t, r.vimTotal]); if (recent.length > 24) recent.shift();
      const s = JSON.stringify(ahead(t, a)); if (s !== soon.at(-1)?.[1]) soon.push([Math.round(t), s]);
      const part = a.next ? [items.get(a.next).cost_total - bag.cost(a.next), items.get(a.next).cost_total] : [0, 0];
      const view = JSON.stringify([a.slots.map((x) => [x.n, x.core, x.own]), a.next, a.why, part[0], part[1], bag.held.filter((n) => !isFinal(n))]);
      if (view !== aims.at(-1)?.[1]) aims.push([Math.round(t), view]);
      const u = his(t), mine = [itemCount(bag.held), r.vimTotal, kdaScore(c.k, c.d, c.a), c.cs, taken[me.team]];
      const nothingYet = { kda: !(c.k + c.d + c.a), objectives: !mine[4] && typical("objectives", t) < 0.5 };
      const sc = Object.fromEntries(GRADES.map((g, k) => [g, t < RULES.firstGrade[g] || nothingYet[g] ? null : place(g, mine[k], t)]));
      let sum = 0, w = 0;
      for (const [k, v] of Object.entries(sc)) if (v !== null) { sum += v * RULES.weights[k]; w += RULES.weights[k]; }
      const f = (v) => (v == null ? null : Math.round(v)), d = (v) => (v == null ? null : +v.toFixed(1)), tier = bag.held.filter((n) => !isFinal(n)).sort((x, y) => items.get(y).cost_total - items.get(x).cost_total)[0];
      rows.push([Math.round(t), ...GRADES.map((g) => f(sc[g])), f(sum / w), r.level, r.hp, r.hpMax, r.vim,
        // each grade: now, usual, typical real jungler, then the bar's low and high end:
        // the lowest and highest real jungler at this minute (stretched if his usual is above that)
        ...GRADES.map((g, k) => [d(mine[k]), d(u[k]), d(typical(g, t)), ...ends(g, t, u[k])]),
        [c.k, c.d, c.a], [bag.held.filter(isFinal).length, tier ? (items.get(tier).builds_from?.length ? "advanced" : "basic") : ""]]);
    }
  }
  const mean = [1, 2, 3, 4, 5, 6].map((i) => { const v = rows.map((x) => x[i]).filter((x) => x !== null); return Math.round(v.reduce((a, b) => a + b) / v.length); });
  const cost = (n) => guide.items[n] ?? { cost: items.get(n).cost_total, stats: items.get(n).stats ?? {}, from: items.get(n).builds_from ?? [], effects: [] }, used = new Set([...aims.flatMap((x) => JSON.parse(x[1])[0].map((s) => s[0])), ...aims.flatMap((x) => JSON.parse(x[1])[5]), ...orders.map((o) => o[4]).filter((x) => x?.startsWith("item:")).map((x) => x.slice(5)), ...soon.flatMap((x) => JSON.parse(x[1])).map((x) => x[0]).filter((x) => x.startsWith("item:")).map((x) => x.slice(5))]);
  for (const n of used) for (const p of items.get(n)?.builds_from ?? []) used.add(p); // a Set grows while it is walked: basics come along too
  return { shaper, key: sk, won: recs.some((r) => r.type === "E" && r.kind === "end" && Number(r.fields[0]) === me.team), seconds: rows.at(-1)[0], mean, orders, ranks, spells, spellPlan: SPELLS,
    soon: soon.map(([t, s]) => [t, JSON.parse(s)]), aims: aims.map(([t, s]) => [t, ...JSON.parse(s)]), levels: G.levels, abilities: G.abilities, abilityText: G.ability_text,
    items: Object.fromEntries([...used].map((n) => [n, cost(n)])), rows };
}

const out = process.argv.slice(2).map(grade);
for (const m of out) {
  console.log(`\n${m.shaper} mean ${m.mean} orders ${m.orders.length} ranks ${m.ranks.map((r) => r[1]).join("")} (${m.ranks.length}) no text: ${Object.entries(m.items).filter(([, v]) => !v).map(([k]) => k)}`);
  console.log("plan ", m.levels.join(""));
  for (const t of [300, 600, 1200, 1800]) { const r = m.rows.find((x) => x[0] >= t); console.log(t, r.slice(1, 7).join(" "), JSON.stringify(r.slice(11))); }
  for (const a of m.aims.filter((_, i) => i % 6 === 0)) console.log(a[0], a[1].map((s) => (s[2] ? "*" : "") + s[0] + (s[1] ? "!" : "")).join(" "), "| next", a[2], a[4] + "/" + a[5], a[3]);
  console.log("orders", m.orders.slice(0, 26).map((o) => o[0] + " " + o[2] + "/" + o[3]).join("; "));
  console.log("soon", m.soon.slice(0, 200).filter((_, i) => i % 14 === 0).map((s) => s[0] + ":" + s[1].map((x) => x[1] + "@" + x[2]).join("+")).join("; "));
}
fs.writeFileSync(here("matches.json"), JSON.stringify({ bands: RULES.bands, junglers: people.junglers, matches: out }));
fs.writeFileSync(here("index.html"), fs.readFileSync(here("page.html"), "utf8").replace("/*DATA*/null", () => fs.readFileSync(here("matches.json"), "utf8")));
