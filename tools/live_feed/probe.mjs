// Watches a "This PC" match while it runs and measures what we get and how late.
//   node tools/live_feed/probe.mjs            joins the running match or waits for the next, writes a report at the end
//   node tools/live_feed/probe.mjs --latest   reports on the newest finished match (no timing: it is all there already)
// Options: --hosts <folder>  --out <folder>  --quiet  --idle <seconds without a new line before it stops, 120>
import fs from "node:fs";
import path from "node:path";
import { MatchState, RECORD_NAMES, Tail, isClosed, newestRecording, parseLog, parseRecord, sizeNow } from "./feed.mjs";

const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const has = (k) => process.argv.includes(k);
const HOSTS = arg("--hosts", process.env.DAWNGATE_HOSTS ??
  "C:/Games/Dawngate/OpenDawngate-opendawngate.com/v1.4/Dawngate-Data/logs/hosts");
const OUT = arg("--out", path.join(import.meta.dirname, "../../results/live_feed"));
const IDLE_MS = Number(arg("--idle", 120)) * 1000;
const POLL_MS = 100;
const latest = has("--latest");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const clock = (ms) => `${Math.floor(ms / 60000)}:${String(Math.floor(ms / 1000) % 60).padStart(2, "0")}`;
const stats = (a) => {
  if (!a.length) return null;
  const s = [...a].sort((x, y) => x - y);
  const at = (q) => Math.round(s[Math.min(s.length - 1, Math.floor(q * s.length))]);
  return { typical: at(0.5), slow: at(0.95), worst: Math.round(s.at(-1)), samples: s.length };
};

// Wait for a recording that wasn't there when we started, or join one that is still being played.
const before = newestRecording(HOSTS);
let file = latest ? before : null;
if (latest && !file) {
  console.log(`No match yet in ${HOSTS}`);
  process.exit(1);
}
if (!file) console.log(`Waiting for a match on This PC... (${HOSTS})`);
const logOf = (f) => path.join(path.dirname(f), "dgsim.log");
const openLog = !latest && before && !isClosed(before) ? logOf(before) : null; // no end line: may still be running
const openSize = openLog ? sizeNow(openLog) : 0;
while (!file) {
  const f = newestRecording(HOSTS);
  if (f && (f !== before || (openLog && sizeNow(openLog) > openSize))) file = f;
  else await sleep(500);
}
const name = path.basename(file, ".txt").replace("matchrec_", "");
console.log(`Match ${name} found. Watching.`);

const state = new MatchState();
const log = new Tail(logOf(file)), rec = new Tail(file);
const early = []; // hits read before the recorder has said who I am
const records = {}, topics = {}, kinds = {}, unknown = [];
const waits = [], gaps = [], logOffsets = [];
let hits = 0, myHits = 0, lastBatch = 0, lastNew = Date.now(), lastShown = 0, firstRec = true, firstLog = true, hostGone = false;
const count = (o, k, line) => {
  const e = (o[k] ??= { lines: 0, bytes: 0, example: line.slice(0, 220) });
  e.lines++;
  e.bytes += line.length + 1;
};
const bare = (s) => (s ?? "").replace(/\.noun$/i, "").toLowerCase();

for (;;) {
  const now = Date.now();
  for (const line of log.read()) {
    lastNew = now;
    const l = parseLog(line);
    if (!l) continue;
    count(topics, l.topic, line);
    if (l.text.startsWith("host timing: exit")) hostGone = true;
    if (!firstLog) logOffsets.push(now - l.ms);
    if (l.hit) {
      hits++;
      early.push(l.hit);
    }
  }
  firstLog = false;
  const lines = rec.read();
  if (lines.length) {
    lastNew = now;
    const batch = [];
    for (const line of lines) {
      const r = parseRecord(line);
      if (!r) {
        if (unknown.length < 5) unknown.push(line.slice(0, 160));
        continue;
      }
      state.add(r);
      if (r.type !== "#") count(records, r.type, line);
      if (r.type === "E") kinds[r.kind] = (kinds[r.kind] ?? 0) + 1;
      if (r.ms > 0) batch.push(r.ms);
    }
    // How long each line waited in the game's memory before this save, and the time between two saves.
    if (!firstRec && !latest && batch.length) {
      const newest = Math.max(...batch);
      for (const ms of batch) waits.push(newest - ms);
      if (lastBatch) gaps.push(now - lastBatch);
    }
    firstRec = false;
    lastBatch = now;
  }
  const me = state.me(), mine = me && state.now[me.seat];
  if (me) {
    for (const h of early) if (bare(h.attacker) === bare(me.shaper) || bare(h.target) === bare(me.shaper)) myHits++;
    early.length = 0;
  }
  if (mine && !has("--quiet") && !latest && now - lastShown > 5000) {
    lastShown = now;
    const seen = state.fairPlayers(me.team).filter((p) => p.team !== me.team && p.now).length;
    const up = Object.values(state.camps).filter((c) => c.state === "A").length;
    console.log(`${clock(state.ms)}  ${me.shaper} lv ${mine.level}  HP ${mine.hp}/${mine.hpMax}  Vim ${mine.vim} (earned ${mine.vimTotal})` +
      `  enemies in sight ${seen}  camps up ${up}  hits logged ${hits}`);
  }
  if (state.ended || latest || hostGone || now - lastNew > IDLE_MS) break;
  await sleep(POLL_MS);
}

const base = logOffsets.reduce((a, b) => Math.min(a, b), Infinity); // the quickest line = no delay
const minutes = state.ms / 60000 || 1;
const table = (o) => Object.fromEntries(Object.entries(o).sort((a, b) => b[1].bytes - a[1].bytes)
  .map(([k, e]) => [k, { lines: e.lines, perMinute: Math.round(e.lines / minutes), kbPerMinute: +(e.bytes / 1024 / minutes).toFixed(1), example: e.example }]));
const report = {
  schema: ["timingMs: milliseconds", "recorder/log: per kind of line", "example: the first line of its kind"],
  match: name, map: state.facts.map, matchLength: clock(state.ms), ended: state.ended ?? "stopped early",
  timingMs: { recorderLineWaited: stats(waits), betweenRecorderSaves: stats(gaps), logLineDelay: stats(logOffsets.map((o) => o - base)) },
  events: kinds, hits, hitsWithMe: myHits,
  recorder: Object.fromEntries(Object.entries(table(records)).map(([k, v]) => [`${k} ${RECORD_NAMES[k]}`,
    k === "P" ? { ...v, example: "(left out: holds account numbers)" } : v])),
  log: table(topics), unknown,
};
fs.mkdirSync(OUT, { recursive: true });
const out = path.join(OUT, `match_${name}.json`);
fs.writeFileSync(out, JSON.stringify(report, null, 1));
console.log(JSON.stringify({ ...report, schema: undefined, recorder: Object.fromEntries(Object.entries(report.recorder).map(([k, v]) => [k, v.lines])), log: undefined }, null, 1));
console.log(`Report: ${out}`);
