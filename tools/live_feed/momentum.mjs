// The rhythm of his fights against shapers: when he is in (hitting), when he is out, and what happens meanwhile.
// node tools/live_feed/momentum.mjs [match folder ...]   (none = every match in results/live_feed/raw)
// In = his hits on enemy shapers follow each other within OUT_S. A longer pause inside one fight = out. A fight ends after END_S without any hit either way.
import fs from "node:fs";
import path from "node:path";
import readline from "node:readline";
import { parseRecord } from "./feed.mjs";

const OUT_S = 1.25, END_S = 8;
const RAW = path.join(import.meta.dirname, "../../results/live_feed/raw");
const dirs = process.argv.length > 2 ? process.argv.slice(2) : fs.readdirSync(RAW).map((n) => path.join(RAW, n));
const sum = (a) => a.reduce((x, y) => x + y, 0), mid = (a, p = 0.5) => [...a].sort((x, y) => x - y)[Math.floor(a.length * p)] ?? NaN;
const pc = (x) => `${(x * 100).toFixed(0)}%`;

async function match(dir) {
  const P = {}, snaps = {}, kills = [], hits = [];
  for (const l of fs.readFileSync(path.join(dir, fs.readdirSync(dir).find((n) => n.startsWith("matchrec"))), "utf8").split("\n")) {
    const r = parseRecord(l);
    if (r?.type === "P") { P[r.seat] = r; snaps[r.seat] = []; }
    if (r?.type === "S") snaps[r.seat].push(r);
    if (r?.type === "E" && r.kind === "kill") kills.push(r);
  }
  const me = Object.values(P).find((p) => !p.bot).seat, seat = Object.fromEntries(Object.values(P).map((p) => [p.shaper, p.seat]));
  for await (const l of readline.createInterface({ input: fs.createReadStream(path.join(dir, "dgsim.log")) })) {
    const d = /^\s*(\d+) \[\s*\d+\] damage: \S+ (\S+) <- \S+ (\S+) ability \S+ .* dealt ([\d.]+); hp/.exec(l);
    if (d) hits.push({ ms: +d[1], to: seat[d[2]], from: seat[d[3]], v: +d[4], lethal: l.includes("LETHAL") });
  }
  const votes = {}; // the log's clock against the match clock: his kills and deaths in both files
  for (const k of kills) for (const h of hits) if (h.lethal && h.to === k.victim) { const o = Math.round((h.ms - k.ms) / 500) * 500; votes[o] = (votes[o] ?? 0) + 1; }
  const off = +Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0];
  const hp = (s, ms) => { const a = snaps[s]; let lo = 0, hi = a.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m].ms <= ms - off) lo = m; else hi = m - 1; } return a[lo].hp / a[lo].hpMax; };
  const foe = (s) => s != null && P[s].team !== P[me].team;
  const x = hits.filter((h) => (h.from === me && foe(h.to)) || (h.to === me && foe(h.from))), F = [];
  for (const h of x) { const f = F.at(-1); if (f && h.ms - f.at(-1).ms < END_S * 1000) f.push(h); else F.push([h]); }
  const taken = hits.filter((h) => h.to === me), out = [];
  for (const f of F) {
    const mine = f.filter((h) => h.from === me); if (mine.length < 4) continue;
    const bouts = []; for (const h of mine) { const b = bouts.at(-1); if (b && h.ms - b.z < OUT_S * 1000) { b.z = h.ms; b.v += h.v; } else bouts.push({ a: h.ms, z: h.ms, v: h.v }); }
    const dmg = (a, z) => sum(taken.filter((h) => h.ms >= a && h.ms < z).map((h) => h.v)), foes = [...new Set(f.map((h) => (h.from === me ? h.to : h.from)))];
    out.push({ foes: foes.length, died: taken.some((h) => h.lethal && h.ms >= f[0].ms && h.ms <= f.at(-1).ms + 300), killed: hits.some((h) => h.lethal && h.from === me && foe(h.to) && h.ms >= f[0].ms && h.ms <= f.at(-1).ms),
      ins: bouts.map((b) => ({ s: (b.z - b.a) / 1000 + 0.5, v: b.v, taken: dmg(b.a - 100, b.z + 400), hp0: hp(me, b.a), hp1: hp(me, b.z) })),
      outs: bouts.slice(1).map((b, i) => { const a = bouts[i].z, killedOne = hits.some((h) => h.lethal && h.from === me && foe(h.to) && Math.abs(h.ms - a) < 300); return { s: (b.a - a) / 1000 - 0.5, taken: dmg(a + 400, b.a - 100), hp0: hp(me, a), hp1: hp(me, b.a), killedOne }; }) });
  }
  return { name: P[me].shaper, fights: out };
}

function report(name, fights) {
  const ins = fights.flatMap((f) => f.ins), outs = fights.flatMap((f) => f.outs), real = outs.filter((o) => !o.killedOne), tin = sum(ins.map((i) => i.s)), tout = sum(outs.map((o) => o.s)), low = real.filter((o) => o.hp0 < 0.4);
  console.log(`${name}: ${fights.length} fights, ${(ins.length / fights.length).toFixed(1)} times in per fight | hitting ${pc(tin / (tin + tout))} of the time | in: middle ${mid(ins.map((i) => i.s)).toFixed(1)} s (long ones ${mid(ins.map((i) => i.s), 0.85).toFixed(1)}) | out: middle ${mid(real.map((o) => o.s)).toFixed(1)} s (long ones ${mid(real.map((o) => o.s), 0.85).toFixed(1)})`
    + ` | damage a second taken in ${(sum(ins.map((i) => i.taken)) / tin).toFixed(0)}, out ${(sum(outs.map((o) => o.taken)) / tout).toFixed(0)} | out under 40% Health ${low.length} of ${real.length}, then stays out ${mid(low.map((o) => o.s)).toFixed(1)} s and comes back with ${pc(mid(low.map((o) => o.hp1 - o.hp0)))} more Health | right after a kill ${pc(outs.filter((o) => o.killedOne).length / (outs.length || 1))} of the pauses`);
}

const all = await Promise.all(dirs.map(match));
for (const m of all) report(m.name, m.fights);
const F = all.flatMap((m) => m.fights);
report("ALL", F); report("ALL, 1 enemy", F.filter((f) => f.foes === 1)); report("ALL, 2+ enemies", F.filter((f) => f.foes > 1)); report("ALL, he killed one", F.filter((f) => f.killed)); report("ALL, he died", F.filter((f) => f.died));
