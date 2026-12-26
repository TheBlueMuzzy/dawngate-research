// The real clock: what human junglers earn, their level, when their legendaries land, and how long matches last.
// node tools/audit/human_clock.mjs   -> data/human_clock.json (numbers only, no names)
import fs from "node:fs";
import path from "node:path";
import { ROOT, isFinal } from "../live_coach/build.mjs";
const D = path.join(ROOT, "results/live_feed/pages");
const M = fs.readdirSync(D).map((f) => JSON.parse(fs.readFileSync(`${D}/${f}`, "utf8")).match).filter((m) => m?.timeline && m.seats.every((s) => !s.bot && !s.left) && [1, 2].includes(m.winner) && m.durationSec >= 1200);
const mid = (a) => a.sort((x, y) => x - y)[Math.floor(a.length / 2)];
const J = M.flatMap((m) => m.seats.filter((s) => s.roleName === "Hunter").map((s) => ({ m, s, line: m.timeline.seats.find((x) => (x.seat ?? x.index) === s.seat) }))).filter((j) => j.line);
// cs = jungle creatures + minions. Strife counts every last hit, so workers (money pigs) and shapers too: known for whole matches only.
const sum = (f) => J.reduce((p, j) => p + (f(j.s) ?? 0), 0), more = sum((s) => s.cs + (s.stats.killsWorkers ?? 0) + s.kills) / sum((s) => s.cs);
const clock = [];
for (let min = 1; min <= 40; min++) {
  const on = J.map((j) => ({ ...j, k: j.m.timeline.sec.findIndex((x) => x >= min * 60) })).filter((j) => j.k >= 0);
  if (on.length < 40) break;
  clock.push({ min, n: on.length, vim: mid(on.map((j) => j.line.gold[j.k])), last_hits: Math.round(mid(on.map((j) => j.line.cs[j.k])) * more), level: mid(on.map((j) => j.line.level[j.k])) });
}
// Older pages have no purchase lists, so item times come only from the matches that do
const B = J.filter((j) => j.m.seats.every((s) => (s.purchases ?? []).filter((p) => p.kind === "buy").length >= 3)), nth = Array.from({ length: 6 }, () => []);
for (const { s } of B) s.purchases.filter((p) => p.kind === "buy" && isFinal(p.name)).sort((a, b) => a.ms - b.ms).slice(0, 6).forEach((p, i) => nth[i].push(p.ms / 60000));
const out = {
  note: "Made by tools/audit/human_clock.mjs. vim = earned in total, the 500 start included (median). last_hits = jungle creatures and minions, times " + more.toFixed(2) + " for workers and shapers.", start_vim: 500, matches: M.length, junglers: J.length, with_purchases: B.length, clock,
  legendaries: nth.map((a, i) => ({ nth: i + 1, share: +(a.length / B.length).toFixed(2), minute: +mid(a).toFixed(1) })), match_minutes: M.map((m) => +(m.durationSec / 60).toFixed(1)),
};
fs.writeFileSync(path.join(ROOT, "data/human_clock.json"), JSON.stringify(out) + "\n");
console.log(M.length, "matches", J.length, "junglers", JSON.stringify(out.legendaries), JSON.stringify(clock.filter((c) => c.min % 5 === 0)));
