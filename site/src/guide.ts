// Hand-set guide content (moved from the old guide/index.html).
// Map routes, camps, level orders and items come from data/guide.json (tools/guide_data.py).

export type ShaperId = 'basko' | 'petrus' | 'salous'
export const SHAPERS: ShaperId[] = ['basko', 'petrus', 'salous']
export const cap = (s: string) => s[0].toUpperCase() + s.slice(1)

// Camp families and their colours (buff colour in game: fish = green Power, fungus = blue Haste, ugger = orange Armor).
export const COL: Record<string, string> = { fish: '#46a758', fungus: '#3e8ce0', ugger: '#e0892b', boar: '#e05f9c' }
export const fam = (id: string) => (id.startsWith('boar') ? 'boar' : id.replace('buff-', '').split('-')[0])
export function nice(id: string) {
  if (id.startsWith('fountain')) return 'Fountain'
  if (id.startsWith('lane')) return id === 'lane-top' ? 'Top lane (gank)' : 'Bottom lane (gank)'
  const f = fam(id)
  if (id.startsWith('buff')) return ({ fish: 'Power buff (green)', fungus: 'Haste buff (blue)', ugger: 'Armor buff (orange)' } as Record<string, string>)[f]
  return ({ fish: 'Fish', fungus: 'Fungus', ugger: 'Ugger', boar: 'Money pigs' } as Record<string, string>)[f] + ' camp'
}

// Spells: learned at levels 1, 10, 20. Text from the OpenDawngate wiki.
export type Spell = { lvl: number; name: string; why: string }
const V: Spell = { lvl: 1, name: 'Vanquish', why: '330 true damage (+30 per level) to a creature, every 75 s. Use it on the big camps, money pigs and Parasite, on the biggest creature.' }
const X: Spell = { lvl: 10, name: 'Blink', why: 'Instantly teleport a short distance, every 300 s (the cooldown only starts if it worked). Over walls, onto a target or out of a gank.' }
const BL: Spell = { lvl: 20, name: 'Blitz', why: '30% faster for 6 s and immune to stuns, roots and slows for 3 s (melee), every 210 s. To chase or escape.' }
const WI: Spell = { lvl: 20, name: 'Wither', why: 'Target shaper 40% slower, attacks 40% slower and deals 30% less damage for 4 s, every 180 s. To win a duel or peel a diver.' }
export const SPELLS: Record<ShaperId, Spell[]> = { basko: [V, X, BL, WI], petrus: [V, X, BL, WI], salous: [V, X, BL, WI] }
export const SPELL_NOTE = 'Your picks: Vanquish, Blink, then Blitz or Wither at 20. Only Vanquish is in the sim.'

// Loadout pages Muzzy built (2026-12-19). Board cells: x right, y down, 0-4.
// Sparks per row: P = Power, H = Health, A = Armor, . = none.
export type Stone = { name: string; pts: [number, number][]; kind: 'passive' | 'Draining' | 'Health' | 'Armor' | 'Power' }
export type Page = { name: string; passive: string; tot: string[]; stones: Stone[]; sparks: string; spot?: Record<string, [number, number]> }
const st = (name: string, pts: [number, number][], kind: Stone['kind']): Stone => ({ name, pts, kind })
export const PAGES: Record<string, Page> = {
  warden: {
    name: 'Warden page', passive: 'Warden', tot: ['Lifedrain 4%', 'Power 4.4', 'Health 34.5'],
    stones: [
      st('Health', [[0, 0], [1, 0], [1, 1], [0, 1]], 'Health'),
      st('Draining', [[1, 0], [4, 0], [4, 2], [3, 2], [3, 1], [1, 1]], 'Draining'),
      st('Draining', [[1, 2], [4, 2], [4, 4], [3, 4], [3, 3], [1, 3]], 'Draining'),
      st('Warden', [[3, 4], [0, 4], [0, 1], [3, 1], [3, 2], [1, 2], [1, 3], [3, 3]], 'passive'),
    ],
    sparks: 'PPPP PHHP HPPP PHHP',
  },
  ravager: {
    name: 'Ravager page', passive: 'Ravager', tot: ['Lifedrain 4%', 'Armor 5.8', 'Power 4', 'Health 27.8'],
    stones: [
      st('Draining', [[0, 3], [0, 0], [2, 0], [2, 1], [1, 1], [1, 3]], 'Draining'),
      st('Draining', [[2, 1], [2, 4], [0, 4], [0, 3], [1, 3], [1, 1]], 'Draining'),
      st('Ravager', [[3, 3], [3, 2], [2, 1], [2, 0], [4, 0], [4, 3]], 'passive'),
      st('Armor', [[2, 1], [3, 2], [3, 3], [2, 3]], 'Armor'),
      st('Health', [[2, 3], [3, 3], [3, 4], [2, 4]], 'Health'),
      st('Health', [[3, 3], [4, 3], [4, 4], [3, 4]], 'Health'),
    ],
    sparks: 'APAP PP.P PPPP PAHH', spot: { '2,2': [2.38, 2.15] },
  },
  adventurer: {
    name: 'Adventurer page', passive: 'Adventurer', tot: ['Lifedrain 4%', 'Power 7.2', 'Armor 2'],
    stones: [
      st('Power', [[0, 2], [1, 2], [1, 3], [0, 3]], 'Power'),
      st('Power', [[3, 2], [4, 2], [4, 3], [3, 3]], 'Power'),
      st('Draining', [[1, 0], [4, 0], [4, 2], [3, 2], [3, 1], [1, 1]], 'Draining'),
      st('Draining', [[3, 2], [0, 2], [0, 0], [1, 0], [1, 1], [3, 1]], 'Draining'),
      st('Adventurer', [[4, 4], [0, 4], [0, 3], [1, 3], [1, 2], [3, 2], [3, 3], [4, 3]], 'passive'),
    ],
    sparks: 'PPPP PPPP APPA PPPP',
  },
}
export const SPARK: Record<string, { name: string; col: string; short: string }> = {
  P: { name: 'Power', col: '#46a758', short: 'Pwr' },
  H: { name: 'Health', col: '#c8383d', short: 'HP' },
  A: { name: 'Armor', col: '#c8383d', short: 'Arm' },
}
export const STONE_COL: Record<Stone['kind'], string> = { passive: '#8a6d2c', Draining: '#5b4592', Health: '#7a3236', Armor: '#8a5a2a', Power: '#3d6b45' }

// Early + mid score (average of the first clear/gank and the level-8 fight) per page per shaper.
export const SCORE: Record<ShaperId, Record<string, number>> = {
  basko: { warden: 0.301, ravager: 0.296, adventurer: 0.266 },
  petrus: { warden: 0.235, ravager: 0.265, adventurer: 0.23 },
  salous: { warden: 0.195, ravager: 0.184, adventurer: 0.157 },
}
export const PICK: Record<ShaperId, string> = { basko: 'warden', petrus: 'ravager', salous: 'warden' }
export const PICKNOTE: Record<ShaperId, string> = {
  basko: 'Warden and Ravager are a tie for Basko (0.005 apart). Either works; Warden scores a hair higher.',
  petrus: "Ravager is Petrus's best page: his spin keeps him dealing damage, so Ravager's Power ramps up.",
  salous: 'Warden and Ravager are a tie for Salous (0.011 apart). Warden scores a hair higher.',
}
export const FIRSTBACK: Record<ShaperId, string[]> = { basko: ['Life'], petrus: ['Form'], salous: ['Pride'] }
