// node --test tools/live_coach/advisor.test.mjs
import assert from "node:assert/strict";
import test from "node:test";
import { Advisor } from "./advisor.mjs";
import { Bag, guide, items, planFor, stylesFor } from "./build.mjs";

const start = (sk = "salous", foes = [], plan = planFor(sk)) => { const bag = new Bag(), a = new Advisor(sk, plan, foes, bag, "Resilience"); return { a, bag, plan, row: () => a.slots.map((s) => s.n), buy: (n, t) => { bag.buy(n); a.bought(n, t); }, sell: (n, t) => { bag.drop(n); a.sold(n, t); } }; };
const onGuide = (foes = []) => start("salous", foes, planFor("salous", "guide")); // the rules below are tested on a guide build
const foe = (name, kills = 0) => ({ name, kills });

test("a normal match played by the guide keeps the guide's build, for every shaper", () => {
  for (const sk of Object.keys(guide.builds_sim)) {
    const s = start(sk);
    if (!s.plan) continue;
    s.plan.full.forEach((n, i) => { for (let t = 300 + i * 200; t < 500 + i * 200; t += 10) s.a.look(t, 0); s.buy(n, 500 + i * 200); });
    assert.deepEqual(s.row(), s.plan.full, sk);
    assert.equal(s.a.look(2000, 9999).swap, null, sk);
  }
});
test("legendaries bought out of order count, and the next one is the first still missing", () => {
  const s = onGuide();
  s.buy("Conquest", 400);
  const v = s.a.look(401, 0);
  assert.deepEqual(v.slots.map((x) => x.own), [0, 0, 1, 0, 0, 0]);
  assert.equal(v.next, "Judgement");
});
test("a part for a later item makes that item the next one; the starting item doesn't", () => {
  const s = onGuide();
  s.buy("Resilience", 10);
  assert.equal(s.a.look(20, 0).next, "Judgement");
  s.buy("Abolition", 300);
  assert.equal(s.a.look(301, 0).next, "Conquest");
});
test("an off-plan legendary replaces the open flexible item most like it, never the core or something he owns", () => {
  const s = onGuide();
  s.buy("Ambition", 400); s.buy("Adamance", 600);
  assert.ok(s.row().includes("Adamance") && s.row().includes("Ambition"));
  assert.deepEqual(s.row().slice(0, 3), s.plan.core);
});
test("an off-plan advanced item brings in a legendary it builds into", () => {
  const s = onGuide();
  s.buy("Pride", 400);
  const v = s.a.look(401, 0);
  assert.equal(items.get(v.next).builds_from[0], "Pride");
  assert.equal(v.slots.length, 6);
});
test("a team that hits hard with magic brings in Magic Resistance; the row never says a word about the enemy", () => {
  const s = onGuide([foe("Amarynth", 8), foe("Faris"), foe("Fenmore"), foe("Viyana"), foe("Zeri")]);
  let v; for (let t = 301; t < 900; t += 5) v = s.a.look(t, 0);
  assert.ok(s.row().some((n) => items.get(n).stats["Magic Resistance"]), s.row().join());
  assert.ok(!/enem|their|magic|physical|Amarynth/i.test(s.a.why), s.a.why);
});
test("a full bag: sell the starting item first, unless the next item is built from something he holds", () => {
  const s = onGuide();
  for (const n of ["Resilience", ...s.plan.full.slice(0, 5)]) s.buy(n, 1000);
  s.a.slots[5].n = "Justice";
  const v = s.a.look(200, 1300);
  assert.deepEqual([v.swap.out, v.swap.in, v.swap.ready], ["Resilience", "Command", true]);
  s.sell("Resilience", 201);
  assert.equal(s.a.look(202, 1300).swap, null);
});
test("Viridian gets the kill build, and only ever swaps to another damage item", () => {
  const plan = planFor("viridian"), full = ["Destruction", "Conquest", "Judgement", "Dominance", "Potency", "Ambition"];
  const tanks = Array.from({ length: 5 }, (_, i) => ({ name: "Unknown " + i, kills: 1, level: 14, held: ["Order", "Adamance", "Equilibrium"] }));
  const magic = [foe("Desecrator", 9), foe("Cerulean", 6), foe("Mikella", 5), foe("Varion"), foe("Renzo")];
  assert.deepEqual(plan.full, full);
  assert.ok(plan.pool.every((n) => plan.worth(n, 900) > 0));
  for (const foes of [[], tanks, magic]) {
    const s = start("viridian", foes);
    for (let t = 301; t < 1500; t += 5) s.a.look(t, 0);
    assert.deepEqual(s.row().slice(0, 3), full.slice(0, 3));
    assert.ok(s.row().includes("Ambition"), s.row().join()); // his Lifedrain stays
    assert.ok(s.row().every((n) => plan.pool.includes(n)), s.row().join());
  }
});
test("full build: only a clearly better item for this match is worth a sale, and it lands in the same place", () => {
  const s = start("viridian", [foe("Nissa", 9), foe("Cerulean", 6), foe("Mikella", 5), foe("Varion"), foe("Renzo")], planFor("viridian", "guide")); // on the guide's build, not his kill build
  s.plan.full.forEach((n) => s.buy(n, 1500));
  const v = s.a.look(2000, 9999);
  assert.equal(v.swap?.out, "Betrayal"); // his Magic Resistance item, wasted on a physical team
  const { out, in: to } = v.swap, place = s.row().indexOf(out);
  s.sell(out, 2001);
  assert.equal(s.row()[place], to);
});
test("his own sale at a full build: quiet while he shops, his pick takes that place, and it is never the one to sell", () => {
  const s = start("viridian", [foe("Nissa", 9), foe("Vex", 3), foe("Renzo", 3), foe("Desecrator", 6), foe("Moya", 3)]);
  const six = ["Destruction", "Conquest", "Judgement", "Rage", "Potency", "Dominance"];
  six.forEach((n) => s.buy(n, 1500));
  s.sell("Rage", 2296);
  for (let t = 2296; t < 2305; t++) { const v = s.a.look(t, 5188); assert.deepEqual([v.next, v.swap, v.why], [null, null, ""]); } // he is still in the shop
  s.buy("Passion", 2305);
  assert.ok(s.row().includes("Passion") && !s.row().includes("Rage"));
  for (let t = 2305; t < 2333; t++) assert.equal(s.a.look(t, 9999).next, null);
  s.sell("Dominance", 2333); s.buy("Divinity", 2334);
  for (let t = 2334; t < 2425; t++) {
    const v = s.a.look(t, 9999);
    assert.equal(v.next, null); // not "build Dominance again"
    assert.ok(!["Passion", "Divinity"].includes(v.swap?.out) && !["Rage", "Dominance"].includes(v.swap?.in), JSON.stringify(v.swap));
  }
});
test("his own sale with nothing bought after it: the coach fills the place later, not with what he sold", () => {
  const s = start("viridian");
  s.plan.full.forEach((n) => s.buy(n, 1500));
  s.sell("Dominance", 2000);
  assert.equal(s.a.look(2010, 9999).next, null);
  const v = s.a.look(2030, 9999);
  assert.ok(v.next && v.next !== "Dominance" && s.plan.swaps.includes(v.next), v.next);
});
test("every build of his: six legendaries that go together, all rated, and only its own swaps against any team", () => {
  for (const [sk, id] of Object.keys(guide.builds_sim).flatMap((k) => stylesFor(k).filter((s) => s.full && s.id !== "guide").map((s) => [k, s.id]))) {
    const plan = planFor(sk, id);
    assert.equal(new Set(plan.full).size, 6, sk);
    assert.ok(plan.pool.every((n) => items.has(n) && plan.worth(n, 900) > 0), sk);
    const s = start(sk, [foe("Desecrator", 9), foe("Cerulean", 6), foe("Mikella", 5), foe("Varion"), foe("Renzo")], plan);
    for (let t = 301; t < 1500; t += 5) s.a.look(t, 0);
    assert.deepEqual(s.row().slice(0, 3), plan.core, sk);
    assert.ok(s.row().every((n) => plan.pool.includes(n)), s.row().join());
  }
});
test("Freia starts with his fast healing build, then follows the match, but never leaves the style", () => {
  const six = ["Ambition", "Finesse", "Voracity", "Creation", "Ruin", "Passion"], plan = planFor("freia");
  assert.deepEqual(start("freia").row(), six);
  assert.ok(!plan.keep && !plan.pool.includes("Hope") && !plan.pool.includes("Strife"));
  const magic = [foe("Desecrator", 9), foe("Cerulean", 6), foe("Mikella", 5), foe("Varion"), foe("Renzo")], physical = [foe("Nissa", 9), foe("Vex", 3), foe("Moya", 3)];
  for (const foes of [[], magic, physical]) {
    const s = start("freia", foes);
    for (let t = 301; t < 1500; t += 5) s.a.look(t, 0);
    assert.deepEqual(s.row().slice(0, 3), six.slice(0, 3));
    assert.ok(s.row().every((n) => plan.pool.includes(n)), s.row().join());
  }
});
test("an item he chose himself (keep) is never the one to sell", () => {
  const s = start("viridian", [foe("Desecrator", 9), foe("Cerulean", 6), foe("Mikella", 5), foe("Varion"), foe("Renzo")]);
  s.plan.full.forEach((n) => s.buy(n, 1500));
  for (let t = 1800; t < 2400; t += 5) assert.ok(!["Ambition", "Dominance"].includes(s.a.look(t, 9999).swap?.out));
});
test("a part he buys for another item never pushes out an item he chose himself", () => {
  const s = start("viridian");
  ["Destruction", "Conquest", "Judgement", "Aggression"].forEach((n, i) => s.buy(n, 1000 + i));
  assert.ok(s.row().includes("Ambition") && s.row().includes("Dominance"), s.row().join());
});
// The survive swap, on made-up teams: bots never get far ahead, so a real match can't show it
const LOTS = ["Destruction", "Conquest", "Judgement", "Dominance"], stat = (n, s) => items.get(n).stats[s] ?? 0;
const fed = (name, more = {}) => [{ name, kills: 12, held: LOTS, level: 15, ...more }, ...["Nissa", "Renzo", "Mina", "Tess"].map((n) => ({ name: n, kills: 0, held: [], level: 9 }))];
test("one enemy far ahead: every playstyle gets protection against that enemy's damage next, and keeps all but one item", () => {
  for (const sk of ["freia", "viridian", "salous", "petrus", "basko", "desecrator"]) for (const st of stylesFor(sk)) for (const [name, need] of [["Viridian", "Armor"], ["Amarynth", "Magic Resistance"]]) {
    const plan = planFor(sk, st.id), s = start(sk, fed(name), plan), who = `${sk} ${st.id} against ${name}`;
    s.buy(plan.full[0], 600);
    const v = s.a.look(700, 0);
    if (!s.a.saved) { assert.ok(stat(plan.full[0], need) >= 45, `${who}: nothing changed`); continue; }
    assert.ok(stat(v.next, need) >= 20, `${who}: ${v.next}`);
    assert.equal(s.row().length, 6); assert.equal(new Set(s.row()).size, 6, who);
    assert.match(s.a.why, /keeps you alive$/, who);
    assert.ok(!/enem|their|magic|physical/i.test(s.a.why), s.a.why);
    for (let t = 710; t < 1500; t += 10) s.a.look(t, 0);
    assert.ok(s.row().includes(s.a.saved), `${who}: dropped again`);
    assert.ok(plan.full.filter((n) => !s.row().includes(n)).length <= 2, `${who}: ${s.row()}`);
  }
});
test("a burst build gets a damage item that protects, not a pure tank item", () => {
  for (const [name, need] of [["Viridian", "Armor"], ["Amarynth", "Magic Resistance"]]) {
    const s = start("viridian", fed(name), planFor("viridian", "burst")); s.buy("Destruction", 600);
    const n = s.a.look(700, 0).next; assert.ok(stat(n, "Power") > 0 && stat(n, need) >= 25, n);
  }
});
test("no survive swap when he is ahead too, when only kills or only items lead, or early on", () => {
  const plan = planFor("salous", "burst"), saved = (foes, t = 700, me = 0, own = [plan.full[0]]) => { const s = start("salous", foes, plan); own.forEach((n) => s.buy(n, 500)); s.a.me.kills = me; s.a.look(t, 0); return s.a.saved; };
  assert.ok(saved(fed("Viridian")));
  assert.equal(saved(fed("Viridian"), 700, 10), null);
  assert.equal(saved(fed("Viridian", { held: [] })), null);
  assert.equal(saved(fed("Viridian", { kills: 2 })), null);
  assert.equal(saved(fed("Viridian"), 400), null);
});
test("an enemy who keeps killing him counts, also without many items; and a full build sells one flexible item for it", () => {
  const plan = planFor("salous", "burst"), hunted = start("salous", fed("Viridian", { kills: 4, onMe: 3, held: [] }), plan);
  hunted.buy(plan.full[0], 500); hunted.a.look(700, 0); assert.ok(hunted.a.saved);
  const full = start("salous", fed("Viridian", { kills: 9, onMe: 4 }), plan); plan.full.forEach((n) => full.buy(n, 1500));
  const v = full.a.look(1800, 9999); assert.ok(stat(v.swap.in, "Armor") >= 25, JSON.stringify(v.swap)); assert.ok(!plan.core.includes(v.swap.out));
});
test("the playstyle screen: 20 styles with a build, 0 coming soon, and always one to click", () => {
  const all = ["freia", "viridian", "salous", "petrus", "basko", "desecrator"].map(stylesFor), own = all.flat().filter((s) => s.id !== "guide");
  assert.deepEqual([own.filter((s) => s.full).length, own.filter((s) => !s.full).length], [20, 0]);
  for (const list of all) { assert.ok(list.some((s) => s.full)); assert.ok(list.every((s) => /^[a-z-]+$/.test(s.id) && s.name && s.line)); }
  assert.deepEqual(stylesFor("petrus").map((s) => planFor("petrus", s.id).full), stylesFor("petrus").map((s) => s.full));
  assert.equal(planFor("basko", "guide").style, "Guide Build");
});
test("every playstyle rates items by what that style is for, not all of a shaper's styles alike", () => {
  const worth = (sk, id, n) => planFor(sk, id).worth(n, 900) / items.get(n).cost_total;
  for (const sk of ["desecrator", "petrus", "salous", "freia"]) assert.ok(worth(sk, "speedy-cc-tank", "Defiance") > worth(sk, "speedy-cc-tank", "Destruction") + 0.5, sk);
  assert.ok(worth("petrus", "burst", "Destruction") > worth("petrus", "burst", "Defiance") + 0.5);
  for (const sk of Object.keys(guide.builds_sim)) for (const st of stylesFor(sk)) assert.ok(planFor(sk, st.id).passive("Destruction") >= 0);
});
test("a part he holds for a core item is no discount on another item built from it", () => {
  const s = start("viridian"), full = items.get("Rage").cost_total;
  s.buy("Destruction", 500); s.buy("Conquest", 900); s.buy("Aggression", 1000); // for Judgement
  assert.equal(s.a.price("Rage"), full);
  assert.equal(s.a.price("Judgement"), items.get("Judgement").cost_total - items.get("Aggression").cost_total);
  s.buy("Judgement", 1100); s.buy("Aggression", 1200); // Judgement is done: now it is free for Rage
  assert.equal(s.a.price("Rage"), full - items.get("Aggression").cost_total);
});
