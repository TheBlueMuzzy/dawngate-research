// Reads the two files a "This PC" match writes while it runs. Read-only: it never touches the game.
//   matchrec_*.txt  the match recorder (saved to disk about every 5 s of match time)
//   dgsim.log       the match host's own log (every line saved at once)
// Formats: OpenDawngateServer v1.4, gms/core/matchrec/matchrec.h + world.h, gms/engine/damage.cpp.
import fs from "node:fs";
import path from "node:path";

export const RECORD_NAMES = {
  H: "match facts", P: "players at the start", S: "player snapshots", C: "commands", E: "events",
  F: "final counts", X: "end of file", V: "map summary", W: "minion wave fronts", L: "lane paths",
  T: "towers and base", K: "jungle camps", Q: "spirit wells", O: "parasite", R: "wards", U: "every minion and creature",
};

const num = (s) => (s === undefined || s === "-" ? null : Number(s));
const list = (s) => (!s || s === "-" ? [] : s.split(",").map(Number));

// One recorder line -> an object, or null for a line we don't know.
export function parseRecord(line) {
  const f = line.split("\t");
  const t = f[0];
  if (t === "#dgmatchrec") return { type: "#", format: num(f[1]) };
  if (!(t in RECORD_NAMES)) return null;
  if (t === "H") return { type: t, key: f[1], value: f[2] };
  if (t === "P")
    return { type: t, seat: num(f[1]), team: num(f[2]), bot: f[3] === "bot", noun: f[5], shaper: f[6], role: num(f[7]) };
  const r = { type: t, ms: num(f[1]) };
  if (t === "S")
    return { ...r, seat: num(f[2]), state: f[3], x: num(f[4]), y: num(f[5]), hp: num(f[7]), hpMax: num(f[8]),
      res: num(f[9]), resMax: num(f[10]), level: num(f[11]), vim: num(f[12]), vimTotal: num(f[13]), target: f[14],
      seenBy: num(f[15]) };
  if (t === "C") return { ...r, seat: num(f[2]), bot: f[3] === "bot", source: f[4], kind: f[5], slot: num(f[7]) };
  if (t === "E") {
    const e = { ...r, kind: f[2], fields: f.slice(3) };
    if (e.kind === "item")
      Object.assign(e, { seat: num(f[3]), action: f[5], item: f[6], result: f[8], vimBefore: num(f[9]), vimAfter: num(f[10]) });
    if (e.kind === "kill") Object.assign(e, { victim: num(f[3]), killer: num(f[4]), assists: list(f[5]) });
    return e;
  }
  if (t === "K")
    return { ...r, camp: f[2], name: f[3], role: num(f[4]), state: f[5], living: num(f[6]), hp: num(f[7]), hpMax: num(f[8]),
      respawnMs: num(f[9]), knownMs: { 1: num(f[10]), 2: num(f[11]) }, icons: num(f[12]), seenBy: num(f[13]), x: num(f[14]), y: num(f[15]) };
  if (t === "O") return { ...r, state: f[3], hp: num(f[5]), hpMax: num(f[6]), seenBy: num(f[9]) };
  if (t === "Q") return { ...r, well: f[2], owner: num(f[3]), locked: f[4], captureMs: num(f[8]), x: num(f[10]), y: num(f[11]) };
  if (t === "R") return { ...r, ward: f[2], team: num(f[3]), state: f[4], x: num(f[5]), y: num(f[6]) };
  if (t === "U")
    return { ...r, kind: f[2], id: f[3], team: num(f[4]), npc: num(f[5]), x: num(f[6]), y: num(f[7]), hp: num(f[8]),
      hpMax: num(f[9]), where: f[10], seenBy: num(f[11]) };
  if (t === "X") return { ...r, reason: f[2] };
  return { ...r, fields: f.slice(2) };
}

// One dgsim.log line -> {ms, topic, text, hit?}. ms counts from the match host's start, not the match's.
export function parseLog(line) {
  const m = /^\s*(\d+) \[\s*\d+\] (.*)$/.exec(line);
  if (!m) return null;
  const text = m[2];
  const topic = /^([A-Za-z][\w .]{0,24}?)(?: \([^)]*\))?:/.exec(text)?.[1] ?? "other";
  const out = { ms: Number(m[1]), topic, text };
  const d = /^damage: ([0-9A-F]{8}) (\S+) <- ([0-9A-F]{8}) (\S+) ability ([0-9A-F]{8}).* dealt ([\d.]+); hp ([\d.]+) -> ([\d.]+)/.exec(text);
  if (d) out.hit = { target: d[2], attacker: d[4], ability: d[5], dealt: Number(d[6]), hpAfter: Number(d[8]),
    crit: / CRIT/.test(text), lethal: / LETHAL/.test(text) };
  return out;
}

// What the coach may know: a player on `team` sees its own side always, an enemy only while the team sees it.
// The recorder's seenBy: 2 = team 1 sees it, 4 = team 2 sees it.
export const visibleTo = (team, ownerTeam, seenBy) => ownerTeam === team || ((seenBy ?? 0) & (1 << team)) !== 0;

// The match as far as it is written: the last known state of everything.
export class MatchState {
  constructor() {
    Object.assign(this, { facts: {}, seats: {}, now: {}, camps: {}, wells: {}, wards: {}, units: [], unitsMs: -1, parasite: null, events: [], ms: 0, ended: null });
  }
  add(r) {
    if (!r) return;
    if (r.ms > this.ms) this.ms = r.ms;
    if (r.type === "H") this.facts[r.key] = r.value;
    else if (r.type === "P") this.seats[r.seat] = r;
    else if (r.type === "S") this.now[r.seat] = r;
    else if (r.type === "K") this.camps[r.camp] = r;
    else if (r.type === "Q") this.wells[r.well] = r;
    else if (r.type === "O") this.parasite = r;
    else if (r.type === "R") this.wards[r.ward] = r;
    else if (r.type === "U") {
      if (r.ms !== this.unitsMs) Object.assign(this, { units: [], unitsMs: r.ms }); // a new once-a-second list
      this.units.push(r);
    }
    else if (r.type === "E") this.events.push(r);
    else if (r.type === "X") this.ended = r.reason;
  }
  me() {
    return Object.values(this.seats).find((s) => !s.bot) ?? null;
  }
  // Everything the coach may use, as `team` sees it (Muzzy, 2026-12-25: "yes, hide enemies my team can't see").
  // The coach reads ONLY this, never the raw state. When the recorder doesn't say who sees a thing, it's left out.
  fairView(team) {
    const seen = (r) => visibleTo(team, 0, r.seenBy);
    const own = (seat) => this.seats[seat]?.team === team;
    return {
      ms: this.ms,
      players: this.fairPlayers(team),
      // A camp as the minimap shows it: the icon and the respawn time the team knows, health only while in sight.
      camps: Object.values(this.camps).map((c) => ({ camp: c.camp, name: c.name, role: c.role, x: c.x, y: c.y,
        icon: c.icons === null ? null : (c.icons & (1 << team)) !== 0, respawnMs: c.knownMs[team], hp: seen(c) ? c.hp : null })),
      parasite: this.parasite && seen(this.parasite) ? this.parasite : null,
      wards: Object.values(this.wards).filter((w) => w.team === team && w.state === "A"),
      units: this.units.filter((u) => u.team === team || seen(u)),
      events: this.events.filter((e) => e.kind === "kill" || e.kind === "end" || (e.kind === "item" && own(e.seat))),
    };
  }
  // The players as `team` may see them: `now` is null for an enemy out of sight.
  fairPlayers(team) {
    return Object.values(this.seats).map((s) => {
      const n = this.now[s.seat];
      return { seat: s.seat, team: s.team, shaper: s.shaper, now: n && visibleTo(team, s.team, n.seenBy) ? n : null };
    });
  }
}

// Follows a growing file: read() gives the complete lines added since the last call.
export class Tail {
  constructor(file) {
    this.fd = fs.openSync(file, "r");
    this.pos = 0;
    this.rest = Buffer.alloc(0);
  }
  read() {
    const parts = [this.rest];
    const buf = Buffer.alloc(1 << 20);
    for (let n; (n = fs.readSync(this.fd, buf, 0, buf.length, this.pos)) > 0; this.pos += n) parts.push(Buffer.from(buf.subarray(0, n)));
    const all = Buffer.concat(parts);
    const end = all.lastIndexOf(10) + 1;
    this.rest = all.subarray(end);
    return all.subarray(0, end).toString("utf8").split(/\r?\n/).filter(Boolean);
  }
  close() {
    fs.closeSync(this.fd);
  }
}

export const HOSTS = process.env.DAWNGATE_HOSTS ?? "C:/Games/Dawngate/OpenDawngate-opendawngate.com/v1.4/Dawngate-Data/logs/hosts";

// Every recording under Dawngate-Data\logs\hosts, newest first. It goes by the recording, not the folder:
// the game reuses a folder after a launch that closed before the match began.
export function recordings(hosts) {
  if (!fs.existsSync(hosts)) return [];
  const files = fs.readdirSync(hosts, { withFileTypes: true }).filter((d) => d.isDirectory())
    .map((d) => path.join(hosts, d.name)).filter((d) => fs.existsSync(path.join(d, "dgsim.log")))
    .flatMap((d) => fs.readdirSync(d).filter((n) => /^matchrec_.*\.txt$/.test(n)).map((n) => path.join(d, n)));
  const born = new Map(files.map((f) => [f, fs.statSync(f).birthtimeMs]));
  return files.sort((a, b) => born.get(b) - born.get(a));
}
export const newestRecording = (hosts) => recordings(hosts)[0] ?? null;

// A file's size right now. Windows' folder listing lags behind while the game holds the file open.
export function sizeNow(file) {
  const fd = fs.openSync(file, "r");
  try { return fs.fstatSync(fd).size; } finally { fs.closeSync(fd); }
}

// Did the match end? The recorder's last line is then an X line.
export function isClosed(file) {
  const t = new Tail(file);
  try { return t.read().at(-1)?.startsWith("X\t") ?? false; } finally { t.close(); }
}
