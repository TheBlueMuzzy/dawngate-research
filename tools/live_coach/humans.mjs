// The coach's yardstick: junglers in real, all-human main-server matches (public match pages, no login).
//   node tools/live_coach/humans.mjs [matches, 40]   -> writes humans.json: numbers only, no names
// Match pages are kept in results/live_feed/pages/ (git-ignored), so a second run only fetches new ones.
import fs from "node:fs";
import path from "node:path";
import { GRADES, ROOT, lineOf } from "./build.mjs";
const SITE = "https://opendawngate.com/api/site/games", WANT = Number(process.argv[2] ?? 40);
const KEEP = path.join(ROOT, "results/live_feed/pages");
fs.mkdirSync(KEEP, { recursive: true });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const get = async (u) => { await sleep(1000); const r = await fetch(u); if (!r.ok) throw new Error(`${r.status} ${u}`); return r.json(); };
const page = async (id) => {
  const f = path.join(KEEP, `${id}.json`);
  if (!fs.existsSync(f)) fs.writeFileSync(f, JSON.stringify(await get(`${SITE}/${id}`)));
  return JSON.parse(fs.readFileSync(f, "utf8")).match;
};
const picked = [];
let before = null;
for (let n = 0; n < 12 && picked.length < WANT; n++) {
  const list = await get(SITE + (before ? `?before=${before}` : ""));
  for (const m of list.matches) if (m.seats.filter((s) => !s.bot).length === 10 && m.durationSec >= 1200 && picked.length < WANT) picked.push(m.id);
  if (!list.more || list.nextBefore === before) break;
  before = list.nextBefore;
}
const lines = []; // one per human jungler: per minute, one number for each grade
for (const id of picked) {
  const m = await page(id);
  if (!m.timeline) continue;
  for (const s of m.seats) if (s.roleName === "Hunter" && !s.left) { const l = lineOf(m, s); if (l) lines.push(l); }
}
// A usual team's spirit well workers (a well pays 1.5 Vim a minute per worker) and first binding
const teams = [];
for (const id of picked) {
  const m = await page(id);
  for (const k of [1, 2]) {
    const S = m.seats.filter((s) => s.team === k), min = m.durationSec / 60, b = m.timeline?.events.find((e) => e.kind === "structure" && e.b === 9 && e.a === k);
    const mean = S.map((s) => s.stats.goldFromWellPassive ?? 0).sort((x, y) => x - y)[2] / 1.5 / min;
    let w = mean; for (let i = 0; i < 20; i++) w = mean + (w * w) / 16 / min; // they start at 0 and gain 8 a minute
    teams.push([w, b ? b.ms / 1000 : 1e9]);
  }
}
const middle = (k) => teams.map((x) => x[k]).sort((a, b) => a - b)[Math.floor(teams.length / 2)];
const quant = (a) => { a.sort((x, y) => x - y); return Array.from({ length: 21 }, (_, i) => { const p = (i / 20) * (a.length - 1), l = Math.floor(p); return +(a[l] + (a[Math.min(l + 1, a.length - 1)] - a[l]) * (p - l)).toFixed(2); }); };
const table = { junglers: lines.length, matches: picked.length, wells: { workers: +middle(0).toFixed(1), firstBinding: Math.round(middle(1)) }, minutes: [] };
for (let i = 0; ; i++) { // minute i + 1, while at least 20 junglers are still playing
  const now = lines.filter((l) => l[i]);
  if (now.length < 20) break;
  table.minutes.push({ n: now.length, ...Object.fromEntries(GRADES.map((g, k) => [g, quant(now.map((l) => l[i][k]))])) });
}
// Bindings a usual team has taken by minute i + 1, over the matches still running
const ran = await Promise.all(picked.map(page));
table.bindings = table.minutes.map((_, i) => { const on = ran.filter((m) => m.timeline && m.durationSec >= (i + 1) * 60); return +(on.reduce((s, m) => s + m.timeline.events.filter((e) => e.kind === "structure" && e.b === 9 && e.ms <= (i + 1) * 60000).length, 0) / on.length / 2).toFixed(2); });
fs.writeFileSync(path.join(import.meta.dirname, "humans.json"), JSON.stringify(table));
console.log("junglers", table.junglers, "matches", picked.length, "minutes", table.minutes.length, table.wells);
for (const k of [5, 10, 15, 20, 25, 30]) { const x = table.minutes[k - 1]; if (x) console.log(`${k}:00 n ${x.n}`, GRADES.map((g) => `${g} ${[0, 5, 10, 15, 20].map((q) => x[g][q]).join("/")}`).join(" | ")); }
