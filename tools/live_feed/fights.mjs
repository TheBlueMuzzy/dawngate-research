// Splits a recorded match into his fights against shapers: Health, damage, healing, Vim lead, kills. node tools/live_feed/fights.mjs <raw match folder>
import fs from "node:fs";
import readline from "node:readline";
const { parseRecord } = await import("./feed.mjs");
const dir = process.argv[2], rec = fs.readdirSync(dir).find((n) => n.startsWith("matchrec"));
const P = {}, snaps = {}, kills = [];
for (const l of fs.readFileSync(dir + "/" + rec, "utf8").split("\n")) {
  const r = parseRecord(l); if (!r) continue;
  if (r.type === "P") { P[r.seat] = r; snaps[r.seat] = []; }
  if (r.type === "S") snaps[r.seat].push(r);
  if (r.type === "E" && r.kind === "kill") kills.push(r);
}
const me = Object.values(P).find((p) => !p.bot).seat, seatOf = Object.fromEntries(Object.values(P).map((p) => [p.shaper, p.seat]));
const at = (s, ms) => { const a = snaps[s]; let lo = 0, hi = a.length - 1; while (lo < hi) { const m = (lo + hi + 1) >> 1; if (a[m].ms <= ms) lo = m; else hi = m - 1; } return a[lo]; };
const hits = [];
for await (const l of readline.createInterface({ input: fs.createReadStream(dir + "/dgsim.log") })) {
  const d = /^\s*(\d+) \[\s*\d+\] damage: \S+ (\S+) <- \S+ (\S+) ability (\S+) .* dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)/.exec(l);
  if (d) hits.push({ ms: +d[1], to: seatOf[d[2]], from: seatOf[d[3]], ab: d[4], v: +d[5], hp: +d[7], lethal: l.includes("LETHAL") });
}
// log clock -> match clock: line the lethal shaper hits up with the recorder's kills
const deaths = hits.filter((h) => h.lethal && h.to != null), votes = {};
for (const k of kills) for (const h of deaths) if (h.to === k.victim) { const o = Math.round((h.ms - k.ms) / 500) * 500; votes[o] = (votes[o] ?? 0) + 1; }
const off = +Object.entries(votes).sort((a, b) => b[1] - a[1])[0][0];
console.log("me", P[me].shaper, "offset", off, "votes", votes[off], "of", kills.length);
const tm = (ms) => { const s = Math.round((ms - off) / 1000); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
const foe = (s) => s != null && P[s].team !== P[me].team;
const mine = hits.filter((h) => (h.from === me && foe(h.to)) || (h.to === me && foe(h.from)));
const F = []; for (const h of mine) { const f = F.at(-1); if (f && h.ms - f.at(-1).ms < 4000) f.push(h); else F.push([h]); }
const S = [];
for (const f of F) {
  const a = f[0].ms, z = f.at(-1).ms, win = hits.filter((h) => h.ms >= a - 300 && h.ms <= z + 300), s0 = at(me, a - off - 200), s1 = at(me, z - off + 200);
  const sum = (x) => x.reduce((p, h) => p + h.v, 0), dealt = sum(f.filter((h) => h.from === me)), taken = sum(win.filter((h) => h.to === me)), byFoe = sum(f.filter((h) => h.to === me));
  if (dealt < 150 && byFoe < 150) continue;
  const foes = [...new Set(f.map((h) => (h.from === me ? h.to : h.from)))], real = foes.filter((e) => sum(f.filter((h) => h.from === e || h.to === e)) > 0.12 * (dealt + byFoe));
  const help = sum(win.filter((h) => foe(h.to) && h.from !== me)), died = win.some((h) => h.to === me && h.lethal);
  const got = win.filter((h) => h.lethal && foe(h.to) && h.from === me).map((h) => h.to), e0 = real.map((e) => at(e, a - off - 200));
  const r = { t: tm(a), sec: (z - a) / 1000, foes: real.length, help: help / (help + dealt || 1), dealt, taken, healed: s1.hp - s0.hp + taken - (s1.hpMax - s0.hpMax > 0 ? s1.hpMax - s0.hpMax : 0), hp0: s0.hp / s0.hpMax, hp1: s1.hp / s1.hpMax, max: s0.hpMax, e: e0.map((x) => x.hp / x.hpMax), lead: s0.vimTotal / (e0.reduce((p, x) => p + x.vimTotal, 0) / (e0.length || 1)), lv: s0.level + "v" + e0.map((x) => x.level).join("/"), got: got.length, died };
  S.push(r);
  console.log(`${r.t} ${r.sec.toFixed(1)}s vs${r.foes} help ${(r.help * 100).toFixed(0)}% me ${(r.hp0 * 100).toFixed(0)}->${(r.hp1 * 100).toFixed(0)}% of ${r.max} foe ${r.e.map((x) => (x * 100).toFixed(0)).join("/")}% dealt ${dealt.toFixed(0)} taken ${taken.toFixed(0)} healed ${r.healed.toFixed(0)} vim x${r.lead.toFixed(2)} lv ${r.lv} kills ${r.got}${died ? " DIED" : ""}`);
}
const group = (name, x) => { const T = x.reduce((p, r) => p + r.taken, 0), H = x.reduce((p, r) => p + r.healed, 0); console.log(`== ${name}: ${x.length} fights, killed and lived ${x.filter((r) => r.got && !r.died).length}, died ${x.filter((r) => r.died).length}, taken ${T.toFixed(0)}, healed ${H.toFixed(0)} (${(100 * H / T).toFixed(0)}%), median s with kill ${x.filter((r) => r.got).map((r) => r.sec).sort((a, b) => a - b)[Math.floor(x.filter((r) => r.got).length / 2)]}`); };
const solo = S.filter((r) => r.foes === 1 && r.help < 0.15);
group("all", S); group("1v1", solo); group("1v1 enemy over 80% Health", solo.filter((r) => r.e[0] > 0.8)); group("1v1 enemy and me over 80%, Vim lead under 1.25", solo.filter((r) => r.e[0] > 0.8 && r.hp0 > 0.8 && r.lead < 1.25)); group("over 8 s", S.filter((r) => r.sec > 8)); group("1 v 2+", S.filter((r) => r.foes > 1));
const pets = hits.filter((h) => h.from === me && foe(h.to)).reduce((o, h) => (o[h.ab] = (o[h.ab] ?? 0) + h.v, o), {}); console.log("damage by ability id", Object.entries(pets).sort((a, b) => b[1] - a[1]).slice(0, 10).map(([k, v]) => k + " " + v.toFixed(0)).join(", "));
