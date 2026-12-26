// node --test tools/live_coach/*.test.mjs
// The end-to-end test needs a real recording (results/live_feed/raw, on the laptop only); elsewhere it is skipped.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { ROOT, stylesFor } from "./build.mjs";
import { campAsSeen, coach, usual, viewLine } from "./engine.mjs";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const until = async (what, f, ms = 20000) => { for (const end = Date.now() + ms; Date.now() < end; await sleep(50)) { const v = await f(); if (v) return v; } throw new Error("Waited too long for: " + what); };

test("a camp the enemy stole looks up until his team finds out", () => {
  assert.equal(campAsSeen({ state: "D", icons: 2 }, 1), "A");
  assert.equal(campAsSeen({ state: "D", icons: 2 }, 2), "D");
  assert.equal(campAsSeen({ state: "A", icons: 4 }, 1), "D");
  assert.equal(campAsSeen({ state: "N", icons: 0 }, 1), "N");
});

test("Your Average only counts matches that lasted that long", () => {
  const short = Array(10).fill([1, 1000, 0, 10, 0]), long = Array(20).fill([3, 3000, 2, 30, 2]), his = usual([short, long]);
  assert.deepEqual(his(300), [2, 2000, 1, 20, 1]);
  assert.deepEqual(his(900), [3, 3000, 2, 30, 2]);
  assert.deepEqual(his(1500), Array(5).fill(null));
  assert.deepEqual(usual([])(60), Array(5).fill(null));
});

test("Your Average doesn't expect camp Vim before a camp has paid", () => {
  const his = usual([[[0.1, 504, 0, 0, 0], [0.1, 750, 0, 4, 0]]]);
  assert.ok(Math.abs(his(91)[1] - 563) < 2);
  assert.equal(his(91)[3], 0);
  assert.equal(his(120)[1], 750);
});
test("a shaper without a guide is said plainly, not a crash", () => {
  const c = coach(usual([]));
  c.add("P\t0\t1\thuman\t1\t0000ABCD\tx.Noun\t3\t-");
  c.add("S\t0\t0\tA\t1.0\t1.0\t0.0\t500\t500\t0\t0\t1\t500\t500\t00000000\t2");
  assert.equal(c.view().noGuide, true);
  assert.ok(c.view().known.includes("Basko"));
});

const RAW = path.join(ROOT, "results/live_feed/raw");
const dir = fs.existsSync(RAW) && fs.readdirSync(RAW).sort().map((d) => path.join(RAW, d)).at(-1);
test("live, saved in blocks: the same coach as reading the finished file; then the report card counts", { skip: !dir && "no recording here", timeout: 90000 }, async () => {
  const name = fs.readdirSync(dir).find((n) => /^matchrec_/.test(n)), text = fs.readFileSync(path.join(dir, name));
  const all = text.toString().split(/\r?\n/).filter(Boolean), first = coach(usual([]));
  for (const l of all.slice(0, 200)) first.add(l);
  const { key } = first.who(), style = stylesFor(key).findLast((s) => s.full).id, whole = coach(usual([]), style);
  for (const l of all) whole.add(l);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "coach-")), host = path.join(tmp, "hosts/1"), saved = path.join(tmp, "saved"), PORT = 5312, at = `http://127.0.0.1:${PORT}`;
  fs.mkdirSync(host, { recursive: true });
  const child = spawn(process.execPath, [path.join(import.meta.dirname, "server.mjs"), "--no-window"], { env: { ...process.env, DAWNGATE_HOSTS: path.join(tmp, "hosts"), COACH_SAVED: saved, COACH_PORT: String(PORT) } });
  const told = [], halt = new AbortController();
  try {
    await until("the coach to start", () => fetch(at).then((r) => r.ok, () => false));
    (async () => { let rest = ""; const res = await fetch(at + "/live", { signal: halt.signal }); for await (const b of res.body.pipeThrough(new TextDecoderStream())) { rest += b; const parts = rest.split("\n\n"); rest = parts.pop(); for (const p of parts) { const [, kind, data] = /^event: (\w+)\ndata: ([\s\S]*)$/.exec(p); told.push([kind, JSON.parse(data)]); } } })().catch(() => {});
    fs.writeFileSync(path.join(host, "dgsim.log"), "");
    // nothing but the playstyle screen until he picks, and only a style of this match counts
    const FIRST = 2_000_003, id = name.replace(/matchrec_|\.txt/g, ""), post = (style, headers = {}) => fetch(`${at}/pick/${id}/${style}`, { method: "POST", headers }).then((r) => r.status);
    fs.appendFileSync(path.join(host, name), text.subarray(0, FIRST));
    const asked = await until("the playstyle screen", () => told.find(([k, d]) => k === "match" && d.pick)?.[1]);
    assert.deepEqual([asked.view, asked.pick.key, asked.pick.styles], [null, key, stylesFor(key)]);
    assert.equal(await post("no-such-style"), 409);
    assert.equal(await post(style, { origin: "http://example.com" }), 403);
    assert.ok(!told.some(([k, d]) => k === "match" && d.view));
    assert.equal(await post(style), 200);
    assert.equal(await post(style), 409); // one pick is final
    assert.equal(JSON.parse(fs.readFileSync(path.join(saved, "playstyles.json")))[id], style);
    // blocks cut anywhere, even in the middle of a line
    for (let i = FIRST; i < text.length; i += 1_300_007) { fs.appendFileSync(path.join(host, name), text.subarray(i, i + 1_300_007)); await sleep(300); }
    const over = await until("the report card", () => told.find(([k, d]) => k === "match" && d.status === "over")?.[1]);
    assert.ok(told.filter(([k, d]) => k === "match" && d.status === "live" && d.view).length > 5, "it followed the match while it ran");
    const plain = (v) => JSON.parse(JSON.stringify({ ...v, rows: v.rows.map((r) => [...r.slice(0, 11), ...r.slice(11).map((x) => (x.length === 5 ? x[0] : x))]) })); // Your Average differs here on purpose
    assert.deepEqual(plain(over.view), plain(whole.view()));
    assert.equal(over.kept, true);
    const file = path.join(saved, fs.readdirSync(saved).find((n) => /^\d/.test(n)));
    assert.equal(usual([viewLine(JSON.parse(fs.readFileSync(file)))])(600)[1], whole.view().rows.find((r) => r[0] === 600)[12][0]);
    assert.ok(!/human|PC_/.test(fs.readFileSync(file, "utf8")), "no account lines in the saved match");
    assert.equal((await fetch(at + "/img/../../../STATE.md")).status, 404);
    assert.equal((await fetch(at + "/img/%2e%2e%2f%2e%2e%2f%2e%2e%2fSTATE.md")).status, 404);
  } finally { halt.abort(); child.kill(); await sleep(300); fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
});

// Every recording on this computer, read as the coach reads it
const RUNS = fs.existsSync(RAW) ? fs.readdirSync(RAW).map((d) => path.join(RAW, d)) : [];
test("messages on real matches: nothing about enemies, no orders, every well and buff gets its turn", { skip: !RUNS.length && "no recording here", timeout: 120000 }, () => {
  for (const d of RUNS) {
    const c = coach(usual([])), wells = [];
    let me = null, dead = [], lock = {};
    for (const l of fs.readFileSync(path.join(d, fs.readdirSync(d).find((n) => /^matchrec_/.test(n))), "utf8").split(/\r?\n/)) {
      if (!l) continue;
      c.add(l);
      const f = l.split("\t"), t = Number(f[1]) / 1000;
      if (f[0] === "P" && f[3] === "human") me = f[1];
      if (f[0] === "S" && f[2] === me && f[3] === "D") dead.push(t);
      if (f[0] === "Q") { if (lock[f[2]] === "1" && f[4] === "0") wells.push(t); lock[f[2]] = f[4]; }
    }
    const v = c.view(), said = v.orders.map((o) => `${o[2]}. ${o[3]}`);
    for (const s of [...said, ...v.aims.map((a) => a[3])]) assert.ok(!/gank|enem|\btheir|they |hurt|pushed|binding|take parasite/i.test(s), s);
    assert.ok(wells.length > 0);
    for (const t of wells) if (!dead.some((x) => x >= t && x <= t + 45) && t < v.seconds - 45) assert.ok(v.orders.some((o) => /spirit well/i.test(o[2]) && o[0] >= t - 1 && o[0] <= t + 45), `${d}: the well at ${Math.round(t)} s`);
    // "Buy X" is gone within 2 seconds of buying it
    v.orders.forEach((o, i) => { const n = /^Buy (.+)$/.exec(o[2])?.[1], owned = n && v.aims.find((a) => a[1].some((x) => x[0] === n && x[2])); if (owned) assert.ok((v.orders[i + 1]?.[0] ?? v.seconds) <= owned[0] + 2, `${n} still showing`); });
  }
});
