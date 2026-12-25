// Plays a finished recording back as if the game were writing it right now, to try the coach without playing.
//   node tools/live_coach/demo.mjs <match folder> [--speed 10] [--from <second, 0>] [--no-window]
// It starts its own coach (port 5311) with a throwaway folder: nothing is added to Your Average.
import { spawn } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
const arg = (k, d) => (process.argv.includes(k) ? process.argv[process.argv.indexOf(k) + 1] : d);
const dir = process.argv[2], speed = Number(arg("--speed", 10)), from = Number(arg("--from", 0)) * 1000;
const name = fs.readdirSync(dir).find((n) => /^matchrec_/.test(n)), tmp = fs.mkdtempSync(path.join(os.tmpdir(), "coach-demo-"));
const host = path.join(tmp, "hosts/1"), saved = path.join(tmp, "saved");
fs.mkdirSync(host, { recursive: true });
const child = spawn(process.execPath, [path.join(import.meta.dirname, "server.mjs"), ...process.argv.filter((a) => a === "--no-window")],
  { stdio: "inherit", env: { ...process.env, DAWNGATE_HOSTS: path.join(tmp, "hosts"), COACH_SAVED: saved, COACH_PORT: "5311" } });
const stop = () => { child.kill(); fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); process.exit(0); };
process.on("SIGINT", stop);
const lines = fs.readFileSync(path.join(dir, name), "utf8").split(/\r?\n/).filter(Boolean), ms = (l) => (/^[HP#]/.test(l) ? 0 : Number(l.split("\t", 2)[1]));
await new Promise((r) => setTimeout(r, 1500));
fs.writeFileSync(path.join(host, "dgsim.log"), "");
for (let i = 0, upTo = from; i < lines.length; upTo += 5000) { // the game saves about every 5 seconds
  let j = i;
  while (j < lines.length && !(ms(lines[j]) > upTo)) j++;
  if (j > i) fs.appendFileSync(path.join(host, name), lines.slice(i, j).join("\n") + "\n");
  i = j;
  await new Promise((r) => setTimeout(r, 5000 / speed));
}
console.log("Recording finished. Press Ctrl+C to close.");
