// What his team knows about each enemy's items and level: how they were the last time his team saw them outside the fog.
// (Muzzy, 2026-12-25: "you should only be able to operate on information from the last time they were visible")
// Anything bought or sold in the fog waits here, and nothing else in the coach can read it.
import { visibleTo } from "../live_feed/feed.mjs";
import { Bag } from "./build.mjs";

export class LastSeen {
  #hidden = new Map(); // seat -> what they did since they were last seen
  #bags = new Map();
  // foes: [{ seat, team, ... }]. Each gets held (item names) and level, always as last seen.
  constructor(team, foes) {
    this.team = team; this.foes = foes;
    for (const f of foes) { this.#hidden.set(f.seat, []); this.#bags.set(f.seat, new Bag()); f.held = []; f.level = 1; }
  }
  // An enemy bought or sold an item: nobody knows yet
  item(seat, ms, action, name) { this.#hidden.get(seat)?.push({ ms, action, name }); }
  // A snapshot of an enemy. The recorder also marks the dead as seen, so only the living count.
  look(r) {
    const f = this.foes.find((x) => x.seat === r.seat);
    if (!f || r.state === "D" || !visibleTo(this.team, f.team, r.seenBy)) return;
    f.level = r.level;
    const news = this.#hidden.get(f.seat), bag = this.#bags.get(f.seat);
    while (news.length && news[0].ms <= r.ms) { const x = news.shift(); if (x.action === "purchase") bag.buy(x.name); else if (x.action === "sell") bag.drop(x.name); }
    f.held = [...bag.held];
  }
}
