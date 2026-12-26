// The Live Coach's brain. It is handed a match's recorder lines one by one, live or from a finished recording,
// and works out every 5 seconds what the page shows. It never looks ahead, so both give the same answers.
// Everything Muzzy may want to change is in RULES here and at the top of score.mjs (the grades).
import fs from "node:fs";
import { parseRecord } from "../live_feed/feed.mjs";
import { Advisor, partOf } from "./advisor.mjs";
import { Bag, GRADES, at, guide, isFinal, isItem, itemCount, items, json, kdaScore, lineOf, planFor, secondMinute } from "./build.mjs";
import { LastSeen } from "./seen.mjs";
import { expected, lead, objectiveLead, quant, score, usualBindings, usualFirst, usualWorkers } from "./score.mjs";

const RULES = {
  weights: { items: 20, vim: 20, kda: 20, farm: 20, objectives: 20 },
  newsSeconds: 12, newsWaits: 45, // each piece of news holds the box this long; if it can't get in within this long, it's old
  // when several things happen at once (Muzzy, 2026-12-25: "buy > Wells > parasite > buffs")
  first: ["buy", "well", "parasite", "buff"],
  startItemsUntil: 60, // the box says what to buy first until he bought it or 1:00, then which buff to start at (Muzzy, 2026-12-25)
  firstClearEnds: 480, // after this the first-clear route is over, finished or not
  standSeconds: 20, holdSeconds: 5, // when nothing is new the box holds each suggestion at least this long
  soonSeconds: 120, soonVim: 700, // "Coming up": this many seconds ahead, or this much Vim to go
};
// Muzzy's spell picks, learned at levels 1, 10 and 20 (same as SPELLS in site/src/guide.ts)
const SPELLS = [[1, ["Vanquish"]], [10, ["Blink"]], [20, ["Blitz", "Wither"]]];
const SPELL_NAMES = ["Bastion", "Blink", "Blitz", "Deflect", "Dispel", "Drain", "Exceed", "Stagger", "Stasis", "Tailwind", "Vanquish", "Wither"];
const RANKS = ["Q", "W", "E", "R"];
const ids = json("data/game_ids.json"), nameOf = (v) => v?.name ?? v;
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
    const v = lines.filter((l) => l.length * 60 >= t).map((l) => (l.length > 1 ? secondMinute(GRADES[k], l[0][k], l[1][k], t) : null) ?? at([[0, k === 1 ? 500 : 0], ...l.map((r, i) => [(i + 1) * 60, r[k]])], t));
    return v.length ? v.reduce((a, b) => a + b) / v.length : null;
  });
}

const CAMP = { Fungus: "fungus", Ugger: "ugger", Fish: "fish", Pig: "pig", Boar: "pig" };
const campOf = (k) => { const f = Object.keys(CAMP).find((x) => k.name.includes(x)); return (k.name.includes("Buff") ? "buff-" : "") + (CAMP[f] ?? "fungus"); };
const COLOUR = { fungus: "Blue", fish: "Green", ugger: "Orange", pig: "Money Pigs" }; // his names for them
const colourOf = (k) => campOf(k).replace("buff-", ""), isBuff = (k) => k.name.includes("Buff");
const campSay = (k) => (colourOf(k) === "pig" ? "Money Pigs" : COLOUR[colourOf(k)] + (isBuff(k) ? " buff" : " camp"));
const EVOLVES = [900, 1500]; // Parasite evolves at 15:00 and 25:00
const campsSay = (c) => (c === "pig" ? "Money Pigs" : COLOUR[c] + " camps");

// A camp as the team's minimap shows it: a camp the enemy stole stays up until his team finds out.
// Enemy items and levels go through seen.mjs: only as his team last saw them.
// Everything else the engine reads is public (kills, wells, bindings, the Parasite callout) or his own team's.
export const campAsSeen = (k, team) => (k.icons & (1 << team) ? "A" : k.state === "A" ? "D" : k.state);

// One match. add(line) takes the recorder's lines in order; view() is what the page draws, or null before the first second.
// his(t) = Your Average at second t. style = the playstyle he picked (see planFor).
export function coach(his, style) {
  const seats = [];
  let match = null, ended = false;
  return {
    add(line) {
      const r = parseRecord(line);
      if (!r) return;
      if (r.type === "X") ended = true; // the recorder's last line
      if (r.type === "P") seats.push(r);
      else if (seats.length && r.ms !== undefined) (match ??= start(seats, his, style)).add(r);
    },
    view: () => match?.view() ?? null,
    // Who he plays, known before the match starts: { shaper, key }, or null (not known yet, or no guide for this shaper)
    who: () => { const me = seats.find((s) => !s.bot), shaper = me && nameOf(ids.shapers[me.noun]), key = shaper?.toLowerCase(); return key && hasGuide(key) ? { shaper, key } : null; },
    ended: () => ended,
  };
}

// A shaper the coach can help with: a guide, a build and a tested starting item
const hasGuide = (k) => !!(guide.shapers[k] && guide.builds.shapers[k]?.picked_start && planFor(k));

function start(seats, his, style) {
  const me = seats.find((s) => !s.bot), side = me.team === 1 ? 1 : -1;
  const shaper = nameOf(ids.shapers[me.noun]) ?? "this shaper", sk = shaper.toLowerCase(), plan = planFor(sk, style), G = guide.shapers[sk], start = guide.builds.shapers[sk]?.picked_start;
  // No guide, or no tested starting item (run tools/starting_items.py, then add picked_start to data/suggested_builds.json)
  if (!hasGuide(sk)) return { add() {}, view: () => ({ shaper, noGuide: true, known: Object.keys(guide.shapers).filter(hasGuide).map((k) => k[0].toUpperCase() + k.slice(1)) }) };
  const foes = seats.filter((s) => s.team !== me.team).map((s) => ({ seat: s.seat, team: s.team, name: nameOf(ids.shapers[s.noun]) ?? "An enemy", kills: 0 }));
  const seen = new LastSeen(me.team, foes);
  const bag = new Bag(), taken = [0, 0, 0], wells = {}, bind = {}, camps = {}, ranks = [], c = { k: 0, d: 0, a: 0, cs: 0 };
  let para = { state: "U", since: 0 }, now = null, order = null, cand = null, candSince = 0, wellLocks = {}, next5 = 0, lastSec = -1, lastBuy = "", sc = {}, orderAt = 0, showing = null, bindings = 0, lastColour = null, clearDone = null, workers = {}, won = null, firstBinding = null, theirFirst = false;
  const cleared = new Set();
  const rows = [], orders = [], spells = [], soon = [], aims = [];
  // A spirit well by where it is on the map
  const wellSay = (id) => { const w = wells[id]; return `${Math.abs(w.x) > Math.abs(w.y) ? (w.x > 0 ? "Right" : "Left") : w.y > 0 ? "Top" : "Bottom"} spirit well`; };

  const advisor = new Advisor(sk, plan, foes, bag, start.item);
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
    const pull = (l) => l.length + (l.some(isBuff) ? 2 : 0) - far(l) / 100; // the buffs matter most (Muzzy, 2026-12-25)
    const best = Object.entries(up).sort((a, b) => pull(b[1]) - pull(a[1]))[0];
    if (best) return ["farm", `Clear ${best[1].length > 1 || best[0] === "pig" ? campsSay(best[0]) : campSay(best[1][0])}`, best[1].length > 1 ? `${best[1].length} up${best[1].some(isBuff) ? ", buff too" : ""}` : "It's up", "camp:" + campOf(best[1][0]), 2];
    const back = ours().filter((k) => k.knownMs[me.team] / 1000 > t).sort((a, b) => a.knownMs[me.team] - b.knownMs[me.team])[0];
    return ["farm", "Take the minion waves", back ? `${campSay(back)} back in {${Math.round(back.knownMs[me.team] / 1000)}}` : "Your camps are down", "camp:" + (back ? campOf(back) : "fungus"), 2];
  };
  // News: something just happened. Each piece gets its turn in the box, the most important first.
  const news = [];
  const tell = (kind, t, say) => { if (!news.some((x) => x.say[1] === say[1] && x.say[2] === say[2])) news.push({ kind, at: t, say }); };
  // What his Vim buys at this moment. Selling comes first when his bag is full.
  const buyable = (a) => {
    if (a.swap) return a.swap.ready ? ["buy", `Sell ${a.swap.out}, buy ${a.swap.in}`, a.next ? "Your bag is full" : "A better fit right now", "item:" + a.swap.in] : null;
    if (!a.next) return null;
    if (now.vim >= bag.cost(a.next)) return ["buy", `Buy ${a.next}`, "You have enough Vim", "item:" + a.next];
    const part = partOf(a.next);
    return part && !bag.held.includes(part) && now.vim >= bag.cost(part) ? ["buy", `Buy ${part}`, `Builds into ${a.next}`, "item:" + part] : null;
  };
  // The next thing he can buy, and what it costs him
  const target = (a) => (a.swap ? [a.swap.in, a.swap.cost] : a.next ? (partOf(a.next) && !bag.held.includes(partOf(a.next)) && now.vim < bag.cost(partOf(a.next)) ? [partOf(a.next), bag.cost(partOf(a.next))] : [a.next, bag.cost(a.next)]) : null);
  // When nothing is new: his shopping if he can finish an item, else the first clear, else camps.
  const standing = (t, a, buy) => {
    if (t < RULES.startItemsUntil - RULES.holdSeconds && !bag.held.length) return ["buy", `Buy ${start.item} + ${start.potions} potions`, "Your starting items", "item:" + start.item, 1];
    const goal = target(a);
    if (now.state === "D") return buy ? [...buy, 1] : goal ? ["buy", `Next: ${goal[0]}`, "For when you're back", "item:" + goal[0], 1] : ["buy", "Full build", "Nothing left to buy", "camp:tower", 1];
    if (buy && t > 200 && (a.swap || buy[1] === "Buy " + a.next)) return [...buy, 1];
    return campAdvice(t);
  };
  const limit = (k, level) => (k === "R" ? [6, 11, 16].filter((x) => level >= x).length : Math.min(5, Math.ceil(level / 2)));
  // What to start thinking about: [icon, words, second it happens]
  const ahead = (t, a) => {
    const out = [], add = (icon, say, when) => { if (when > t && when - t <= RULES.soonSeconds) out.push([icon, say, Math.round(when)]); };
    const goal = target(a);
    if (goal && goal[1] > now.vim && goal[1] - now.vim <= RULES.soonVim) out.push(["item:" + goal[0], goal[0], 0, goal[1]]); // Vim to go: a time would be a guess
    if (para.state === "U" && t < 300) add("camp:parasite", "Parasite spawns", 300);
    if (para.died != null && para.state !== "A") add("camp:parasite", "Parasite spawns", para.died + 300);
    if (para.state === "A") for (const when of EVOLVES) add("camp:parasite", "Parasite evolves", when);
    const opens = Object.entries(wells).filter(([, w]) => w.locked === "1").map(([id]) => [id, wellLocks[id] ?? 900]).sort((x, y) => x[1] - y[1]);
    if (t < 900) add("camp:well", "Spirit wells unlock", 900);
    else for (const [id, when] of opens) add("camp:well", wellSay(id) + " unlocks", when);
    for (const k of ours()) if (k.state !== "A" && (isBuff(k) || colourOf(k) === "pig") && k.knownMs[me.team]) add("camp:" + campOf(k), `${campSay(k)} back`, k.knownMs[me.team] / 1000);
    return out.sort((x, y) => x[2] - y[2]).filter((x, i, all) => all.findIndex((y) => y[1] === x[1]) === i).slice(0, 3);
  };

  const add = (r) => {
    if (r.type === "K") r = { ...r, state: campAsSeen(r, me.team) };
    const t = r.ms / 1000;
    if (r.type === "E" && r.kind === "end") won = Number(r.fields[0]) === me.team;
    if (r.type === "E" && r.kind === "kill") {
      if (r.killer === me.seat) advisor.me.kills = ++c.k;
      if (r.victim === me.seat) c.d++;
      if (r.assists.includes(me.seat)) c.a++;
      const f = foes.find((x) => x.seat === r.killer); if (f) { f.kills++; if (r.victim === me.seat) f.onMe = (f.onMe ?? 0) + 1; }
    } else if (r.type === "E" && r.kind === "death") {
      if (r.fields[0] === "Objectives" && r.fields[1] === "8") taken[seats.find((p) => p.seat === Number(r.fields[3]))?.team ?? 0]++; // 8 = Parasite; the Vim agrees
      if (Number(r.fields[3]) === me.seat && ["Jungle", "Minions"].includes(r.fields[0]) && ["0", "1", "3"].includes(r.fields[1])) c.cs++;
    } else if (r.type === "E" && r.kind === "item" && r.seat === me.seat && r.result === "done") {
      const n = nameOf(ids.items[r.item]);
      if (SPELL_NAMES.includes(n) && r.action === "purchase") spells.push([Math.round(t), n]);
      if (isItem(n)) { if (r.action === "purchase") { bag.buy(n); advisor.bought(n, t); } else if (r.action === "sell") { bag.drop(n); advisor.sold(n, t); } }
    } else if (r.type === "E" && r.kind === "item" && r.result === "done" && foes.some((f) => f.seat === r.seat)) {
      const n = nameOf(ids.items[r.item]);
      if (isItem(n)) seen.item(r.seat, r.ms, r.action, n);
    } else if (r.type === "K") {
      const was = camps[r.camp]?.state, mine = (r.x + r.y) * side < 20;
      camps[r.camp] = r;
      if (mine && was && was !== "A" && r.state === "A" && t > 95) { if (isBuff(r) || colourOf(r) === "pig") tell("buff", t, ["farm", `${campSay(r)} up`, "On your side", "camp:" + campOf(r)]); }
      if (mine && was === "A" && r.state !== "A") {
        cleared.add(r.camp);
        if (now && Math.hypot(r.x - now.x, r.y - now.y) < 60) lastColour = colourOf(r);
        if (clearDone === null && t < RULES.firstClearEnds && route().every((c) => cleared.has(c))) clearDone = t;
      }
    }
    else if (r.type === "O") {
      // Evolving takes it off the map for a few seconds (A, U, A): that is not a new Parasite
      if (r.state === "D") para = { state: "D", died: para.died ?? t, up: false };
      else if (r.state === "A") {
        if (!para.up) tell("parasite", t, ["go", "Parasite has spawned", "It's on the map", "camp:parasite"]);
        else if (para.state === "U") tell("parasite", t, ["go", "Parasite has evolved", "It's stronger now", "camp:parasite"]);
        para = { state: "A", died: null, up: true };
      } else para.state = "U";
    } else if (r.type === "Q") {
      const w = wells[r.well];
      if (w && w.owner !== r.owner) { taken[r.owner]++; wellLocks[r.well] = t + 240; }
      wells[r.well] = { owner: r.owner, locked: r.locked, x: r.x, y: r.y };
      if (w?.locked === "1" && r.locked === "0") { if (t < 910) tell("well", t, ["go", "Spirit wells unlocked", "All four can be taken", "camp:well"]); else tell("well", t, ["go", `${wellSay(r.well)} unlocked`, "It can be taken again", "camp:well"]); }
    } else if (r.type === "T" && r.fields[2] === "B") {
      const [id, team, , state] = r.fields;
      if (bind[id]?.state === "A" && state !== "A") { taken[3 - team]++; if (Number(team) === me.team) theirFirst = true; else { firstBinding ??= t; bindings++; } }
      bind[id] = { team: Number(team), state };
    } else if (r.type === "C" && r.seat === me.seat && r.kind === "rankup" && now) {
      const k = RANKS[Number(r.slot) - 3], have = ranks.filter((x) => x[1] === k).length; // slots 3-6 = Q W E R
      if (k && have < limit(k, now.level) && ranks.length < now.level - Math.floor(now.level / 10)) ranks.push([Math.round(t), k]); // the game refuses the rest
    } else if (r.type === "U") {
      if (r.ms !== workers.ms) workers = { ms: r.ms, n: 0, last: workers.n ?? 0 };
      if (r.kind === "W" && r.team === me.team) workers.n++;
    } else if (r.type === "S" && r.seat !== me.seat) seen.look(r);
    else if (r.type === "S") {
      now = r;
      const sec = Math.floor(t);
      if (sec === lastSec || Object.keys(camps).length < 20) return; // the camp list comes a moment after the first snapshot
      lastSec = sec;
      const mine = [itemCount(bag.held), r.vimTotal, kdaScore(c.k, c.d, c.a), c.cs, taken[me.team]];
      const objectives = { taken: taken[me.team], workers: Math.max(workers.n ?? 0, workers.last ?? 0), first: firstBinding, theyHaveFirst: theirFirst };
      const oz = objectiveLead(objectives, t);
      sc = Object.fromEntries(GRADES.map((g, k) => [g, score(g === "objectives" ? oz : lead(g, mine[k], t))]));
      const a = advisor.look(t, r.vim), buy = buyable(a), show = (o, isNews) => { order = o[1] + o[2]; orderAt = t; showing = isNews ? o : null; orders.push([Math.round(t), ...o]); };
      if (buy && buy[1] !== lastBuy && t > 200) tell("buy", t, buy);
      lastBuy = buy?.[1] ?? "";
      // shopping news is over the moment he bought it; dead, only shopping counts
      for (let i = news.length - 1; i >= 0; i--) if (t - news[i].at > RULES.newsWaits || (news[i].kind === "buy" && news[i].say[1] !== lastBuy)) news.splice(i, 1);
      const over = orders.at(-1)?.[1] === "buy" && t > RULES.startItemsUntil && /^(Buy|Sell) /.test(orders.at(-1)[2]) && orders.at(-1)[2] !== lastBuy;
      if (!showing || over || t - orderAt >= RULES.newsSeconds) {
        const turn = news.filter((x) => r.state !== "D" || x.kind === "buy").sort((x, y) => RULES.first.indexOf(x.kind) - RULES.first.indexOf(y.kind) || x.at - y.at)[0];
        if (turn) { news.splice(news.indexOf(turn), 1); if (turn.say[1] + turn.say[2] !== order) show(turn.say, true); }
        else {
          const o = standing(t, a, buy), id = o[1] + o[2];
          if (id !== cand) { cand = id; candSince = t; }
          const changesKind = orders.length && !showing && !over && o[0] !== orders.at(-1)[1] && r.state !== "D" && t > 200;
          if (id !== order && (order === null || showing || over || r.state === "D" || t - (changesKind ? orderAt : candSince) >= (changesKind ? RULES.standSeconds : RULES.holdSeconds))) show(o, false);
          else if (showing) showing = null;
        }
      }
      if (t < next5) return;
      next5 += 5;
      const s = JSON.stringify(ahead(t, a)); if (s !== soon.at(-1)?.[1]) soon.push([Math.round(t), s]);
      const part = a.next ? [items.get(a.next).cost_total - bag.cost(a.next), items.get(a.next).cost_total] : [0, 0];
      const view = JSON.stringify([a.slots.map((x) => [x.n, x.core, x.own]), a.next, a.why, part[0], part[1], bag.held.filter((n) => !isFinal(n)), a.swap && [a.swap.out, a.swap.in, a.swap.cost]]);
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
        [objectives.taken, d(expected("objectives", t)), objectives.workers, Math.round(usualWorkers(t)), firstBinding && Math.round(firstBinding), usualFirst, bindings, d(usualBindings(t))]]);
    }
  };
  const view = () => {
    if (!rows.length) return null;
    const mean = [1, 2, 3, 4, 5, 6].map((i) => { const v = rows.map((x) => x[i]).filter((x) => x !== null); return Math.round(v.reduce((a, b) => a + b) / v.length); });
    const cost = (n) => guide.items[n] ?? { cost: items.get(n).cost_total, stats: items.get(n).stats ?? {}, from: items.get(n).builds_from ?? [], effects: [] }, used = new Set([...aims.flatMap((x) => JSON.parse(x[1])[0].map((s) => s[0])), ...aims.flatMap((x) => JSON.parse(x[1])[5]), ...aims.flatMap((x) => JSON.parse(x[1])[6]?.slice(0, 2) ?? []), ...orders.map((o) => o[4]).filter((x) => x?.startsWith("item:")).map((x) => x.slice(5)), ...soon.flatMap((x) => JSON.parse(x[1])).map((x) => x[0]).filter((x) => x.startsWith("item:")).map((x) => x.slice(5))]);
    for (const n of used) for (const p of items.get(n)?.builds_from ?? []) used.add(p); // a Set grows while it is walked: basics come along too
    return { shaper, key: sk, style: plan.style, won, seconds: rows.at(-1)[0], mean, orders, ranks, spells, spellPlan: SPELLS,
      soon: soon.map(([t, s]) => [t, JSON.parse(s)]), aims: aims.map(([t, s]) => [t, ...JSON.parse(s)]), levels: G.levels, abilities: G.abilities, abilityText: G.ability_text,
      items: Object.fromEntries([...used].map((n) => [n, cost(n)])), rows };
  };
  return { add, view };
}
