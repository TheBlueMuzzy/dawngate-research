// The Live Coach. Waits for a match on This PC, follows it, and shows it in its own window; then waits for the next.
//   double-click "Start Live Coach.cmd", or: node tools/live_coach/server.mjs [--no-window]
// Read-only towards the game. Only this computer can open the page.
import { execFile, spawn } from "node:child_process";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { HOSTS, Tail, isClosed, newestRecording, recordings, sizeNow } from "../live_feed/feed.mjs";
import { ROOT, stylesFor } from "./build.mjs";
import { coach, pageLines, usual, viewLine } from "./engine.mjs";
import { BANDS } from "./score.mjs";

const PORT = Number(process.env.COACH_PORT ?? 5310), URL_ = `http://127.0.0.1:${PORT}/`;
const SAVED = process.env.COACH_SAVED ?? path.join(ROOT, "results/live_coach"); // his finished matches (git-ignored)
const PAGES = path.join(ROOT, "results/live_feed/his"); // his older server matches, if this computer has them
const SHORTEST = 600; // seconds: a shorter match gets no report card and doesn't count towards Your Average
const IMAGES = path.join(ROOT, "site/public/img");
const say = (s) => console.log(`${new Date().toTimeString().slice(0, 5)}  ${s}`);

// ---- his finished matches
fs.mkdirSync(SAVED, { recursive: true });
const idOf = (file) => path.basename(file, ".txt").replace("matchrec_", ""); // 2_20261225-073113
const savedFile = (id) => path.join(SAVED, `${id}.json`);
const day = (id) => /_(\d{8}-\d{6})$/.exec(id)?.[1] ?? "";
const savedIds = () => fs.readdirSync(SAVED).filter((n) => /^\d+_\d{8}-\d{6}\.json$/.test(n)).map((n) => n.slice(0, -5)).sort((a, b) => day(b).localeCompare(day(a)));
const readSaved = (id) => JSON.parse(fs.readFileSync(savedFile(id), "utf8"));
const average = () => {
  const pages = fs.existsSync(PAGES) ? fs.readdirSync(PAGES).filter((n) => n.endsWith(".json")).map((n) => path.join(PAGES, n)) : [];
  return usual([...pageLines(pages), ...savedIds().map((id) => viewLine(readSaved(id)))]);
};
const past = () => savedIds().map((id) => { const v = readSaved(id); return { id, shaper: v.shaper, won: v.won, seconds: v.seconds, day: day(id) }; });
// The playstyle he picked for each match, on disk so a restarted coach still knows it
const PICKS = path.join(SAVED, "playstyles.json");
const picks = fs.existsSync(PICKS) ? JSON.parse(fs.readFileSync(PICKS, "utf8")) : {};
function remember(id, style) {
  picks[id] = style;
  fs.writeFileSync(PICKS + ".tmp", JSON.stringify(picks, null, 1));
  fs.renameSync(PICKS + ".tmp", PICKS);
}
// Only a match played to its end counts: the recorder's "end" line says who won.
function keep(id, view) {
  if (!view || view.noGuide || view.won === null || view.seconds < SHORTEST) return false;
  const file = savedFile(id);
  fs.writeFileSync(file + ".tmp", JSON.stringify(view));
  fs.renameSync(file + ".tmp", file);
  return true;
}

// ---- the page
const open = new Set();
let latest = { status: "waiting", id: null, view: null, ms: 0 }, sentAt = Date.now();
const packet = (kind, data) => `event: ${kind}\ndata: ${JSON.stringify(data)}\n\n`;
const tell = (kind, data) => { for (const res of open) res.write(packet(kind, data)); };
const show = (now, at = Date.now()) => { latest = now; sentAt = at; tell("match", { ...latest, age: Date.now() - at }); };

const server = http.createServer((req, res) => {
  const send = (code, type, body) => { res.writeHead(code, { "content-type": type, "cache-control": "no-store" }); res.end(body); };
  if (![`127.0.0.1:${PORT}`, `localhost:${PORT}`].includes(req.headers.host)) return send(403, "text/plain", "Only this computer");
  const url = req.url.split("?")[0];
  if (url === "/") return send(200, "text/html; charset=utf-8", fs.readFileSync(path.join(import.meta.dirname, "page.html")));
  if (url === "/live") {
    res.writeHead(200, { "content-type": "text/event-stream", "cache-control": "no-store" });
    res.write(packet("hello", { bands: BANDS, past: past() }) + packet("match", { ...latest, age: Date.now() - sentAt }));
    open.add(res);
    return req.on("close", () => open.delete(res));
  }
  const pick = /^\/pick\/(\d+_\d{8}-\d{6})\/([a-z-]+)$/.exec(url);
  if (pick && req.method === "POST") {
    if (req.headers.origin && ![`http://127.0.0.1:${PORT}`, `http://localhost:${PORT}`].includes(req.headers.origin)) return send(403, "text/plain", "Only the coach's own page");
    return choose(pick[1], pick[2]) ? send(200, "text/plain", "ok") : send(409, "text/plain", "Not a playstyle of this match");
  }
  const saved = /^\/saved\/(\d+_\d{8}-\d{6})$/.exec(url)?.[1];
  if (saved && fs.existsSync(savedFile(saved))) return send(200, "application/json", fs.readFileSync(savedFile(saved)));
  const image = path.normalize(path.join(ROOT, "site/public", url));
  if (image.startsWith(IMAGES + path.sep) && image.endsWith(".png") && fs.existsSync(image)) return send(200, "image/png", fs.readFileSync(image));
  send(404, "text/plain", "Not here");
});

// Its own Edge window, on the second screen when there is one. The flag lets the ping sound without a first click.
function openWindow(done = () => {}) {
  if (process.argv.includes("--no-window")) return done();
  const ask = "Add-Type -A System.Windows.Forms; $s=[Windows.Forms.Screen]::AllScreens | ? { -not $_.Primary } | select -First 1; if ($s) { $a=$s.WorkingArea; \"$($a.X),$($a.Y),$($a.Width),$($a.Height)\" }";
  execFile("powershell", ["-NoProfile", "-Command", ask], (_, out) => {
    const [x, y, w, h] = (/^-?\d+,-?\d+,\d+,\d+/.exec(out ?? "")?.[0] ?? "").split(",");
    const edge = ["C:/Program Files (x86)", "C:/Program Files"].map((p) => p + "/Microsoft/Edge/Application/msedge.exe").find((p) => fs.existsSync(p));
    const profile = path.join(process.env.LOCALAPPDATA ?? SAVED, "DawngateLiveCoach");
    const child = edge
      ? spawn(edge, [`--app=${URL_}`, `--user-data-dir=${profile}`, "--autoplay-policy=no-user-gesture-required", "--no-first-run", ...(h ? [`--window-position=${x},${y}`, `--window-size=${w},${h}`] : ["--start-maximized"])], { detached: true, stdio: "ignore" })
      : spawn("cmd", ["/c", "start", "", URL_], { detached: true, stdio: "ignore" });
    child.unref();
    done();
  });
}

// ---- following the game
let now = null, stale = null, lastLook = 0, newest = null;
const done = new Set();

function catchUp() { // matches played while the coach was off
  for (const file of recordings(HOSTS)) {
    if (!isClosed(file)) { stale ??= { file, size: sizeNow(file) }; continue; } // running, or the game was closed halfway
    done.add(file);
    if (fs.existsSync(savedFile(idOf(file)))) continue;
    const c = coach(average(), picks[idOf(file)]), t = new Tail(file);
    for (const line of t.read()) c.add(line);
    t.close();
    if (keep(idOf(file), c.view())) say(`Added an earlier match: ${c.view().shaper}`);
  }
}

function feed(lines) { for (const line of lines) { now.coach.add(line); if (line.startsWith("S\t")) now.ms = Number(line.split("\t", 2)[1]); } }
// What the page shows while the match runs: first the playstyle screen, until he picked one, then the coach
function showLive(at) {
  const who = picks[now.id] ? null : now.coach.who();
  show({ status: "live", id: now.id, view: who ? null : now.coach.view(), pick: who && { ...who, styles: stylesFor(who.key) }, ms: now.ms }, at);
}
// He picked: read the match again from its start with that build, so the coach is the same whenever he picks.
function choose(id, style) {
  const who = now?.id === id && !picks[id] ? now.coach.who() : null, found = who && stylesFor(who.key).find((s) => s.id === style && s.full);
  if (!found) return false;
  remember(id, style);
  now.tail.close();
  now.tail = new Tail(now.file);
  now.coach = coach(average(), style);
  feed(now.tail.read());
  say(`Playstyle: ${who.shaper}, ${found.name}`);
  showLive(sentAt);
  return true;
}

function look() {
  if (Date.now() - lastLook > 1000) { lastLook = Date.now(); newest = newestRecording(HOSTS); }
  if (newest && newest !== now?.file && !done.has(newest) && !(stale?.file === newest && sizeNow(newest) === stale.size)) {
    now?.tail.close();
    now = { file: newest, id: idOf(newest), tail: new Tail(newest), coach: coach(average(), picks[idOf(newest)]), ms: 0 };
    say("Match found. Coaching.");
  }
  if (!now) return;
  const lines = now.tail.read();
  if (!lines.length) return;
  feed(lines);
  if (!now.coach.ended()) return showLive();
  const view = now.coach.view();
  const kept = keep(now.id, view);
  if (kept) tell("past", past());
  say(kept ? `Match over: ${view.shaper}. Report card saved.` : "Match over. Not counted (too short, not finished, or no guide for this shaper).");
  show({ status: "over", id: now.id, view, ms: now.ms, kept });
  done.add(now.file);
  now.tail.close();
  now = null;
}

server.on("error", (e) => {
  if (e.code !== "EADDRINUSE") throw e;
  say("The coach is already running. Opening its window.");
  openWindow(() => process.exit(0));
});
server.listen(PORT, "127.0.0.1", () => {
  catchUp();
  say(`Live Coach is on: ${URL_}  (close this window to stop it)`);
  say("Waiting for a match on This PC...");
  openWindow();
  let trouble = "";
  setInterval(() => {
    try { look(); trouble = ""; } catch (e) { if (e.message !== trouble) say(`Problem reading the match, trying again: ${e.message}`); trouble = e.message; }
  }, 250);
});
