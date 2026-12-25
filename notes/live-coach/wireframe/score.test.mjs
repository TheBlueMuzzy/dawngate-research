// node --test notes/live-coach/wireframe/score.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { expected, lead, letter, objectiveLead, score, usualFirst, usualWorkers } from "./score.mjs";
const FOUR = ["items", "vim", "kda", "farm"], TIMES = Array.from({ length: 73 }, (_, i) => i * 30);
const START = { items: 0, vim: 500, kda: 0, farm: 0 };
const par = (t) => ({ taken: expected("objectives", t), workers: usualWorkers(t), first: t >= usualFirst ? usualFirst : null, theyHaveFirst: false });
test("0:00 is an A in every category", () => {
  for (const g of FOUR) assert.equal(letter(score(lead(g, START[g], 0))), "A", g);
  assert.equal(letter(score(objectiveLead({ taken: 0, workers: 0, first: null, theyHaveFirst: false }, 0))), "A");
});
test("exactly on the average is an A all match", () => {
  for (const t of TIMES) { for (const g of FOUR) assert.equal(letter(score(lead(g, expected(g, t), t))), "A", `${g} ${t}`); assert.equal(letter(score(objectiveLead(par(t), t))), "A", `objectives ${t}`); }
});
test("ahead goes up, behind goes down, at every moment", () => {
  const step = { items: 0.2, vim: 80, kda: 1, farm: 4 };
  for (const t of TIMES) {
    for (const g of FOUR) { const e = expected(g, t), s = (v) => score(lead(g, v, t)); assert.ok(s(e + step[g]) > s(e) && s(e) > s(e - step[g]), `${g} ${t}`); }
    const p = par(t), s = (x) => score(objectiveLead({ ...p, ...x }, t));
    assert.ok(s({ taken: p.taken + 1 }) > s({}) && s({}) > s({ taken: p.taken - 1 }), `taken ${t}`);
    assert.ok(s({ workers: p.workers + 4 }) > s({}) && s({}) > s({ workers: p.workers - 4 }), `workers ${t}`);
  }
});
test("the first binding: early is up, late is down, theirs first is down", () => {
  const p = par(900), s = (x, t = 900) => score(objectiveLead({ ...p, ...x }, t));
  assert.ok(s({ first: usualFirst - 200 }) > s({ first: usualFirst }) && s({ first: usualFirst }) > s({ first: null }));
  assert.ok(score(objectiveLead({ ...par(600), theyHaveFirst: true }, 600)) < score(objectiveLead(par(600), 600)));
});
test("far behind reaches F, far ahead reaches S+", () => {
  assert.equal(letter(score(lead("vim", 4500, 900))), "F");
  assert.equal(letter(score(lead("vim", 8600, 900))), "S+");
});
