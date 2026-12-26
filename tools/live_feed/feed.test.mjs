// node --test tools/live_feed/feed.test.mjs
// Checks the reader, then runs the probe against a made-up match written the way the game writes one:
// log lines at once, recorder lines saved in blocks (every 1 s here instead of 5, so the test is short).
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { MatchState, Tail, parseLog, parseRecord, visibleTo } from "./feed.mjs";

const snap = (ms, seat, seenBy, vim = 500) =>
  ["S", ms, seat, "A", "10.0", "20.0", "0.0", 600, 700, 100, 200, 3, vim, vim + 100, "00000000", seenBy].join("\t");
const seat = (n, team, who, shaper) => ["P", n, team, who, 1, "0000ABCD", shaper, 1, "-"].join("\t");
const HIT = "damage: 0000AAAA Dummy <- 0000BBBB Savage ability 0000CCCC inst 00000001 desc 0x1: base 50.00 + coef 1.00 -> initial 50.00 CRIT, " +
  "outgoing 50.00, incoming 50.00, x 1.0000 -> 50.00, final 50.00, absorbed 0.00 (0 handlers) -> dealt 42.50; hp 100.00 -> 57.50 (int 42); event queued 1 [ff]";
const logLine = (ms, text) => `${String(ms).padStart(8)} [ 1234] ${text}`;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

test("reads snapshots, purchases, kills and camps", () => {
  const s = parseRecord(snap(1000, 0, 6, 750));
  assert.deepEqual([s.hp, s.hpMax, s.level, s.vim, s.vimTotal, s.seenBy], [600, 700, 3, 750, 850, 6]);
  const buy = parseRecord("E\t9000\titem\t0\thuman\tbuy\t183E3F98\t1\tdone\t500\t100");
  assert.deepEqual([buy.seat, buy.action, buy.item, buy.result, buy.vimBefore, buy.vimAfter], [0, "buy", "183E3F98", "done", 500, 100]);
  assert.deepEqual(parseRecord("E\t9000\tkill\t3\t7\t6,8").assists, [6, 8]);
  const k = parseRecord("K\t9000\t0000BEEF\tred\t1\tD\t0\t0\t900\t95000\t95000\t-\t2\t0\t1.0\t2.0");
  assert.deepEqual([k.state, k.respawnMs, k.knownMs[1], k.knownMs[2], k.x], ["D", 95000, 95000, null, 1]);
  assert.equal(parseRecord("?\tnonsense"), null);
});

test("reads a hit from the log", () => {
  const h = parseLog(logLine(5000, HIT)).hit;
  assert.deepEqual([h.target, h.attacker, h.dealt, h.crit, h.lethal], ["Dummy", "Savage", 42.5, true, false]);
});

test("the fair view hides an enemy my team can't see", () => {
  assert.ok(visibleTo(1, 2, 2) && !visibleTo(1, 2, 4) && visibleTo(2, 1, 4) && visibleTo(1, 1, 0));
  const m = new MatchState();
  [seat(0, 1, "human", "savage.Noun"), seat(5, 2, "bot", "x.Noun"), snap(1000, 0, 2), snap(1000, 5, 4)].forEach((l) => m.add(parseRecord(l)));
  assert.equal(m.fairPlayers(1).find((p) => p.seat === 5).now, null);
  m.add(parseRecord(snap(1200, 5, 6)));
  assert.ok(m.fairPlayers(1).find((p) => p.seat === 5).now);
});

test("the fair view hides camps, the parasite, wards, units and purchases too", () => {
  const m = new MatchState();
  [seat(0, 1, "human", "savage.Noun"), seat(5, 2, "bot", "x.Noun"),
    "K\t9000\tAA\tred\t1\tD\t0\t0\t900\t95000\t-\t95000\t2\t4\t1.0\t2.0", // cleared by team 2; team 1's icon is still up
    "O\t9000\tparasite\tA\tBB\t500\t900\t1.0\t2.0\t4",
    "R\t9000\tCC\t2\tA\t1.0\t2.0", "R\t9000\tDD\t1\tA\t1.0\t2.0",
    "U\t9000\tM\tE1\t2\t0\t1.0\t2.0\t10\t20\t1\t-", "U\t9000\tC\tE2\t3\t3\t1.0\t2.0\t10\t20\tAA\t2",
    "E\t9000\titem\t5\tbot\tbuy\t848E0E69\t1\tdone\t500\t100", "E\t9000\titem\t0\thuman\tbuy\t848E0E69\t1\tdone\t500\t100",
  ].forEach((l) => m.add(parseRecord(l)));
  const v = m.fairView(1);
  assert.deepEqual([v.camps[0].icon, v.camps[0].respawnMs, v.camps[0].hp], [true, null, null]);
  assert.equal(v.parasite, null);
  assert.deepEqual([v.wards.map((w) => w.ward), v.units.map((u) => u.id), v.events.map((e) => e.seat)], [["DD"], ["E2"], [0]]);
  assert.equal(m.fairView(2).parasite.hp, 500);
});

test("a half-written line waits for its other half", () => {
  const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "feed-")), "t.txt");
  fs.writeFileSync(f, "one\ntw");
  const t = new Tail(f);
  assert.deepEqual(t.read(), ["one"]);
  fs.appendFileSync(f, "o\n");
  assert.deepEqual(t.read(), ["two"]);
  t.close();
});

// The game reuses a folder after a launch that closed early (2026-12-25: the watcher missed a whole match that way),
// and the watcher may be started when the match is already on.
for (const [title, started] of [["a new match in a reused folder", false], ["a match that is already running", true]])
test(`the probe follows ${title} and measures the delay`, { timeout: 30000 }, async () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "probe-"));
  const hosts = path.join(root, "hosts"), out = path.join(root, "out"), dir = path.join(hosts, "7");
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, "dgsim.log"), logLine(0, "left over from a launch that closed early") + "\n");
  if (started) fs.writeFileSync(path.join(dir, "matchrec_7_x.txt"), "");
  const p = spawn(process.execPath, [path.join(import.meta.dirname, "probe.mjs"), "--hosts", hosts, "--out", out, "--idle", "10"]);
  let said = "";
  p.stdout.on("data", (d) => (said += d));
  p.stderr.on("data", (d) => (said += d));
  const done = new Promise((r) => p.on("close", r));
  await sleep(700);
  const rec = fs.openSync(path.join(dir, "matchrec_7_x.txt"), "w"), log = fs.openSync(path.join(dir, "dgsim.log"), "w");
  const t0 = Date.now();
  let buf = ["#dgmatchrec\t3", "H\tmap\ttest", seat(0, 1, "human", "savage.Noun"), seat(5, 2, "bot", "x.Noun")];
  for (let i = 0, saved = t0; i < 25; i++) {
    await sleep(200);
    const ms = Date.now() - t0;
    buf.push(snap(ms, 0, 2), snap(ms, 5, 4));
    fs.writeSync(log, logLine(ms, HIT) + "\n");
    if (Date.now() - saved >= 1000) {
      saved = Date.now();
      fs.writeSync(rec, buf.join("\n") + "\n");
      buf = [];
    }
  }
  const end = Date.now() - t0;
  fs.writeSync(rec, [...buf, `E\t${end}\tend\t1\t0\t${end}`, `X\t${end}\tend`].join("\n") + "\n");
  assert.equal(await done, 0, said);
  const r = JSON.parse(fs.readFileSync(path.join(out, "match_7_x.json"), "utf8"));
  assert.equal(r.ended, "end");
  assert.equal(r.hits, 25);
  assert.equal(r.hitsWithMe, 25);
  assert.equal(r.recorder["S player snapshots"].lines, 50);
  assert.ok(r.timingMs.betweenRecorderSaves.typical > 700 && r.timingMs.betweenRecorderSaves.typical < 1600, JSON.stringify(r.timingMs));
  assert.ok(r.timingMs.logLineDelay.typical < 300, JSON.stringify(r.timingMs));
  assert.ok(!JSON.stringify(r).includes("0000ABCD"), "the players' line must stay out of the report");
});
