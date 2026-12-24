// Hand-set guide content (moved from the old guide/index.html).
// Map routes, camps, level orders and items come from data/guide.json (tools/guide_data.py).

export type ShaperId = 'basko' | 'petrus' | 'salous' | 'freia' | 'desecrator' | 'viridian'
export const SHAPERS: ShaperId[] = ['basko', 'petrus', 'salous', 'freia', 'desecrator', 'viridian']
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
// Muzzy's picks (only Vanquish is in the sim). Same for every shaper.
export const SPELLS: { lvl: number; names: string[] }[] = [
  { lvl: 1, names: ['Vanquish'] },
  { lvl: 10, names: ['Blink'] },
  { lvl: 20, names: ['Blitz', 'Wither'] },
]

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
  // Muzzy's Duelist page (his screenshots 2026-12-20), Freia: Duelist + 3 triangles. Sockets are not one per cell here,
  // so every spark has its own spot (measured from the screenshot).
  duelist: {
    name: 'Duelist page', passive: 'Duelist', tot: ['Power 10.3'],
    stones: [
      st('Duelist', [[0, 0], [4, 0], [4, 4], [2, 4], [2, 2]], 'passive'),
      st('Power', [[0, 0], [2, 2], [0, 2]], 'Power'),
      // bottom-left 2x2 = two big triangles, split from its bottom-left corner up to the centre (Muzzy)
      st('Power', [[0, 2], [2, 2], [0, 4]], 'Power'),
      st('Power', [[2, 2], [2, 4], [0, 4]], 'Power'),
    ],
    sparks: 'PPP. P.PP PPP. PPPP',
    // Spark centres found by colour in his in-game screenshot (2026-12-21, "positioning ... isn't quite right"),
    // same finder run on the site's picture to cancel its ~0.03 bias. Triangles: 2 sparks each, along the long edge.
    spot: {
      '0,0': [0.38, 0.99], '1,0': [1.4, 0.59], '2,0': [3.02, 0.49],
      '0,1': [0.99, 1.6], '2,1': [2.51, 1.5], '3,1': [3.52, 1.5],
      '0,2': [0.38, 3.02], '1,2': [0.99, 2.41], '2,2': [3.02, 2.51],
      '0,3': [0.99, 3.62], '1,3': [1.6, 3.02], '2,3': [2.51, 3.53], '3,3': [3.52, 3.53],
    },
  },
}
export const SPARK: Record<string, string> = { P: 'Power', H: 'Health', A: 'Armor' }

// The page each shaper uses: best early + mid score in the sim (Warden and Ravager tie for Basko and Salous).
// Desecrator + Viridian: the page the sim ran them on, picked by kit (a tank -> Warden, a ramping physical
// damage dealer -> Ravager); no page was scored for them (UNTESTED_PAGE: the site says so).
// tools/guide_data.py has the same picks for the camp times.
export const PICK: Record<ShaperId, string> = { basko: 'warden', petrus: 'ravager', salous: 'warden', freia: 'duelist', desecrator: 'warden', viridian: 'ravager' }
export const UNTESTED_PAGE: ShaperId[] = ['desecrator', 'viridian']
// Game's pick first back (the sim checked these on the game's build). None checked for Desecrator / Viridian: no row.
export const FIRSTBACK: Partial<Record<ShaperId, string[]>> = { basko: ['Life'], petrus: ['Form'], salous: ['Pride'], freia: ['Form'] }
