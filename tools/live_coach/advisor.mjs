// Which items to aim for, right now. It starts from the guide's build and adapts it to what he really buys and to this match.
// Every legendary gets a rating in Vim, made of five parts:
//   worth   what it is worth to this shaper at this minute (results/coach_worth.json; items that grow count what they grow to)
//   match   how much better or worse it does against this enemy team, counting who is getting kills (results/coach_threat.json),
//           and what their items change: more Armor or Magic Resistance than usual makes some piercing items better
//   fit     how well its stats fill what the guide's build still misses, after what he already owns
//   plan    a head start for the guide's own items: the sim tested those together
//   price   minus the Vim it still costs
// Enemy items and levels are only what his team last saw outside the fog (seen.mjs). Their kills are live.
// The enemy team only moves the ratings. No message ever talks about it (Muzzy, 2026-12-25).
import { isFinal, items, json } from "./build.mjs";

export const TUNE = {
  adaptFrom: 300, // seconds: before this the guide's build stands
  core: 600, flex: 300, // head start of the guide's core and flexible items
  priceFades: 0.1, // with every legendary he owns the price counts 10% less: places run out before Vim does
  whySeconds: 60, // how long the row says what changed
  fit: 500, // from no fit at all to a perfect fit
  match: 0.5, matchMost: 600, // half of what the duel table says, and never more than this
  pierceMost: 1500, // what enemy items can change for one item, at most
  gearSoft: 6000, // Vim: enemies with more items count for more, but a lead only matters next to this much. Early on, one item isn't a lead
  switchGain: 400, // an item in the row only changes when this match speaks at least this much more for another one
  sellGain: 600, sellShift: 600, // full build: selling a legendary needs one rated this much higher, and this much of it because of this match
  sellQuiet: 20, // seconds after he sells a legendary himself: he is still shopping, so no advice
};
const threat = json("results/coach_threat.json").shapers;
// What one point of a stat costs in the shop, from the basic and advanced items
const RATE = { Health: 2.6, "Health Regen per 5 Seconds": 24, Armor: 21, "Magic Resistance": 17, Power: 38, Haste: 28, "Defense Penetration": 24, Mastery: 36, "Movement Speed (%)": 68, "Lifedrain (%)": 55 };
const STATS = Object.keys(RATE), sum = (a) => a.reduce((x, y) => x + y, 0);
const vector = (n) => STATS.map((s) => (items.get(n)?.stats?.[s] ?? 0) * RATE[s]);
const alike = (a, b) => { const l = Math.sqrt(sum(a.map((x) => x * x)) * sum(b.map((x) => x * x))); return l ? sum(a.map((x, i) => x * b[i])) / l : 0; };
export const partOf = (n) => items.get(n)?.builds_from?.[0] ?? null; // a legendary's advanced item, an advanced item's basic
const SLOTS = 6;

// Getting through Armor and Magic Resistance.
// What an average shaper has without items, at level 1 and per level more (data/shapers_*.json)
const BASE = { Armor: [16.6, 3.05], "Magic Resistance": [33, 0.4] };
// What the item texts say, besides the penetration in their stats. ofItems: ignores this share of what the enemy's items give.
// cut: lowers all of it by this share (Judgement goes up to 20%, a little less on average). flat: takes off this many points.
const PIERCE = { Rage: { ofItems: 0.5 }, Destruction: { flat: 30 }, Judgement: { cut: 0.15 } };
const PIERCE_MAGIC = { Betrayal: { flat: 15 }, Valor: { flat: 15 }, Retribution: { flat: 15 }, Oppression: { flat: 30 } }; // these only lower Magic Resistance
const MAGIC = new Set(["desecrator"]); // the shapers with a guide who deal mostly magical damage; the others deal physical
const finals = [...items.values()].filter((i) => isFinal(i.name));
// Armor or Magic Resistance that one Vim of average legendaries gives (the sim's average enemy buys the same way)
const usualPerVim = (stat) => sum(finals.map((i) => (i.stats?.[stat] ?? 0) / i.cost_total)) / finals.length;
// How much more damage he does with item n, as a share, to someone with this much defence from level and from items
export function pierceGain(n, base, fromItems, magic) {
  const p = PIERCE[n] ?? (magic ? PIERCE_MAGIC[n] : null) ?? {}, flat = (items.get(n)?.stats?.["Defense Penetration"] ?? 0) + (p.flat ?? 0), all = base + fromItems;
  const left = Math.max(0, (all - fromItems * (p.ofItems ?? 0)) * (1 - (p.cut ?? 0)) - flat);
  return (100 + all) / (100 + left) - 1;
}

export class Advisor {
  // sk: the shaper's key. plan: planFor(sk). foes: [{ name, kills, held, level }], live; held and level as last seen. startItem: the guide's first buy.
  constructor(sk, plan, foes, bag, startItem) {
    Object.assign(this, { plan, foes, bag, startItem, kits: threat[sk]?.vs_kits ?? {}, all: threat[sk]?.groups ?? {}, boughtAt: {}, advised: new Set(plan.full), why: "", whyAt: -1e9, swap: null, pool: plan.pool, chosen: new Set(), soldOff: new Set(), soldAt: -1e9 });
    this.magic = MAGIC.has(sk); this.stat = this.magic ? "Magic Resistance" : "Armor"; this.usual = usualPerVim(this.stat);
    // What 1.0 (= 100%) more damage is worth to him: the sim measured Destruction's passive, which is 30 penetration and nothing else,
    // around 15:00, level 11, against an enemy with 7,000 Vim of items
    this.damageWorth = plan.passive("Destruction") / ((100 + this.base(11) + 7000 * this.usual) / (70 + this.base(11) + 7000 * this.usual) - 1);
    this.slots = plan.full.slice(0, SLOTS).map((n) => ({ n, core: plan.core.includes(n) ? 1 : 0, home: n })); // home: the guide's item for this place
  }
  owns(n) { return this.bag.held.includes(n); }
  base(level) { const [first, more] = BASE[this.stat]; return first + more * (level - 1); }
  // How much an enemy counts: kills, and how much their items cost compared with their team's average
  weight(f) {
    const spent = (x) => sum((x.held ?? []).map((n) => items.get(n).cost_total)), mean = sum(this.foes.map(spent)) / this.foes.length;
    return (1 + f.kills) * (spent(f) + TUNE.gearSoft) / (mean + TUNE.gearSoft);
  }
  // What their items change for item n: piercing this enemy, against piercing one who spent the same Vim the usual way.
  // So buys still hidden in the fog never make an enemy look softer than they are.
  pierce(n, f) {
    if (!f.held?.length) return 0;
    const has = sum(f.held.map((x) => items.get(x).stats?.[this.stat] ?? 0)), usual = sum(f.held.map((x) => items.get(x).cost_total)) * this.usual, base = this.base(f.level ?? 1);
    return (pierceGain(n, base, has, this.magic) - pierceGain(n, base, usual, this.magic)) * this.damageWorth;
  }
  match(n) {
    let v = 0, w = 0, p = 0, all = 0;
    for (const f of this.foes) {
      const x = this.kits[f.name]?.items?.[n], mean = this.all[n]?.all, much = this.weight(f);
      p += much * this.pierce(n, f); all += much;
      if (x == null || mean == null) continue;
      v += much * (x - mean); w += much;
    }
    const within = (x, most) => Math.max(-most, Math.min(most, x));
    return (w ? within((TUNE.match * v) / w, TUNE.matchMost) : 0) + (all ? within(p / all, TUNE.pierceMost) : 0);
  }
  mine(...without) { return this.bag.held.filter((x) => isFinal(x) && !without.includes(x)); }
  fit(n, have) { // the guide's six items, minus the legendaries he has = what is still missing
    have = have.map(vector); const goal = this.plan.full.map(vector);
    const need = STATS.map((_, i) => Math.max(0, sum(goal.map((g) => g[i])) - sum(have.map((h) => h[i]))));
    return TUNE.fit * alike(vector(n), need);
  }
  value(n, t, without) { return this.plan.worth(n, this.owns(n) ? (this.boughtAt[n] ?? t) : t, t) + this.match(n) + this.fit(n, this.mine(n, without)); }
  // How much this match and his own buys speak for an item, compared with a normal match played by the guide.
  // The guide's six were tested together, so a rating alone never changes them: something has to be different this time.
  shift(n, without) { const have = this.mine(n, without), script = this.plan.full.filter((x) => x !== n && x !== without).slice(0, have.length); return this.match(n) + this.fit(n, have) - this.fit(n, script); }
  rating(n, t) { return this.value(n, t) + (this.plan.core.includes(n) ? TUNE.core : this.plan.full.includes(n) ? TUNE.flex : 0) - this.bag.cost(n) * (1 - TUNE.priceFades * this.mine().length); }
  best(names, t) { return names.map((n) => [n, this.rating(n, t)]).sort((a, b) => b[1] - a[1])[0] ?? null; }
  // The places in the row that may still change: flexible ones first, the core only when nothing else is left
  open() { const free = this.slots.filter((s) => !this.owns(s.n)), flex = free.filter((s) => !s.core); return flex.length ? flex : free; }
  say(t, words) { this.why = words; this.whyAt = t; }
  put(slot, n) { slot.n = n; slot.sold = null; slot.core = this.plan.core.includes(n) ? 1 : 0; }

  // He bought something (the bag already holds it).
  bought(n, t) {
    if (isFinal(n)) { this.boughtAt[n] = t; this.soldOff.delete(n); }
    const planned = this.slots.find((s) => s.n === n);
    if (planned) { planned.sold = null; return; }
    if (isFinal(n)) this.chosen.add(n); // his own pick: the coach never tells him to sell it (Muzzy, 2026-12-26)
    if (isFinal(n)) { // it takes the place of the item that does the most similar job
      const slot = this.slots.find((s) => s.sold && !this.owns(s.n)) ?? this.open().sort((a, b) => alike(vector(b.n), vector(n)) - alike(vector(a.n), vector(n)))[0];
      if (slot) { this.say(t, `${n} takes the place of ${slot.sold ?? slot.n}`); this.put(slot, n); }
    } else if (partOf(n) && !this.slots.some((s) => !this.owns(s.n) && partOf(s.n) === n)) { // an advanced item no open place needs
      const into = this.best(items.get(n).builds_into.map((b) => b.name).filter((x) => !this.owns(x) && this.plan.worth(x, t) != null), t);
      const kept = (s) => (this.plan.keep?.includes(s.n) ? 1 : 0), slot = this.open().sort((a, b) => kept(a) - kept(b) || this.rating(a.n, t) - this.rating(b.n, t))[0];
      if (into && slot) { this.say(t, `${into[0]} is the best use of ${n}`); this.put(slot, into[0]); }
    }
  }
  // He sold something (the bag no longer holds it).
  sold(n, t) {
    const slot = this.slots.find((s) => s.n === n);
    if (!slot || !isFinal(n)) return;
    this.soldOff.add(n); this.chosen.delete(n);
    if (this.swap?.out === n) { this.say(t, `${this.swap.in} takes the place of ${n}`); this.put(slot, this.swap.in); } // the coach's own advice
    else { slot.sold = n; this.soldAt = t; this.why = ""; } // his own idea: wait and see what he buys
  }
  // Items it may bring in: never one he sold
  choices() { return this.pool.filter((n) => !this.soldOff.has(n)); }
  // He sold something himself and hasn't filled the place: after a while, suggest what fits best there
  refill(t) {
    for (const slot of this.slots.filter((s) => s.sold && !this.owns(s.n))) {
      const sold = slot.sold, to = this.best(this.choices().filter((x) => !this.slots.some((s) => s.n === x)), t)?.[0];
      if (to) { this.advised.add(to); this.put(slot, to); this.say(t, `${to} takes the place of ${sold}`); }
    }
  }
  // Once a second: does the match ask for something else? Then what to buy next, and what is in the way.
  look(t, vim) {
    const held = this.bag.held, row = () => this.slots.map((s) => ({ n: s.n, core: s.core, own: this.owns(s.n) ? 1 : 0 }));
    if (t - this.soldAt < TUNE.sellQuiet && this.slots.some((s) => s.sold)) { this.swap = null; return { slots: row(), next: null, why: "", swap: null }; }
    this.refill(t);
    if (t > TUNE.adaptFrom) {
      const slot = this.slots.filter((s) => !s.core && !this.plan.keep?.includes(s.n) && !this.owns(s.n) && !held.includes(partOf(s.n))).sort((a, b) => this.rating(a.n, t) - this.rating(b.n, t))[0];
      const inGuide = slot && this.plan.full.includes(slot.n), now = slot && this.rating(slot.n, t);
      // Always measured against the guide's item for this place, so one change never opens the door to an item this match says nothing about
      const other = slot && this.best(this.choices().filter((n) => !this.slots.some((s) => s.n === n) && (n === slot.home || this.shift(n) - this.shift(slot.home) >= TUNE.switchGain)), t);
      if (other && other[1] - now >= (inGuide ? 0 : TUNE.switchGain)) { this.say(t, `${other[0]} instead of ${slot.n}: a better fit right now`); this.advised.add(other[0]); this.put(slot, other[0]); }
    }
    const next = this.next(), junk = this.spare();
    this.swap = null;
    if (next) {
      const part = partOf(next), buy = held.includes(part) || vim >= this.bag.cost(next) ? next : part;
      const usesHeld = held.includes(part) || held.includes(partOf(part)); // then the new item goes where its part was
      if (held.length >= SLOTS && !usesHeld && junk) this.swap = { out: junk, in: buy, cost: this.bag.cost(buy) - Math.floor(items.get(junk).cost_total / 2) };
    } else if (held.filter(isFinal).length >= SLOTS) {
      let top = null;
      for (const out of held) for (const n of this.choices()) {
        if (held.includes(n) || this.chosen.has(out) || this.plan.keep?.includes(out) || this.plan.worth(out, t) == null) continue;
        const gain = this.value(n, t, out) - this.value(out, t, out);
        if (this.advised.has(out) && this.shift(n, out) - this.shift(out, out) < TUNE.sellShift) continue;
        if (gain >= TUNE.sellGain && gain > (top?.gain ?? 0)) top = { out, in: n, gain, cost: items.get(n).cost_total - Math.floor(items.get(out).cost_total / 2) };
      }
      this.swap = top;
    }
    if (this.swap) this.swap.ready = vim >= this.swap.cost;
    return { slots: row(), next, why: t - this.whyAt < TUNE.whySeconds ? this.why : "", swap: this.swap };
  }
  // The item he is already building comes first, then the order of the row.
  next() {
    const open = this.slots.filter((s) => !this.owns(s.n)).map((s) => s.n), held = this.bag.held;
    return open.find((n) => held.includes(partOf(n))) ?? open.find((n) => { const b = partOf(partOf(n)); return b !== this.startItem && held.includes(b); }) ?? open[0] ?? null;
  }
  // The cheapest thing in his bag that nothing in the row builds from
  spare() {
    const open = this.slots.filter((s) => !this.owns(s.n)).map((s) => s.n), used = new Set(open.flatMap((n) => [partOf(n), partOf(partOf(n))]));
    const loose = this.bag.held.filter((n) => !isFinal(n)).sort((a, b) => items.get(a).cost_total - items.get(b).cost_total);
    return loose.find((n) => !used.has(n)) ?? loose.find((n) => n === this.startItem) ?? null;
  }
}
