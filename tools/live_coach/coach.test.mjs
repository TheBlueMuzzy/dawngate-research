// node --test tools/live_coach/*.test.mjs
// The end-to-end test needs a real recording (results/live_feed/raw, on the laptop only); elsewhere it is skipped.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { ROOT } from "./build.mjs";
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
  const whole = coach(usual([]));
  for (const l of text.toString().split(/\r?\n/)) if (l) whole.add(l);
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "coach-")), host = path.join(tmp, "hosts/1"), saved = path.join(tmp, "saved"), PORT = 5312, at = `http://127.0.0.1:${PORT}`;
  fs.mkdirSync(host, { recursive: true });
  const child = spawn(process.execPath, [path.join(import.meta.dirname, "server.mjs"), "--no-window"], { env: { ...process.env, DAWNGATE_HOSTS: path.join(tmp, "hosts"), COACH_SAVED: saved, COACH_PORT: String(PORT) } });
  const told = [], halt = new AbortController();
  try {
    await until("the coach to start", () => fetch(at).then((r) => r.ok, () => false));
    (async () => { let rest = ""; const res = await fetch(at + "/live", { signal: halt.signal }); for await (const b of res.body.pipeThrough(new TextDecoderStream())) { rest += b; const parts = rest.split("\n\n"); rest = parts.pop(); for (const p of parts) { const [, kind, data] = /^event: (\w+)\ndata: ([\s\S]*)$/.exec(p); told.push([kind, JSON.parse(data)]); } } })().catch(() => {});
    fs.writeFileSync(path.join(host, "dgsim.log"), "");
    // blocks cut anywhere, even in the middle of a line
    for (let i = 0; i < text.length; i += 1_300_007) { fs.appendFileSync(path.join(host, name), text.subarray(i, i + 1_300_007)); await sleep(300); }
    const over = await until("the report card", () => told.find(([k, d]) => k === "match" && d.status === "over")?.[1]);
    assert.ok(told.filter(([k, d]) => k === "match" && d.status === "live" && d.view).length > 5, "it followed the match while it ran");
    const plain = (v) => JSON.parse(JSON.stringify({ ...v, rows: v.rows.map((r) => [...r.slice(0, 11), ...r.slice(11).map((x) => (x.length === 5 ? x[0] : x))]) })); // Your Average differs here on purpose
    assert.deepEqual(plain(over.view), plain(whole.view()));
    assert.equal(over.kept, true);
    const file = path.join(saved, fs.readdirSync(saved)[0]);
    assert.equal(usual([viewLine(JSON.parse(fs.readFileSync(file)))])(600)[1], whole.view().rows.find((r) => r[0] === 600)[12][0]);
    assert.ok(!/human|PC_/.test(fs.readFileSync(file, "utf8")), "no account lines in the saved match");
    assert.equal((await fetch(at + "/img/../../../STATE.md")).status, 404);
    assert.equal((await fetch(at + "/img/%2e%2e%2f%2e%2e%2f%2e%2e%2fSTATE.md")).status, 404);
  } finally { halt.abort(); child.kill(); await sleep(300); fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
});
