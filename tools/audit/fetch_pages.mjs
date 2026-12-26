// More all-human match pages (public, no login), slowly, into results/live_feed/pages (git-ignored: they hold player names).
// node tools/audit/fetch_pages.mjs [most, 420]     Only fetches what is missing.
import fs from "node:fs";
const S = "https://opendawngate.com/api/site/games", D = import.meta.dirname + "/../../results/live_feed/pages", MOST = Number(process.argv[2] ?? 420);
const wait = () => new Promise((r) => setTimeout(r, 700)), ids = [];
fs.mkdirSync(D, { recursive: true });
for (let before = null, n = 0; n < 80; n++) {
  await wait();
  const r = await fetch(S + (before ? `?before=${before}` : ""));
  if (!r.ok) { console.log("list stopped", r.status); break; }
  const l = await r.json();
  for (const m of l.matches) if (m.seats.filter((s) => !s.bot).length === 10 && m.durationSec >= 1200) ids.push(m.id);
  if (!l.more || l.nextBefore === before) break;
  before = l.nextBefore;
}
let got = 0;
for (const id of ids.slice(0, MOST)) {
  const f = `${D}/${id}.json`;
  if (fs.existsSync(f)) continue;
  await wait();
  const r = await fetch(`${S}/${id}`);
  if (!r.ok) { console.log("stopped", r.status); break; }
  fs.writeFileSync(f, await r.text()); got++;
}
console.log("all-human matches", ids.length, "new", got);
