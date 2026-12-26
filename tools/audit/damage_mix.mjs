// How much of the damage enemy SHAPERS do to a hunter is magic, before his Armor and Magic Resistance (that is what the sim's mix means).
// node tools/audit/damage_mix.mjs
// The match pages split damage taken by type (physical / magic) and by source (NPC / shaper), but not both at once, and AFTER defences.
//   1. Is NPC damage physical? Teammates face the same five enemies, so within a team: magic taken = a * NPC damage + b * shaper damage. a = NPC's magic share.
//   2. Undo the defences: his base Armor / Magic Resistance at each minute (level) plus the items he held, averaged over the match
//      (weighted by game time: later minutes hold more fighting).
import fs from "node:fs";
import path from "node:path";
import { ROOT, json, items, isItem, Bag } from "../live_coach/build.mjs";
const D = path.join(ROOT, "results/live_feed/pages"), mean = (a) => a.reduce((p, q) => p + q, 0) / a.length;
const M = fs.readdirSync(D).map((f) => JSON.parse(fs.readFileSync(`${D}/${f}`, "utf8")).match)
  .filter((m) => m?.timeline && m.seats.length === 10 && m.seats.every((s) => !s.bot && !s.left) && [1, 2].includes(m.winner) && m.durationSec >= 1200);
const boot = (rows, f) => { const o = []; for (let i = 0; i < 400; i++) o.push(f(rows.map(() => rows[Math.floor(Math.random() * rows.length)]))); o.sort((a, b) => a - b); return `${o[10].toFixed(3)} to ${o[389].toFixed(3)}`; };

// 1. a: what is left after taking out each team's own b (Frisch-Waugh: remove shaper damage from both sides, per team)
const teams = M.flatMap((m) => [1, 2].map((t) => m.seats.filter((s) => s.team === t).map((s) => [s.stats.damageTakenMagical, s.stats.damageTakenFromNpcs, s.stats.damageTakenFromShapers])));
const npcMagic = (T) => { let xy = 0, xx = 0; for (const t of T) { const ss = t.reduce((p, r) => p + r[2] ** 2, 0), by = t.reduce((p, r) => p + r[0] * r[2], 0) / ss, bx = t.reduce((p, r) => p + r[1] * r[2], 0) / ss; for (const [y, x, s] of t) { xy += (y - by * s) * (x - bx * s); xx += (x - bx * s) ** 2; } } return xy / xx; };
console.log(`matches ${M.length}. NPC damage that is magic: ${npcMagic(teams).toFixed(3)} (95%: ${boot(teams, npcMagic)})`);

// 2. the mix, as logged and before defences
const shapers = new Map([...json("data/shapers_A-K.json"), ...json("data/shapers_L-Z.json")].map((s) => [s.name.toLowerCase(), s]));
const NPC = npcMagic(teams);
const rows = [], none = {};
for (const m of M) for (const s of m.seats) {
  const x = s.stats, sh = shapers.get(s.shaper.toLowerCase());
  const A = sh?.base_stats?.armor ?? sh?.base_stats?.Armor, R = sh?.base_stats?.magic_resistance ?? sh?.base_stats?.["Magic Resistance"];
  if (A?.base == null || R?.base == null) { none[s.shaper] = (none[s.shaper] ?? 0) + 1; continue; }
  const line = m.timeline.seats.find((q) => (q.seat ?? q.index) === s.seat), bag = new Bag(), buys = (s.purchases ?? []).filter((p) => isItem(p.name)).sort((a, b) => a.ms - b.ms);
  if (!line || buys.filter((p) => p.kind === "buy").length < 3) continue;
  let i = 0, ar = 0, mr = 0, w = 0;
  m.timeline.sec.forEach((sec, k) => {
    for (; i < buys.length && buys[i].ms <= sec * 1000; i++) buys[i].kind === "buy" ? bag.buy(buys[i].name) : bag.drop(buys[i].name);
    const held = (q) => bag.held.reduce((p, n) => p + (items.get(n).stats?.[q] ?? 0), 0), lv = line.level[k] - 1;
    ar += sec * (A.base + (A.per_level ?? 0) * lv + held("Armor")); mr += sec * (R.base + (R.per_level ?? 0) * lv + held("Magic Resistance")); w += sec;
  });
  ar /= w; mr /= w;
  const phys = x.damageTakenPhysical - (1 - NPC) * x.damageTakenFromNpcs, magic = x.damageTakenMagical - NPC * x.damageTakenFromNpcs;
  if (phys <= 0 || magic <= 0 || phys + magic < 2000) continue;
  const P = phys * (1 + ar / 100), G = magic * (1 + mr / 100);
  rows.push({ hunter: s.roleName === "Hunter", logged: magic / (phys + magic), raw: G / (P + G), ar, mr });
}
if (Object.keys(none).length) console.log("no data for", none);
for (const [n, R] of [["hunters", rows.filter((r) => r.hunter)], ["everyone else", rows.filter((r) => !r.hunter)]]) {
  const v = R.map((r) => r.raw).sort((a, b) => a - b), q = (p) => v[Math.floor(p * (v.length - 1))];
  console.log(`${n} n${R.length}: magic share logged ${mean(R.map((r) => r.logged)).toFixed(3)}, before defences ${mean(v).toFixed(3)} (95%: ${boot(R, (z) => mean(z.map((r) => r.raw)))}); mean Armor ${mean(R.map((r) => r.ar)).toFixed(0)} MR ${mean(R.map((r) => r.mr)).toFixed(0)}; thirds ${[0, 1, 2].map((i) => mean(v.slice(Math.floor(i * v.length / 3), Math.floor((i + 1) * v.length / 3))).toFixed(2))}; 10-90% ${q(0.1).toFixed(2)}-${q(0.9).toFixed(2)}`);
}
// The sim plays three mixes: the hunters' lowest, middle and highest third
const v = rows.filter((r) => r.hunter).map((r) => r.raw).sort((a, b) => a - b), third = (i) => +(1 - mean(v.slice(Math.floor((i * v.length) / 3), Math.floor(((i + 1) * v.length) / 3)))).toFixed(2);
const mixes = ["physical-heavy third", "middle third", "magic-heavy third"].map((label, i) => ({ physical_share: third(i), weight: 1, label }));
fs.writeFileSync(path.join(ROOT, "data/damage_mix_human.json"), JSON.stringify({ what: "Share of enemy SHAPER damage to a hunter that is physical, before his defences, in human matches. Made by tools/audit/damage_mix.mjs.", hunters: v.length, npc_damage_magic: +NPC.toFixed(3), mixes }, null, 1) + String.fromCharCode(10));
console.log(JSON.stringify(mixes));
