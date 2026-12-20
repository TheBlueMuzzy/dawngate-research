import { useEffect, useState } from 'react'
import data from './data/guide.json'
import { cap, COL, fam, FIRSTBACK, nice, PAGES, PICK, PICKNOTE, SCORE, SHAPERS, SPARK, SPELLS, SPELL_NOTE, STONE_COL, type ShaperId } from './guide'
import { abilityImg, campImg, itemImg, loadoutImg, mapArt, portraitImg, spellImg } from './art'

type Pt = [number, number]
type ShaperData = {
  route: string[]; lane: string; levels: string[]; abilities: Record<string, string>
  legs: { from: string; to: string; m: number; pts: Pt[] }[]
  stops: { id: string; x: number; y: number }[]
}
type Item = { cost: number; stats: Record<string, number>; from: string[]; passives: string[] }
const D = data as unknown as {
  image_size: [number, number]
  camps: { id: string; x: number; y: number; name: string }[]
  shapers: Record<ShaperId, ShaperData>
  items: Record<string, Item>
  builds: { start: { items: string[] }; shapers: Record<ShaperId, { core: string[]; offensive: string[]; defensive: string[] }> }
}
const CAMP_ICON: Record<string, string> = {
  'buff-fish': 'Scarscale the Great (fish buff)', 'buff-fungus': 'The Shroomling Queen (fungus buff)', 'buff-ugger': 'The Ugger Chieftain (ugger buff)',
  fish: 'Fish (medium)', fungus: 'Fungus (medium)', ugger: 'Ugger (medium)', boar: 'Money pig (large)',
}
const SLOT_COL:Record<string, string> = { Q: '#e5484d', W: '#3e8ce0', E: '#46a758', R: '#d9b45a' }

function useShaper(): ShaperId {
  const read = () => (SHAPERS.includes(location.hash.slice(1) as ShaperId) ? (location.hash.slice(1) as ShaperId) : 'basko')
  const [sh, setSh] = useState<ShaperId>(read)
  useEffect(() => {
    const on = () => setSh(read())
    addEventListener('hashchange', on)
    return () => removeEventListener('hashchange', on)
  }, [])
  return sh
}

// An icon with a text fallback when the picture is missing.
function Icon({ src, label, size = 40, round, fit }: { src?: string; label: string; size?: number; round?: boolean; fit?: boolean }) {
  return src
    ? <img className={'icon' + (round ? ' round' : '') + (fit ? ' fit' : '')}src={src} alt={label} title={label} width={size} height={size} />
    : <span className={'icon none' + (round ? ' round' : '')} style={{ width: size, height: size }} title={label}>{label.slice(0, 2)}</span>
}

function Header({ sh }: { sh: ShaperId }) {
  return (
    <header className="band"><div className="wrap">
      <div>
        <h1>Dawngate jungle guide</h1>
        <p>{cap(sh)}: first clear, loadout, level-ups, spells and items (Mortal side).</p>
      </div>
      <nav aria-label="Shaper">
        {SHAPERS.map(s => (
          <a key={s} href={'#' + s} aria-current={s === sh}>
            <Icon src={portraitImg(s)} label={cap(s)} size={56} />
            <span>{cap(s)}</span>
          </a>
        ))}
      </nav>
    </div></header>
  )
}

function MapView({ sh }: { sh: ShaperId }) {
  const S = D.shapers[sh]
  const [W, H] = D.image_size
  const all = S.legs.flatMap(l => l.pts)
  const xs = all.map(p => p[0]), ys = all.map(p => p[1])
  const x0 = Math.max(0, Math.min(...xs) - 60), x1 = Math.min(W, Math.max(...xs) + 60)
  const y0 = Math.max(0, Math.min(...ys) - 60), y1 = Math.min(H, Math.max(...ys) + 50)
  const m = mapArt()
  const last = S.stops.length - 1
  return (
    <div>
      <figure>
        <svg className="map" viewBox={`${x0} ${y0} ${x1 - x0} ${y1 - y0}`} role="img" aria-label={`Map with ${cap(sh)}'s first jungle clear`}>
          <image href={m ? m.src : import.meta.env.BASE_URL + 'img/map/route-map.png'} x={0} y={0} width={W} height={H} />
          <rect x={0} y={0} width={W} height={H} fill="#000" opacity={0.2} />
          {D.camps.filter(c => c.x >= x0 && c.x <= x1 && c.y >= y0 && c.y <= y1).map(c => {
            const f = fam(c.id), big = c.id.startsWith('buff') || f === 'boar'
            return <circle key={c.id} cx={c.x} cy={c.y} r={big ? 9 : 6} fill={COL[f]} opacity={0.45} />
          })}
          {S.legs.map((l, i) => {
            const p = l.pts.map(q => q.join(',')).join(' '), end = i === S.legs.length - 1
            return <g key={i}>
              <polyline points={p} fill="none" stroke="#000" strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" opacity={0.55} />
              <polyline points={p} fill="none" stroke={end ? '#e5484d' : '#fff'} strokeWidth={3.2} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={end ? '7 6' : undefined} />
            </g>
          })}
          {S.stops.map((p, i) => {
            if (i === 0) return <g key={i}><circle cx={p.x} cy={p.y} r={11} fill="#e5484d" stroke="#fff" strokeWidth={2} /><text x={p.x} y={p.y + 4} textAnchor="middle" fontSize={11} fontWeight={700} fill="#fff">GO</text></g>
            if (i === last) return <g key={i}><circle cx={p.x} cy={p.y} r={11} fill="#111" stroke="#e5484d" strokeWidth={3} /><text x={p.x} y={p.y + 4} textAnchor="middle" fontSize={10} fontWeight={700} fill="#fff">⚔</text></g>
            return <g key={i}><circle cx={p.x} cy={p.y} r={11} fill={COL[fam(p.id)]} stroke="#fff" strokeWidth={2} /><text x={p.x} y={p.y + 4.5} textAnchor="middle" fontSize={12.5} fontWeight={700} fill="#111">{i}</text></g>
          })}
        </svg>
      </figure>
      <ol className="legs">
        {S.stops.slice(1).map((p, i) => {
          const end = i === S.stops.length - 2
          return <li key={i}><b style={{ background: end ? '#e5484d' : COL[fam(p.id)], color: end ? '#fff' : '#111' }}>{end ? '⚔' : i + 1}</b>{!end && <Icon src={campImg(CAMP_ICON[(p.id.startsWith('buff') ? 'buff-' : '') + fam(p.id)])} label={nice(p.id)} size={30} />}{nice(p.id)}</li>
        })}
      </ol>
    </div>
  )
}

function Levels({ sh }: { sh: ShaperId }) {
  const S = D.shapers[sh], A = S.abilities, L = S.levels
  const first5 = L.slice(0, 5)
  const pri = ['Q', 'W', 'E'].sort((a, b) => first5.filter(x => x === b).length - first5.filter(x => x === a).length || first5.indexOf(a) - first5.indexOf(b))
  return (
    <div className="panel">
      <h2>Level-up order</h2>
      <div className="abil">
        <Icon src={abilityImg(sh, 'passive')} label={'Passive: ' + A.PASSIVE} size={44} />
        <span><small>Passive</small>{A.PASSIVE}</span>
      </div>
      <div className="lv">
        <span className="h" />
        {L.map((_, i) => <span key={i} className="h">{i + 1}</span>)}
        {['Q', 'W', 'E', 'R'].map(k => [
          <span key={k} className="k"><Icon src={abilityImg(sh, k)} label={`${k}: ${A[k]}`} size={28} /><b>{k}</b></span>,
          ...L.map((a, i) => a === k ? <span key={k + i} className="on" style={{ background: SLOT_COL[k] }}>{k}</span> : <span key={k + i} />),
        ])}
      </div>
      <div className="max">
        <b>Max:</b>
        {pri.map((k, i) => <span key={k} className="maxstep">{i > 0 && <i>›</i>}<Icon src={abilityImg(sh, k)} label={k} size={32} /><span>{k} {A[k]}</span></span>)}
        <span className="maxstep"><i>·</i><Icon src={abilityImg(sh, 'R')} label="R" size={32} /><span>R {A.R} at 6, 11, 16</span></span>
      </div>
      <p className="note">Levels 1–5 are the sim's best order out of 126. After 5: ultimate at 6, 11 and 16; the other points max the ability you put most into first (the sim's rule, not yet tested on its own).</p>
    </div>
  )
}

function Spells({ sh }: { sh: ShaperId }) {
  const L = SPELLS[sh]
  const byLvl = [1, 10, 20].map(l => L.filter(s => s.lvl === l))
  return (
    <div className="panel">
      <h2>Spells</h2>
      <div className="spells">
        {byLvl.map((g, i) => (
          <div className="spell" key={i}>
            <em>Level {g[0].lvl}</em>
            {g.map((s, j) => (
              <div key={s.name} className="sp">
                {j > 0 && <div className="or">or</div>}
                <div className="sphead"><Icon src={spellImg(s.name)} label={s.name} size={40} /><b>{s.name}</b></div>
                <p>{s.why}</p>
              </div>
            ))}
          </div>
        ))}
      </div>
      <p className="note">{SPELL_NOTE}</p>
    </div>
  )
}

function Board({ k }: { k: string }) {
  const P = PAGES[k], rows = P.sparks.split(' ')
  return (
    <svg className="page" viewBox="-0.1 -0.1 4.2 4.2" role="img" aria-label={P.name}>
      <rect x={0} y={0} width={4} height={4} rx={0.08} fill="#1f2a6b" />
      {P.stones.map((s, i) => (
        <polygon key={i} points={s.pts.map(p => p.join(',')).join(' ')} fill={STONE_COL[s.kind]} stroke="#c9c6ff" strokeWidth={0.035} strokeLinejoin="round"><title>{s.name}</title></polygon>
      ))}
      {rows.map((r, y) => [...r].map((ch, x) => {
        if (ch === '.') return null
        const S = SPARK[ch], at = P.spot?.[x + ',' + y] ?? [x + 0.5, y + 0.5]
        const img = loadoutImg('spark:' + S.name)
        return img
          ? <image key={x + '-' + y} href={img} x={at[0] - 0.27} y={at[1] - 0.27} width={0.54} height={0.54}><title>{S.name} spark</title></image>
          : <g key={x + '-' + y}><circle cx={at[0]} cy={at[1]} r={0.27} fill={S.col} stroke="#0c0c10" strokeWidth={0.04} /><text x={at[0]} y={at[1] + 0.07} textAnchor="middle" fontSize={0.2} fontWeight={700} fill="#fff">{S.short}</text></g>
      }))}
    </svg>
  )
}

function Loadout({ sh }: { sh: ShaperId }) {
  const k = PICK[sh], P = PAGES[k], sc = SCORE[sh], mx = Math.max(...Object.values(sc))
  const kinds = [...new Set(P.stones.map(s => (s.kind === 'passive' ? s.name : s.kind)))]
  const sparks = [...new Set(P.sparks.replace(/[ .]/g, '').split(''))]
  return (
    <div>
      <h2>Loadout page</h2>
      <div className="lo">
        <Board k={k} />
        <div>
          <h3 className="lohead"><Icon src={loadoutImg(P.passive)} label={P.passive} size={56} fit />Use your {P.name}</h3>
          <div className="tot">{P.tot.map(t => <span key={t}>{t}</span>)}</div>
          <div className="parts">
            {kinds.map(n => <span key={n}><Icon src={loadoutImg(n === P.passive ? n : 'stone:' + n)} label={n} size={32} fit />{n}{n === P.passive ? '' : ' stone'}</span>)}
            {sparks.map(c => <span key={c}><Icon src={loadoutImg('spark:' + SPARK[c].name)} label={SPARK[c].name} size={28} round />{SPARK[c].name} spark</span>)}
          </div>
          <div className="bars">
            {Object.entries(sc).sort((a, b) => b[1] - a[1]).map(([p, v]) => (
              <div key={p} className={p === k ? 'best' : ''}>
                <span>{cap(p)}</span><i style={{ width: `${(v / mx * 100).toFixed(0)}%` }} /><span>{v.toFixed(3)}</span>
              </div>
            ))}
          </div>
          <p className="note">{PICKNOTE[sh]}</p>
        </div>
      </div>
    </div>
  )
}

function ItemTile({ n, count }: { n: string; count?: number }) {
  const it = D.items[n]
  const stats = it ? Object.entries(it.stats).map(([a, b]) => `${b} ${a.replace('Health Regen per 5 Seconds', 'Regen/5s').replace('Magic Resistance', 'MR').replace('Defense Penetration', 'Pen')}`).join(', ') : ''
  const sub = n === 'Vitality Potion' ? '150 Health over 15 s each' : stats
  return (
    <div className="item" title={[n, sub, it?.passives.join(', ')].filter(Boolean).join('\n')}>
      <span className="iwrap"><Icon src={itemImg(n)} label={n} size={48} />{count && <em>{count}×</em>}</span>
      <div><b>{n}</b><span className="cost">{it ? it.cost * (count ?? 1) : ''} vim</span><small>{sub}</small></div>
    </div>
  )
}

function Items({ sh }: { sh: ShaperId }) {
  const b = D.builds.shapers[sh]
  const rows: [string, [string, number?][]][] = [
    ['Start', [...D.builds.start.items.map(n => [n] as [string]), ['Vitality Potion', 3]]],
    ['First back', FIRSTBACK[sh].map(n => [n])],
    ['Core', b.core.map(n => [n])],
    ['Then offence', b.offensive.map(n => [n])],
    ['Or defence', b.defensive.map(n => [n])],
  ]
  return (
    <div>
      <h2>Item build</h2>
      <div className="steps">
        {rows.map(([t, l]) => <div className="step" key={t}><b>{t}</b><div className="tiles">{l.map(([n, c]) => <ItemTile key={n} n={n} count={c} />)}</div></div>)}
      </div>
      <p className="note">The game's own suggested build for this shaper. The sim checked the start (Resilience + 3 potions) and the first back; the later items are the game's list, not yet tested here.</p>
    </div>
  )
}

export default function App() {
  const sh = useShaper()
  return (
    <>
      <Header sh={sh} />
      <main>
        <section className="band" style={{ paddingTop: 0 }}><div className="wrap top">
          <MapView sh={sh} />
          <div><Levels sh={sh} /><Spells sh={sh} /></div>
        </div></section>
        <section className="band alt"><div className="wrap grid2">
          <Loadout sh={sh} />
          <Items sh={sh} />
        </div></section>
      </main>
      <footer className="band"><div className="wrap">
        <b>Where this comes from</b>
        <ul>
          <li>Route, level-ups 1–5 and loadout scores: the jungle sim (first clear + gank, level-8 fight), with Vanquish on big camps and the Resilience start.</li>
          <li>Gaps under 0.04 in the scores are ties.</li>
          <li>Item lists and spell text: the OpenDawngate wiki (read from the 2014 game files).</li>
          <li>Game art: Dawngate © Waystone Games / Electronic Arts, gathered from fan archives (see img/CREDITS.md). Guide text © MuzzyMade.</li>
        </ul>
      </div></footer>
    </>
  )
}
