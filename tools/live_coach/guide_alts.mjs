// The guide site's "only if needed" swaps, from the coach's own survive rule, so the site and the coach give the same advice.
// For every playstyle at six items: one enemy who keeps killing him with physical damage, then one who deals magic damage -> what does the coach sell, and for what?
//   node tools/live_coach/guide_alts.mjs   -> results/guide_alts.json (read by tools/guide_data.py)
import fs from "node:fs";
import path from "node:path";
import { Advisor } from "./advisor.mjs";
import { Bag, ROOT, items, planFor, stylesFor } from "./build.mjs";

const fed = (name) => [{ name, kills: 9, onMe: 4, held: ["Destruction", "Conquest", "Judgement", "Dominance"], level: 15 }, ...["Nissa", "Renzo", "Mina", "Tess"].map((n) => ({ name: n, kills: 0, held: [], level: 9 }))];
const out = {};
for (const sk of ["basko", "petrus", "salous", "freia", "desecrator", "viridian"]) for (const st of stylesFor(sk)) {
  const rows = {};
  for (const [kind, name, need] of [["AR", "Viridian", "Armor"], ["MR", "Amarynth", "Magic Resistance"]]) {
    const plan = planFor(sk, st.id), bag = new Bag(), a = new Advisor(sk, plan, fed(name), bag, "Resilience");
    plan.full.forEach((n, i) => { bag.buy(n); a.bought(n, 1500 + i); });
    const { swap } = a.look(1800, 9999);
    if (swap && (items.get(swap.in).stats[need] ?? 0) > (items.get(swap.out).stats[need] ?? 0)) rows[kind] = { sell: swap.out, item: swap.in };
  }
  (out[sk] ??= {})[st.id] = rows;
}
fs.writeFileSync(path.join(ROOT, "results/guide_alts.json"), JSON.stringify(out, null, 1) + "\n");
for (const sk in out) for (const id in out[sk]) console.log(sk, id, JSON.stringify(out[sk][id]));
