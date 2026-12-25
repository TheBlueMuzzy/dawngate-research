// The coach's yardstick: junglers in real, all-human main-server matches (public match pages, no login).
//   node notes/live-coach/wireframe/humans.mjs [matches, 40]   -> writes humans.json: averages only, no names
import fs from "node:fs";
import path from "node:path";
import { buildLine } from "./build.mjs";
const SITE = "https://opendawngate.com/api/site/games", WANT = Number(process.argv[2] ?? 40);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const get = async (u) => { await sleep(1000); const r = await fetch(u); if (!r.ok) throw new Error(`${r.status} ${u}`); return r.json(); };
const picked = [], kinds = {};
let before = null, shown = false;
for (let page = 0; page < 12 && picked.length < WANT; page++) {
  const list = await get(SITE + (before ? `?before=${before}` : ""));
  for (const m of list.matches) {
    const humans = m.seats.filter((s) => !s.bot).length;
    kinds[`${m.kindName}|${m.mode}|humans ${humans}`] = (kinds[`${m.kindName}|${m.mode}|humans ${humans}`] ?? 0) + 1;
    if (humans === 10 && m.durationSec >= 1200 && picked.length < WANT) picked.push(m.id);
  }
  if (!list.more || list.nextBefore === before) break;
  before = list.nextBefore;
}
console.log(kinds, "picked", picked.length);
const builds = []; // the same for the build of junglers the guide covers: worth held / the plan's
const lines = []; // one per human jungler: per minute [vim, creep score, fight score]
const FIGHT = (k, d) => k - d; // the public kill list names no assists
for (const id of picked) {
  const m = (await get(`${SITE}/${id}`)).match, t = m.timeline;
  if (!t) continue;
  const kills = t.events.filter((e) => e.kind === "kill");
  if (!shown) { shown = true; console.log("a kill event:", JSON.stringify(kills.at(-1))); }
  for (const s of m.seats) {
    const line = t.seats.find((x) => (x.seat ?? x.index) === s.seat);
    if (s.roleName !== "Hunter" || s.left || !line) continue;
    const b = buildLine(s.shaper.toLowerCase(), s.purchases, t.sec);
    if (b) builds.push(b);
    lines.push(t.sec.map((sec, i) => {
      const past = kills.filter((e) => e.ms <= sec * 1000), n = (f) => past.filter(f).length;
      return [line.gold[i], line.cs[i], FIGHT(n((e) => e.a === s.seat), n((e) => e.b === s.seat))];
    }));
  }
}
const table = { junglers: lines.length, builders: builds.length, matches: picked.length, minutes: [] };
const quant = (a) => { a.sort((x, y) => x - y); return Array.from({ length: 21 }, (_, i) => { const p = (i / 20) * (a.length - 1), l = Math.floor(p); return +(a[l] + (a[Math.min(l + 1, a.length - 1)] - a[l]) * (p - l)).toFixed(1); }); };
for (let i = 0; ; i++) { // minute i + 1, while at least 20 junglers are still playing
  const now = lines.filter((l) => l[i]);
  if (now.length < 20) break;
  const b = builds.map((l) => l[i]).filter((v) => v != null).sort((x, y) => x - y);
  table.minutes.push({ n: now.length, buildN: b.length, build: b.length >= 5 ? +b[Math.floor(b.length / 2)].toFixed(3) : null, vim: quant(now.map((l) => l[i][0])), farm: quant(now.map((l) => l[i][1])), fights: quant(now.map((l) => l[i][2])) });
}
fs.writeFileSync(path.join(import.meta.dirname, "humans.json"), JSON.stringify(table));
console.log("junglers", table.junglers, "minutes", table.minutes.length);
for (const k of [5, 10, 15, 20, 25, 30]) { const x = table.minutes[k - 1]; if (x) console.log(k + ":00 n", x.n, "vim 25/50/75%", x.vim[5], x.vim[10], x.vim[15], "| cs", x.farm[5], x.farm[10], x.farm[15], "| build", x.build, "of", x.buildN, "| fights", x.fights[5], x.fights[10], x.fights[15]); }
