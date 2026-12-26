// Freia only: how fast he really hits enemy shapers. node tools/live_feed/uptime.mjs <raw match folder> <offset that fights.mjs prints>
import fs from "node:fs"; import readline from "node:readline";
const { parseRecord } = await import("./feed.mjs");
const dir = process.argv[2], off = +process.argv[3], P = {}, buys = {}, S = {};
for (const l of fs.readFileSync(dir + "/" + fs.readdirSync(dir).find((n) => n.startsWith("matchrec")), "utf8").split("\n")) { const r = parseRecord(l); if (!r) continue;
  if (r.type === "P") P[r.seat] = r; if (r.type === "S") (S[r.seat] ??= []).push(r); if (r.type === "E" && r.kind === "item" && r.result === "done") (buys[r.seat] ??= []).push([r.ms, r.action, r.item]); }
const me = Object.values(P).find((p) => !p.bot).seat, seat = Object.fromEntries(Object.values(P).map((p) => [p.shaper, p.seat])), tm = (ms) => Math.floor(ms / 60000) + ":" + String(Math.floor(ms / 1000) % 60).padStart(2, "0");
for (const p of Object.values(P)) if (p.team !== P[me].team) console.log(p.shaper, (buys[p.seat] ?? []).filter((b) => b[1] === "purchase" && !/Potion|Flask/.test(b[2])).map((b) => tm(b[0]) + " " + b[2]).join(", "));
const H = [];
for await (const l of readline.createInterface({ input: fs.createReadStream(dir + "/dgsim.log") })) { const d = /^\s*(\d+) \[\s*\d+\] damage: \S+ (\S+) <- \S+ survivor.Noun ability (\S+) .* dealt ([\d.]+);/.exec(l); if (d) H.push({ ms: +d[1] - off, to: d[2], ab: d[3], v: +d[4], drain: /lifedrain/.test(l) }); }
// basics on one enemy shaper, chained: the gap between two hits, and damage a second while he really keeps hitting
const foe = (n) => seat[n] != null && P[seat[n]].team !== P[me].team;
for (const [a, b, name] of [[0, 948, "Voracity+Ambition or less"], [950, 1465, "3-4 items"], [1465, 1681, "5"], [1681, 9999, "full build"]]) {
  const x = H.filter((h) => foe(h.to) && h.ms >= a * 1000 && h.ms < b * 1000), basics = x.filter((h) => h.ab === "C77C9CE1"), gaps = basics.slice(1).map((h, i) => (h.to === basics[i].to ? h.ms - basics[i].ms : 1e9)).filter((g) => g < 3000).sort((p, q) => p - q);
  const runs = []; for (const h of x) { const r = runs.at(-1); if (r && r.to === h.to && h.ms - r.z < 900) { r.z = h.ms; r.v += h.v; r.n++; } else runs.push({ to: h.to, a: h.ms, z: h.ms, v: h.v, n: 1 }); }
  const long = runs.filter((r) => r.z - r.a >= 1500), q = (p) => gaps[Math.floor(gaps.length * p)];
  console.log(name, "basics", basics.length, "avg", (basics.reduce((p, h) => p + h.v, 0) / basics.length || 0).toFixed(0), "gap ms p10/p50/p90", q(.1), q(.5), q(.9), "| unbroken hitting", long.length, "runs, damage/s", (long.reduce((p, r) => p + r.v, 0) / long.reduce((p, r) => p + (r.z - r.a) / 1000 + 0.4, 0) || 0).toFixed(0)); }
