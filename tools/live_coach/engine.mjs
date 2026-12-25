// The Live Coach's brain. It is handed a match's recorder lines one by one, live or from a finished recording,
// and works out every 5 seconds what the page shows. It never looks ahead, so both give the same answers.
// Everything Muzzy may want to change is in RULES here and at the top of score.mjs (the grades).
import fs from "node:fs";
import path from "node:path";
import { parseRecord, visibleTo } from "../live_feed/feed.mjs";
import { Bag, GRADES, ROOT, at, guide, isFinal, isItem, itemCount, items, json, kdaScore, lineOf, planFor } from "./build.mjs";
import { expected, lead, objectiveLead, quant, score, usualFirst, usualWorkers } from "./score.mjs";

const RULES = {
  weights: { items: 20, vim: 20, kda: 20, farm: 20, objectives: 20 },
  eventSeconds: 45, buffSeconds: 20, // how long "Take Parasite" / "Take a spirit well" stay as news; "X buff up" and "Buy <part>"
  startItemsUntil: 60, // the box says what to buy first until 1:00, then which buff to start at (Muzzy, 2026-12-25)
  firstClearEnds: 480, // after this the first-clear route is over, finished or not
  gankHealth: 0.6, killHealth: 0.35, killNear: 120, laneWidth: 25, // gank an enemy the team sees in a lane: hurt or on our half; news when nearly dead and close
  standSeconds: 20, // when nothing new happens the box holds each suggestion at least this long
  sellGain: 300, // "Sell X for Y" only when Y is worth at least this much Vim more to him
  holdSeconds: 5, soonSeconds: 120,
  magicTeam: 0.6, physicalTeam: 0.4, // share of the enemy team's damage that is magic, counting kills
};
// Muzzy's spell picks, learned at levels 1, 10 and 20 (same as SPELLS in site/src/guide.ts)
const SPELLS = [[1, ["Vanquish"]], [10, ["Blink"]], [20, ["Blitz", "Wither"]]];
const SPELL_NAMES = ["Bastion", "Blink", "Blitz", "Deflect", "Dispel", "Drain", "Exceed", "Stagger", "Stasis", "Tailwind", "Vanquish", "Wither"];
const RANKS = ["Q", "W", "E", "R"];
const ids = json("data/game_ids.json"), nameOf = (v) => v?.name ?? v;
const threat = json("results/coach_threat.json").profiles;
const ends = (what, t, usual) => { const e = expected(what, t), room = { items: 0.5, vim: 200, kda: 3, farm: 10, objectives: 2 }[what]; return [Math.max(what === "kda" ? -99 : 0, Math.min(quant(what, 0, t), e - room)), Math.max(quant(what, 20, t), e + room, (usual ?? 0) * 1.08)].map((v) => +v.toFixed(1)); };
// Your Average = his own finished matches, minute by minute: a line per match, [the five numbers] per minute.
// pageLines: from public match pages. viewLine: from a match this coach followed.
export function pageLines(files) {
  return files.filter((f) => fs.existsSync(f)).map((f) => JSON.parse(fs.readFileSync(f, "utf8")).match).map((m) => lineOf(m, m.seats.find((x) => x.roleName === "Hunter" && !x.bot)));
}
export const viewLine = (v) => Array.from({ length: Math.floor(v.seconds / 60) }, (_, i) => {
  const r = v.rows.findLast((x) => x[0] <= (i + 1) * 60);
  return [r[11][0], r[12][0], r[13][0], r[14][0], r[18][0]]; // items, Vim, KDA, farm, objectives taken
});
export function usual(lines) {
  return (t) => GRADES.map((_, k) => {
    const v = lines.filter((l) => l.length * 60 >= t).map((l) => at([[0, k === 1 ? 500 : 0], ...l.map((r, i) => [(i + 1) * 60, r[k]])], t));
    return v.length ? v.reduce((a, b) => a + b) / v.length : null;
  });
}

const CAMP = { Fungus: "fungus", Ugger: "ugger", Fish: "fish", Pig: "pig", Boar: "pig" };
const campOf = (k) => { const f = Object.keys(CAMP).find((x) => k.name.includes(x)); return (k.name.includes("Buff") ? "buff-" : "") + (CAMP[f] ?? "fungus"); };
const COLOUR = { fungus: "Blue", fish: "Green", ugger: "Orange", pig: "Money Pigs" }; // his names for them
const colourOf = (k) => campOf(k).replace("buff-", ""), isBuff = (k) => k.name.includes("Buff");
const campSay = (k) => (colourOf(k) === "pig" ? "Money Pigs" : COLOUR[colourOf(k)] + (isBuff(k) ? " buff" : " camp"));
const campsSay = (c) => (c === "pig" ? "Money Pigs" : COLOUR[c] + " camps");

const faceOf = (n) => { const k = n.toLowerCase().replace(/[^a-z]+/g, "-"); return fs.existsSync(path.join(ROOT, "site/public/img/portraits", k + ".png")) ? "face:" + k : "camp:tower"; };

// A camp as the team's minimap shows it: a camp the enemy stole stays up until his team finds out.
// Everything else the engine reads is public (kills, wells, bindings, the Parasite callout), his own team's, or checked by visibleTo.
export const campAsSeen = (k, team) => (k.icons & (1 << team) ? "A" : k.state === "A" ? "D" : k.state);

// One match. add(line) takes the recorder's lines in order; view() is what the page draws, or null before the first second.
// his(t) = Your Average at second t.
export function coach(his) {
  const seats = [];
  let match = null, ended = false;
  return {
    add(line) {
      const r = parseRecord(line);
      if (!r) return;
      if (r.type === "X") ended = true; // the recorder's last line
      if (r.type === "P") seats.push(r);
      else if (seats.length && r.ms !== undefined) (match ??= start(seats, his)).add(r);
    },
    view: () => match?.view() ?? null,
    ended: () => ended,
  };
}

function start(seats, his) {
  const me = seats.find((s) => !s.bot), side = me.team === 1 ? 1 : -1;
  const shaper = nameOf(ids.shapers[me.noun]) ?? "this shaper", sk = shaper.toLowerCase(), plan = planFor(sk), G = guide.shapers[sk], start = guide.builds.shapers[sk]?.picked_start;
  // No guide, or no tested starting item (run tools/starting_items.py, then add picked_start to data/suggested_builds.json)
  if (!plan || !G || !start) return { add() {}, view: () => ({ shaper, noGuide: true, known: Object.keys(guide.shapers).filter((k) => guide.builds.shapers[k]?.picked_start && planFor(k)).map((k) => k[0].toUpperCase() + k.slice(1)) }) };
  const foes = seats.filter((s) => s.team !== me.team).map((s) => ({ seat: s.seat, team: s.team, name: nameOf(ids.shapers[s.noun]) ?? "An enemy", kills: 0 }));
  const bag = new Bag(), taken = [0, 0, 0], wells = {}, bind = {}, camps = {}, ranks = [], c = { k: 0, d: 0, a: 0, cs: 0 };
  let para = { state: "U", since: 0 }, now = null, order = null, cand = null, candSince = 0, wellLocks = {}, next5 = 0, lastSec = -1, wellOpen = null, buffUp = null, partSince = null, sc = {}, orderAt = 0, standing = false, lastColour = null, clearDone = null, campsBack = null, workers = {}, won = null, firstBinding = null, theirFirst = false;
  const lanes = {}, seen = {}, cleared = new Set();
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
  const ours = () => Object.values(camps).filter((k) => (k.x + k.y) * side < 20);
  // The guide's first clear for this shaper, as the recording's camps. The guide is drawn for the bottom-left side; the other side is its mirror.
  let routeCamps = null;
  const route = () => (routeCamps ??= G.route.map((id) => { const c = guide.camps.find((x) => x.id === id), x = (c.x - 360) * 0.7315 * side, y = (360 - c.y) * 0.7315 * side; return Object.values(camps).sort((a, b) => Math.hypot(a.x - x, a.y - y) - Math.hypot(b.x - x, b.y - y))[0].camp; }));
  // Which camps to clear. It suggests the guide's order and goes along when he plays another one: the colour he is on first, then the route.
  const campAdvice = (t) => {
    if (t < 90) return ["farm", `Start at ${campSay(camps[route()[0]])}`, "Camps open in {90}", "camp:" + campOf(camps[route()[0]]), 2];
    const left = clearDone === null && t < RULES.firstClearEnds ? route().filter((c) => !cleared.has(c)).map((c) => camps[c]).filter((k) => k.state === "A") : [];
    if (left.length) {
      const first = left.find((k) => colourOf(k) === lastColour) ?? left[0], c = colourOf(first), same = left.filter((k) => colourOf(k) === c);
      const from = left.indexOf(first), split = c !== lastColour && same.some((k) => left.slice(from, left.indexOf(k)).some((x) => colourOf(x) !== c)); // the route leaves this colour and comes back
      if (cleared.size === 0) return ["farm", `Start at ${campSay(first)}`, "Camps are up", "camp:" + campOf(first), 2];
      return same.length === 1 || split ? ["farm", `Clear ${campSay(first)}`, "Next on your first clear", "camp:" + campOf(first), 2] : ["farm", `Clear ${campsSay(c)}`, `${same.length} left${same.some(isBuff) ? ", buff too" : ""}`, "camp:" + campOf(first), 2];
    }
    const up = {};
    for (const k of ours()) if (k.state === "A") (up[colourOf(k)] ??= []).push(k);
    const far = (l) => Math.min(...l.map((k) => Math.hypot(k.x - now.x, k.y - now.y)));
    const best = Object.entries(up).sort((a, b) => b[1].length - far(b[1]) / 100 - (a[1].length - far(a[1]) / 100))[0];
    if (best) return ["farm", `Clear ${best[1].length > 1 || best[0] === "pig" ? campsSay(best[0]) : campSay(best[1][0])}`, best[1].length > 1 ? `${best[1].length} up` : "It's up", "camp:" + campOf(best[1][0]), 2];
    const back = ours().filter((k) => k.knownMs[me.team] / 1000 > t).sort((a, b) => a.knownMs[me.team] - b.knownMs[me.team])[0];
    return ["farm", "Take the minion waves", back ? `${campSay(back)} back in {${Math.round(back.knownMs[me.team] / 1000)}}` : "Your camps are down", "camp:" + (back ? campOf(back) : "fungus"), 2];
  };
  // An enemy in a lane who can be ganked. Only enemies his team can see right now (fair view).
  const laneOf = (p) => Object.keys(lanes).find((l) => lanes[l].some((q, i, all) => { if (!i) return false; const a = all[i - 1], vx = q[0] - a[0], vy = q[1] - a[1], k = Math.max(0, Math.min(1, ((p.x - a[0]) * vx + (p.y - a[1]) * vy) / (vx * vx + vy * vy))); return Math.hypot(p.x - a[0] - k * vx, p.y - a[1] - k * vy) < RULES.laneWidth; }));
  const gank = () => foes.map((f) => ({ ...f, p: seen[f.seat] })).filter((f) => f.p && f.p.state !== "D" && f.p.hp > 0 && visibleTo(me.team, f.team, f.p.seenBy)).map((f) => ({ ...f, lane: laneOf(f.p), health: f.p.hp / f.p.hpMax, pushed: (f.p.x + f.p.y) * side < 0, far: Math.hypot(f.p.x - now.x, f.p.y - now.y) }))
    .filter((f) => f.lane && (f.health < RULES.gankHealth || f.pushed)).sort((a, b) => a.health - (a.pushed ? 0.3 : 0) - (b.health - (b.pushed ? 0.3 : 0)))[0];
  const gankSay = (g) => ["fight", `Gank ${g.lane === "1" ? "top" : "bottom"}`, g.health < RULES.gankHealth ? `${g.name} is hurt` : `${g.name} is pushed up`, faceOf(g.name)];
  // First what's new (his picks, 2026-12-25). Then there is always something to do (his words): whichever of
  // Farm, Objectives and KDA grades lowest right now, if it can be done.
  const step = (t, a) => {
    if (t < RULES.startItemsUntil - RULES.holdSeconds) return ["buy", `Buy ${start.item} + ${start.potions} potions`, "Your starting items", "item:" + start.item];
    if (para.state === "A" && t - para.since < RULES.eventSeconds) return ["go", "Take Parasite", "It just came up", "camp:parasite"];
    if (wellOpen !== null && t - wellOpen < RULES.eventSeconds) return ["go", "Take a spirit well", "Just unlocked", "camp:well"];
    if (clearDone !== null && t - clearDone < RULES.standSeconds) {
      if (G.end === "back") return ["buy", "Go back and shop", "First clear done", a.next ? "item:" + a.next : "camp:tower"];
      return ["fight", `Gank ${(G.lane === "lane-top") === (side === 1) ? "top" : "bottom"}`, "First clear done", "camp:tower"];
    }
    const g = gank();
    if (g && g.health < RULES.killHealth && g.far < RULES.killNear && now.state !== "D") return gankSay(g);
    const swap = sellFor(t, a);
    if (swap) return ["buy", `Sell ${swap[0]} for ${swap[1]}`, "Worth more to you now", "item:" + swap[1]];
    if (a.next && t > 200) {
      const part = items.get(a.next).builds_from?.[0];
      if (now.vim >= bag.cost(a.next)) return ["buy", `Buy ${a.next}`, `You have ${Math.floor(now.vim).toLocaleString("en-US")} Vim`, "item:" + a.next];
      if (!part || bag.held.includes(part) || now.vim < bag.cost(part)) partSince = null;
      else { partSince ??= t; if (t - partSince < RULES.buffSeconds) return ["buy", `Buy ${part}`, `Builds into ${a.next}`, "item:" + part]; }
    }
    if (clearDone === null && t < RULES.firstClearEnds && route().some((c) => camps[c].state === "A" && !cleared.has(c))) return campAdvice(t); // the first clear comes before everything that can wait
    if (buffUp && t - buffUp[1] < RULES.buffSeconds) return ["farm", `${buffUp[0]} up`, "On your side", "camp:" + buffUp[2]];
    if (campsBack && t - campsBack[1] < RULES.buffSeconds) return ["farm", `${campsSay(campsBack[0])} are back`, "On your side", "camp:" + campsBack[0]];
    const enemyWell = Object.values(wells).some((w) => w.owner !== me.team && w.locked === "0"), enemyBinding = Object.values(bind).some((b) => b.team !== me.team && b.state === "A");
    const farm = campAdvice(t);
    const can = {
      objectives: para.state === "A" ? ["go", "Take Parasite", "It's still up", "camp:parasite", 1] : enemyWell ? ["go", "Take a spirit well", "They hold one that's unlocked", "camp:well", 1] : enemyBinding && t > 300 ? ["go", "Take a binding", `Your team has ${taken[me.team]} objective${taken[me.team] === 1 ? "" : "s"}`, "camp:tower", 1] : null,
      kda: g ? [...gankSay(g), 1] : null, farm,
    };
    return t < 240 ? farm : can[Object.keys(can).filter((k) => can[k]).sort((x, y) => sc[x] - sc[y])[0]];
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
    for (const k of ours()) if (k.state !== "A" && (isBuff(k) || colourOf(k) === "pig") && k.knownMs[me.team]) add("camp:" + campOf(k), `${campSay(k)} back`, k.knownMs[me.team] / 1000);
    // a colour is back when a second small camp of it stands again
    for (const c of ["fungus", "fish", "ugger"]) { const small = ours().filter((k) => !isBuff(k) && colourOf(k) === c), when = small.map((k) => (k.state === "A" ? 0 : (k.knownMs[me.team] || 1e9) / 1000)).sort((x, y) => x - y)[1]; if (when) add("camp:" + c, `${campsSay(c)} back`, when); }
    return out.sort((x, y) => x[2] - y[2]).filter((x, i, all) => all.findIndex((y) => y[1] === x[1]) === i).slice(0, 3);
  };

  const add = (r) => {
    if (r.type === "K") r = { ...r, state: campAsSeen(r, me.team) };
    const t = r.ms / 1000;
    if (r.type === "E" && r.kind === "end") won = Number(r.fields[0]) === me.team;
    if (r.type === "E" && r.kind === "kill") {
      if (r.killer === me.seat) c.k++;
      if (r.victim === me.seat) c.d++;
      if (r.assists.includes(me.seat)) c.a++;
      const f = foes.find((x) => x.seat === r.killer); if (f) f.kills++;
    } else if (r.type === "L") lanes[r.fields[0]] = r.fields[1].split(";").map((p) => p.split(",").map(Number));
    else if (r.type === "E" && r.kind === "death") {
      if (r.fields[0] === "Objectives" && r.fields[1] === "8") taken[seats.find((p) => p.seat === Number(r.fields[3]))?.team ?? 0]++; // 8 = Parasite; the Vim agrees
      if (Number(r.fields[3]) === me.seat && ["Jungle", "Minions"].includes(r.fields[0]) && ["0", "1", "3"].includes(r.fields[1])) c.cs++;
    } else if (r.type === "E" && r.kind === "item" && r.seat === me.seat && r.result === "done") {
      const n = nameOf(ids.items[r.item]);
      if (SPELL_NAMES.includes(n) && r.action === "purchase") spells.push([Math.round(t), n]);
      if (isItem(n)) { if (r.action === "purchase") bag.buy(n); else if (r.action === "sell") bag.drop(n); }
    } else if (r.type === "K") {
      const was = camps[r.camp]?.state, mine = (r.x + r.y) * side < 20, up = () => ours().filter((k) => !isBuff(k) && colourOf(k) === colourOf(r) && k.state === "A").length;
      const before = mine ? up() : 0;
      camps[r.camp] = r;
      if (mine && was && was !== "A" && r.state === "A" && t > 95) { if (isBuff(r)) buffUp = [campSay(r), t, campOf(r)]; else if (before === 1 && up() === 2) campsBack = [colourOf(r), t]; }
      if (mine && was === "A" && r.state !== "A") {
        cleared.add(r.camp);
        if (now && Math.hypot(r.x - now.x, r.y - now.y) < 60) lastColour = colourOf(r);
        if (clearDone === null && t < RULES.firstClearEnds && route().every((c) => cleared.has(c))) clearDone = t;
      }
    }
    else if (r.type === "O") {
      if (r.state === "D" && para.state === "A") para.died = t;
      if (r.state !== para.state) para = { ...para, state: r.state, since: t };
    } else if (r.type === "Q") {
      const w = wells[r.well];
      if (w && w.owner !== r.owner) { taken[r.owner]++; wellLocks[r.well] = t + 240; }
      if (w?.locked === "1" && r.locked === "0" && r.owner !== me.team) wellOpen = t;
      wells[r.well] = { owner: r.owner, locked: r.locked };
    } else if (r.type === "T" && r.fields[2] === "B") {
      const [id, team, , state] = r.fields;
      if (bind[id]?.state === "A" && state !== "A") { taken[3 - team]++; if (Number(team) === me.team) theirFirst = true; else firstBinding ??= t; }
      bind[id] = { team: Number(team), state };
    } else if (r.type === "C" && r.seat === me.seat && r.kind === "rankup" && now) {
      const k = RANKS[Number(r.slot) - 3], have = ranks.filter((x) => x[1] === k).length; // slots 3-6 = Q W E R
      if (k && have < limit(k, now.level) && ranks.length < now.level - Math.floor(now.level / 10)) ranks.push([Math.round(t), k]); // the game refuses the rest
    } else if (r.type === "U") {
      if (r.ms !== workers.ms) workers = { ms: r.ms, n: 0, last: workers.n ?? 0 };
      if (r.kind === "W" && r.team === me.team) workers.n++;
    } else if (r.type === "S" && r.seat !== me.seat) seen[r.seat] = r;
    else if (r.type === "S") {
      now = r;
      const sec = Math.floor(t);
      if (sec === lastSec || Object.keys(camps).length < 20) return; // the camp list comes a moment after the first snapshot
      lastSec = sec;
      const mine = [itemCount(bag.held), r.vimTotal, kdaScore(c.k, c.d, c.a), c.cs, taken[me.team]];
      const objectives = { taken: taken[me.team], workers: Math.max(workers.n ?? 0, workers.last ?? 0), first: firstBinding, theyHaveFirst: theirFirst };
      const oz = objectiveLead(objectives, t);
      sc = Object.fromEntries(GRADES.map((g, k) => [g, score(g === "objectives" ? oz : lead(g, mine[k], t))]));
      const a = aim(t), o = step(t, a), id = o[1] + (o[4] === 2 ? o[2] : o[2].replace(/[0-9,]+/, ""));
      if (id !== cand) { cand = id; candSince = t; }
      const ready = standing && o[4] && o[0] !== orders.at(-1)[1] ? t - orderAt >= RULES.standSeconds : t - candSince >= (order === null ? 0 : RULES.holdSeconds);
      if (id !== order && ready) { order = id; orderAt = t; standing = !!o[4]; orders.push([Math.round(t), ...o]); }
      if (t < next5) return;
      next5 += 5;
      recent.push([t, r.vimTotal]); if (recent.length > 24) recent.shift();
      const s = JSON.stringify(ahead(t, a)); if (s !== soon.at(-1)?.[1]) soon.push([Math.round(t), s]);
      const part = a.next ? [items.get(a.next).cost_total - bag.cost(a.next), items.get(a.next).cost_total] : [0, 0];
      const view = JSON.stringify([a.slots.map((x) => [x.n, x.core, x.own]), a.next, a.why, part[0], part[1], bag.held.filter((n) => !isFinal(n))]);
      if (view !== aims.at(-1)?.[1]) aims.push([Math.round(t), view]);
      const u = his(t);
      let sum = 0, w = 0;
      for (const [k, v] of Object.entries(sc)) if (v !== null) { sum += v * RULES.weights[k]; w += RULES.weights[k]; }
      const f = (v) => (v == null ? null : Math.round(v)), d = (v) => (v == null ? null : +v.toFixed(1)), tier = bag.held.filter((n) => !isFinal(n)).sort((x, y) => items.get(y).cost_total - items.get(x).cost_total)[0];
      rows.push([Math.round(t), ...GRADES.map((g) => f(sc[g])), f(sum / w), r.level, r.hp, r.hpMax, r.vim,
        // each grade: now, usual, typical real jungler, then the bar's low and high end:
        // the lowest and highest real jungler at this minute (stretched if his usual is above that)
        ...GRADES.map((g, k) => [d(mine[k]), d(u[k]), d(expected(g, t)), ...ends(g, t, u[k])]).slice(0, 4),
        // Objectives is three leads added up, so its bar shows the lead itself: 0 = usual
        [d(oz), d(0.6 * lead("objectives", u[4] ?? 0, t)), 0, -2.5, 2.5],
        [c.k, c.d, c.a], [bag.held.filter(isFinal).length, tier ? (items.get(tier).builds_from?.length ? "advanced" : "basic") : ""],
        [objectives.taken, d(expected("objectives", t)), objectives.workers, Math.round(usualWorkers(t)), firstBinding && Math.round(firstBinding), usualFirst]]);
    }
  };
  const view = () => {
    if (!rows.length) return null;
    const mean = [1, 2, 3, 4, 5, 6].map((i) => { const v = rows.map((x) => x[i]).filter((x) => x !== null); return Math.round(v.reduce((a, b) => a + b) / v.length); });
    const cost = (n) => guide.items[n] ?? { cost: items.get(n).cost_total, stats: items.get(n).stats ?? {}, from: items.get(n).builds_from ?? [], effects: [] }, used = new Set([...aims.flatMap((x) => JSON.parse(x[1])[0].map((s) => s[0])), ...aims.flatMap((x) => JSON.parse(x[1])[5]), ...orders.map((o) => o[4]).filter((x) => x?.startsWith("item:")).map((x) => x.slice(5)), ...soon.flatMap((x) => JSON.parse(x[1])).map((x) => x[0]).filter((x) => x.startsWith("item:")).map((x) => x.slice(5))]);
    for (const n of used) for (const p of items.get(n)?.builds_from ?? []) used.add(p); // a Set grows while it is walked: basics come along too
    return { shaper, key: sk, won, seconds: rows.at(-1)[0], mean, orders, ranks, spells, spellPlan: SPELLS,
      soon: soon.map(([t, s]) => [t, JSON.parse(s)]), aims: aims.map(([t, s]) => [t, ...JSON.parse(s)]), levels: G.levels, abilities: G.abilities, abilityText: G.ability_text,
      items: Object.fromEntries([...used].map((n) => [n, cost(n)])), rows };
  };
  return { add, view };
}
