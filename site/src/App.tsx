import { useEffect, useState, type ReactNode } from 'react'
import data from './data/guide.json'
import { cap, COL, fam, FIRSTBACK, PAGES, PICK, SHAPERS, SPARK, SPELLS, UNTESTED_PAGE, type ShaperId } from './guide'
import { abilityImg, campImg, itemImg, loadoutImg, mapArt, portraitImg, spellImg } from './art'

type Pt = [number, number]
type CampRun = { id: string; fight_s: number; walk_s: number; start_s: number; level: number; hp: number; vanquish: boolean }
type ShaperData = {
  route: string[]; lane: string; levels: string[]; abilities: Record<string, string>
  ability_text: Record<string, { text: string; cooldown: string | null }>
  legs: { from: string; to: string; m: number; pts: Pt[] }[]
  stops: { id: string; x: number; y: number }[]
  camps: CampRun[]
  // 'gank' = the route ends walking to a lane; 'back' = it ends on the last camp, then he recalls to shop
  end?: 'gank' | 'back'
}
// note = the text under the items; blind = one-sentence notes on what the sim can't see (guide_data.py)
type SimBuild = { first_back: string[]; core: string[]; full: string[]; note?: string; blind?: string[]; defence?: { item: string; sell: string; when: string; need: string }[] }
type Item = { cost: number; stats: Record<string, number>; from: string[]; passives: string[]; effects?: { name: string; kind: string; text: string }[] }
const D = data as unknown as {
  image_size: [number, number]
  camps: { id: string; x: number; y: number; name: string }[]
  shapers: Record<ShaperId, ShaperData>
  items: Record<string, Item>
  builds: { shapers: Record<ShaperId, { picked_start: { item: string; potions: number }; core: string[]; offensive: string[]; defensive: string[] }> }
  passive_text?: Record<string, string>
  builds_sim: Partial<Record<ShaperId, SimBuild & { tabs?: (SimBuild & { id: string; name: string; note: string })[] }>>
}
const SLOT_COL: Record<string, string> = { Q: '#e5484d', W: '#3e8ce0', E: '#46a758', R: '#d9b45a' }
const LEVELS = 20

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
function Icon({ src, label, size = 40, fit }: { src?: string; label: string; size?: number; fit?: boolean }) {
  return src
    ? <img className={'icon' + (fit ? ' fit' : '')} src={src} alt={label} width={size} height={size} />
    : <span className="icon none" style={{ width: size, height: size }}>{label.slice(0, 2)}</span>
}

// Hover (or tap) card.
function Tip({ tip, children, wide }: { tip: ReactNode; children: ReactNode; wide?: boolean }) {
  return <span className="tipwrap" tabIndex={0}>{children}<span className={'tip' + (wide ? ' wide' : '')} role="tooltip">{tip}</span></span>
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

// ---------- Map ----------
const CAMP_ICON: Record<string, string> = {
  'buff-fish': 'Scarscale the Great (fish buff)', 'buff-fungus': 'The Shroomling Queen (fungus buff)', 'buff-ugger': 'The Ugger Chieftain (ugger buff)',
  fish: 'Fish (medium)', fungus: 'Fungus (medium)', ugger: 'Ugger (medium)', boar: 'Money pig (large)',
}
const CAMP_SCENE: Record<string, string> = {
  'buff-fish': 'scene:Scarscale the Great (fish buff)', 'buff-fungus': 'scene:The Shroomling Queen (fungus buff)', 'buff-ugger': 'scene:The Ugger Chieftain (ugger buff)',
  fish: 'scene:Fish camp', fungus: 'scene:Fungus camp', ugger: 'scene:Ugger camp', boar: 'scene:Money pigs',
}
const BUFF: Record<string, string> = { fish: 'Power buff (green)', fungus: 'Haste buff (blue)', ugger: 'Armor buff (orange)' }
const campKey = (id: string) => (id.startsWith('buff') ? 'buff-' : '') + fam(id)
const campName = (id: string) => D.camps.find(c => c.id === id)?.name ?? id

// One frame for every shaper, so the map never changes size.
const FRAME = (() => {
  const [W, H] = D.image_size
  const all = SHAPERS.flatMap(s => D.shapers[s].legs.flatMap(l => l.pts))
  const xs = all.map(p => p[0]), ys = all.map(p => p[1])
  const x0 = Math.max(0, Math.min(...xs) - 40), x1 = Math.min(W, Math.max(...xs) + 40)
  const y0 = Math.max(0, Math.min(...ys) - 40), y1 = Math.min(H, Math.max(...ys) + 30)
  return { x0, y0, w: x1 - x0, h: y1 - y0 }
})()

function MapView({ sh }: { sh: ShaperId }) {
  const S = D.shapers[sh]
  const [W, H] = D.image_size
  const [hover, setHover] = useState<number | null>(null)
  useEffect(() => setHover(null), [sh])
  const m = mapArt()
  const back = S.end === 'back'
  const last = back ? -1 : S.stops.length - 1   // index of the lane stop (none when the route ends with a back)
  const { x0, y0, w, h } = FRAME
  const PH = 24, PW = 50   // pill size in map pixels
  const pct = (x: number, y: number) => ({ left: `${((x - x0) / w) * 100}%`, top: `${((y - y0) / h) * 100}%` })

  // Pills that would overlap an earlier one move up or down just enough to clear it.
  const at: Pt[] = []
  S.stops.forEach((p, i) => {
    let [x, y] = [p.x, p.y]
    for (let pass = 0; pass < 4; pass++) {
      for (let j = 1; j < i; j++) {
        const [qx, qy] = at[j]
        if (Math.abs(qx - x) < PW + 2 && Math.abs(qy - y) < PH + 2) y = qy + (y >= qy ? 1 : -1) * (PH + 3)
      }
    }
    at.push([x, y])
  })

  const stop = hover !== null ? { ...S.stops[hover], x: at[hover][0], y: at[hover][1] } : null
  const run = hover !== null && hover > 0 && hover !== last ? S.camps[hover - 1] : null
  return (
    <figure className="mapfig" onPointerLeave={() => setHover(null)}>
      <svg className="map" viewBox={`${x0} ${y0} ${w} ${h}`} role="img" aria-label={`Map with ${cap(sh)}'s first jungle clear`}>
        <image href={m ? m.src : import.meta.env.BASE_URL + 'img/map/route-map.png'} x={0} y={0} width={W} height={H} />
        <rect x={0} y={0} width={W} height={H} fill="#000" opacity={0.25} />
        <defs>
          <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" /></filter>
          {at.map(([x, y], i) => <clipPath key={i} id={'ic' + i}><circle cx={x + PW / 2 - PH / 2} cy={y} r={PH / 2 - 2} /></clipPath>)}
        </defs>
        {S.legs.map((l, i) => {
          const p = l.pts.map(q => q.join(',')).join(' '), end = !back && i === S.legs.length - 1
          return <g key={i}>
            <polyline points={p} fill="none" stroke="#000" strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" opacity={0.55} />
            <polyline points={p} fill="none" stroke={end ? '#e5484d' : '#fff'} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={end ? '7 6' : undefined} />
          </g>
        })}
        {S.stops.map((p, i) => {
          if (i === 0 || i === last) {
            const lab = i === 0 ? 'GO' : '⚔'
            return <g key={i} className="pin" onPointerEnter={() => setHover(i)} onClick={() => setHover(i)}>
              <circle cx={p.x} cy={p.y} r={12} fill={i === 0 ? '#e5484d' : '#111'} stroke={i === 0 ? '#fff' : '#e5484d'} strokeWidth={2.5} />
              <text x={p.x} y={p.y + 4} textAnchor="middle" fontSize={11} fontWeight={700} fill="#fff">{lab}</text>
            </g>
          }
          const r = S.camps[i - 1], col = COL[fam(p.id)], icon = campImg(CAMP_ICON[campKey(p.id)])
          const [px, py] = at[i], left = px - PW / 2, top = py - PH / 2
          return <g key={i} className={'pin' + (hover === i ? ' on' : '')} onPointerEnter={() => setHover(i)} onClick={() => setHover(i)} tabIndex={0} onFocus={() => setHover(i)}>
            {py !== p.y && <line x1={p.x} y1={p.y} x2={px} y2={py} stroke="#fff" strokeWidth={1.5} />}
            {r?.vanquish && <rect x={left - 4} y={top - 4} width={PW + 8} height={PH + 8} rx={(PH + 8) / 2} fill="#ffd34d" filter="url(#glow)" />}
            <rect x={left} y={top} width={PW} height={PH} rx={PH / 2} fill={col} stroke={r?.vanquish ? '#ffd34d' : '#fff'} strokeWidth={r?.vanquish ? 3 : 1.6} />
            <text x={left + PH / 2} y={py + 4.5} textAnchor="middle" fontSize={13} fontWeight={700} fill="#111">{i}</text>
            <circle cx={left + PW - PH / 2} cy={py} r={PH / 2 - 1.5} fill="#111" />
            {icon && <image href={icon} x={left + PW - PH + 2} y={top + 2} width={PH - 4} height={PH - 4} clipPath={`url(#ic${i})`} />}
          </g>
        })}
      </svg>
      {stop && (
        <div className={'mappop' + ((stop.x - x0) / w > 0.6 ? ' flip' : '') + ((stop.y - y0) / h > 0.6 ? ' up' : '')} style={pct(stop.x, stop.y)}>
          {run ? <>
            <b>{hover}. {campName(stop.id)}</b>
            {stop.id.startsWith('buff') && <span className="buff">{BUFF[fam(stop.id)]}</span>}
            {campImg(CAMP_SCENE[campKey(stop.id)]) && <img src={campImg(CAMP_SCENE[campKey(stop.id)])} alt="" />}
            <dl>
              <dt>Time to kill</dt><dd>~{Math.round(run.fight_s)} s</dd>
              <dt>Walk from last stop</dt><dd>~{Math.round(run.walk_s)} s</dd>
            </dl>
            {run.vanquish && <span className="vq"><Icon src={spellImg('Vanquish')} label="Vanquish" size={22} />Use Vanquish here</span>}
          </> : <b>{hover === 0 ? 'Start at the fountain' : `Gank ${S.lane === 'lane-top' ? 'top' : 'bottom'} lane`}</b>}
        </div>
      )}
      <figcaption><Icon src={spellImg('Vanquish')} label="Vanquish" size={20} /> Gold glow = use Vanquish there. Hover a stop for the camp and its time to kill.
        {back && ' After the last camp (the Money Pigs) recall to the fountain and shop: no gank on the first clear.'}</figcaption>
    </figure>
  )
}

// ---------- Level-up chart with spells ----------
function AbilityTip({ sh, k }: { sh: ShaperId; k: string }) {
  const S = D.shapers[sh], t = S.ability_text[k]
  return <>
    <b>{k === 'PASSIVE' ? 'Passive' : k}: {S.abilities[k]}</b>
    {t?.cooldown && <span className="cd">Cooldown {t.cooldown} s</span>}
    <span className="txt">{tint(t?.text ?? '')}</span>
  </>
}

function Levels({ sh }: { sh: ShaperId }) {
  const S = D.shapers[sh], L = S.levels
  const cols = Array.from({ length: LEVELS }, (_, i) => i + 1)
  const spellAt = (lvl: number) => SPELLS.find(s => s.lvl === lvl)
  return (
    <div className="panel">
      <div className="abil">
        <Tip tip={<AbilityTip sh={sh} k="PASSIVE" />} wide><Icon src={abilityImg(sh, 'passive')} label="Passive" size={44} /></Tip>
        <span><small>Passive</small>{S.abilities.PASSIVE}</span>
      </div>
      <div className="lv" style={{ gridTemplateColumns: `4.4em repeat(${LEVELS}, minmax(0, 1fr))` }}>
        <span className="h" />
        {cols.map(c => <span key={c} className="h">{c}</span>)}
        {['Q', 'W', 'E', 'R'].map(k => [
          <span key={k} className="k">
            <Tip tip={<AbilityTip sh={sh} k={k} />} wide><Icon src={abilityImg(sh, k)} label={`${k}: ${S.abilities[k]}`} size={30} /></Tip><b>{k}</b>
          </span>,
          ...cols.map(c => L[c - 1] === k
            ? <span key={k + c} className="on" style={{ background: SLOT_COL[k] }}>{k}</span>
            : <span key={k + c} />),
        ])}
        <span className="k sp">Spells</span>
        {cols.map(c => {
          const s = spellAt(c)
          if (!s) return <span key={'s' + c} className="spc" />
          return <span key={'s' + c} className={'spc has' + (c === LEVELS ? ' end' : '')}>
            {s.names.map(n => <Tip key={n} tip={<b>{n}</b>}><Icon src={spellImg(n)} label={n} size={26} /></Tip>)}
            <em>{s.names.join(' / ')}</em>
          </span>
        })}
      </div>
    </div>
  )
}

// ---------- Loadout ----------
function Board({ k }: { k: string }) {
  const P = PAGES[k], rows = P.sparks.split(' ')
  const tex = loadoutImg('stone:texture')
  return (
    <svg className="page" viewBox="-0.12 -0.12 4.24 4.24" role="img" aria-label={P.name}>
      <defs>
        {tex && <pattern id="stonetex" patternUnits="userSpaceOnUse" width={2} height={0.7}><image href={tex} width={2} height={0.7} preserveAspectRatio="none" /></pattern>}
        {P.stones.map((s, i) => <clipPath key={i} id={`st-${k}-${i}`}><polygon points={s.pts.map(p => p.join(',')).join(' ')} /></clipPath>)}
      </defs>
      <rect x={-0.12} y={-0.12} width={4.24} height={4.24} rx={0.06} fill="#0b0b33" />
      {P.stones.map((s, i) => {
        const pts = s.pts.map(p => p.join(',')).join(' ')
        return <g key={i}>
          <polygon points={pts} fill={tex ? 'url(#stonetex)' : '#2a2aa8'} />
          {/* bevel: light inner edge, dark groove between stones */}
          <polygon points={pts} fill="none" stroke="#9a9aff" strokeOpacity={0.45} strokeWidth={0.07} clipPath={`url(#st-${k}-${i})`} />
          <polygon points={pts} fill="none" stroke="#0b0b33" strokeWidth={0.05} strokeLinejoin="round"><title>{s.name}</title></polygon>
        </g>
      })}
      {rows.map((r, y) => [...r].map((ch, x) => {
        if (ch === '.') return null
        const name = SPARK[ch], at = P.spot?.[x + ',' + y] ?? [x + 0.5, y + 0.5]
        const img = loadoutImg('spark:' + name)
        return img
          ? <image key={x + '-' + y} href={img} x={at[0] - 0.3} y={at[1] - 0.3} width={0.6} height={0.6}><title>{name} spark</title></image>
          : <circle key={x + '-' + y} cx={at[0]} cy={at[1]} r={0.27} fill="#c8383d" />
      }))}
    </svg>
  )
}

function Loadout({ sh }: { sh: ShaperId }) {
  const P = PAGES[PICK[sh]]
  return (
    <div>
      <h2>Loadout page</h2>
      <div className="lo">
        <Board k={PICK[sh]} />
        <div>
          <h3>{P.passive}</h3>
          {/* the passive stone's ability, as the game's tooltip words it (Muzzy 2026-12-21) */}
          {D.passive_text?.[P.passive] && (
            <p className="ptxt"><em className="kind">Unique Passive</em> - <em className="eff">{P.passive}</em>: {tint(D.passive_text[P.passive])}</p>
          )}
          <div className="tot">{P.tot.map(t => <span key={t}>{tint(t)}</span>)}</div>
          {UNTESTED_PAGE.includes(sh) && <p className="note">Not tested in the sim: the closest fit for this kit of the pages Muzzy built (the page the sim ran every fight on).</p>}
        </div>
      </div>
    </div>
  )
}

// ---------- Items ----------
// Key stats in their in-game colours (Muzzy 2026-12-21: "Haste = blue text, power = green text, etc.").
// Colours sampled from his in-game item tooltips (styles.css .st-*); MR purple is from his HUD (no tooltip yet).
// The number in front of the stat word ("30 Haste") or right after it ("Power 10.3") takes the colour too.
// "Health Regen" / "Regen" is listed before "Health" so regen gets its own lighter red.
// A Power ratio like "(+120%)" or "(+75% of Power)" is green, as in the game.
const STAT_WORDS = 'Health Regen per 5 Seconds|Health Regen|Regen/5s|Regen|Magic Resist(?:ance)?|MR|Lifedrain(?: [(]%[)])?'
  + '|Movement Speed|Movespeed|Mastery|Power|Haste|Health|Armor'
const STAT_RE = new RegExp(`([(][+]\\d[\\d.]*%[^)]*[)]|(?:[+]?\\d[\\d.]*%?\\s)?(?:${STAT_WORDS})(?:\\s\\d[\\d.]*%?)?)`, 'g')
const STAT_CLASS = (s: string) => s.startsWith('(') ? 'st-power'
  : /Regen/.test(s) ? 'st-regen' : /Magic Resist|MR/.test(s) ? 'st-mr' : /Lifedrain/.test(s) ? 'st-lifedrain'
  : /Movement Speed|Movespeed/.test(s) ? 'st-move' : /Mastery/.test(s) ? 'st-mastery' : /Power/.test(s) ? 'st-power'
  : /Haste/.test(s) ? 'st-haste' : /Health/.test(s) ? 'st-health' : 'st-armor'
export function tint(text: string): ReactNode {
  return text.split(STAT_RE).map((p, i) => (i % 2 ? <span key={i} className={STAT_CLASS(p)}>{p}</span> : p))
}
const KIND_LABEL: Record<string, string> = { unique: 'Unique Passive', stacking: 'Stackable Passive', use: 'Active' }
const statLine = (n: string) => {
  if (n === 'Vitality Potion') return '150 Health over 15 s'
  const it = D.items[n]
  return it ? Object.entries(it.stats).map(([a, b]) => `${b} ${a.replace('Health Regen per 5 Seconds', 'Regen/5s').replace('Magic Resistance', 'MR').replace('Defense Penetration', 'Pen')}`).join(', ') : ''
}
// Basic item first, the item itself last.
const lineage = (n: string): string[] => { const f = D.items[n]?.from?.[0]; return f ? [...lineage(f), n] : [n] }

function ItemTile({ n, count }: { n: string; count?: number }) {
  const it = D.items[n]
  return (
    // hover (or tab to) an item: the same pop-up as the ability icons, with the item's full text
    <div className="item tipwrap" tabIndex={0}>
      <span className="iwrap"><Icon src={itemImg(n)} label={n} size={48} />{count && <em>{count}×</em>}</span>
      <div><b>{n}</b><span className="cost">{it ? it.cost * (count ?? 1) : ''} vim</span><small>{tint(statLine(n))}</small></div>
      <span className="tip wide" role="tooltip">
        <b>{n}</b>
        <span className="cd">{it?.cost} vim{it?.from.length ? ' · from ' + it.from.join(' + ') : ''}</span>
        <span className="txt">{tint(statLine(n))}</span>
        {/* as in the game's tooltip: "Unique Passive - Name: text" */}
        {it?.effects?.map(e => <span key={e.name} className="txt"><em className="kind">{KIND_LABEL[e.kind] ?? 'Passive'}</em> - <em className="eff">{e.name}</em>: {tint(e.text)}</span>)}
      </span>
    </div>
  )
}

function LineageRow({ n, count }: { n: string; count?: number }) {
  const chain = lineage(n)
  return (
    <div className="line">
      {chain.map((c, i) => [
        i > 0 && <i key={c + '>'} className="arrow">›</i>,
        <ItemTile key={c} n={c} count={c === n ? count : undefined} />,
      ])}
    </div>
  )
}

function Items({ sh }: { sh: ShaperId }) {
  const [view, setView] = useState<'lineage' | 'simple'>(() => (localStorage.getItem('itemView') as 'simple') || 'lineage')
  useEffect(() => localStorage.setItem('itemView', view), [view])
  const [pick, setPick] = useState<'game' | 'sim'>(() => (localStorage.getItem('itemPick') as 'sim') || 'game')
  useEffect(() => localStorage.setItem('itemPick', pick), [pick])
  // Build tabs: one per playstyle, the same builds as the Live Coach (tools/guide_data.py). key={sh} below: each shaper remembers its own tab
  const [tabId, setTabId] = useState<string>(() => localStorage.getItem('buildTab-' + sh) || '')
  useEffect(() => { if (tabId) localStorage.setItem('buildTab-' + sh, tabId) }, [tabId, sh])
  const b = D.builds.shapers[sh], s0 = D.builds_sim?.[sh]
  const tabs = s0?.tabs
  const tab = tabs ? (tabs.find(t => t.id === tabId) ?? tabs[0]) : undefined
  const s = tab ?? s0
  const start: [string, number?][] = [[b.picked_start.item], ['Vitality Potion', b.picked_start.potions]]
  const one = (l: string[]) => l.map(n => [n] as [string])
  const rows: [string, [string, number?][]][] = pick === 'sim' && s
    ? [['Start', start], ['First back', one(s.first_back)], ['Core', one(s.core)], ['Full build', one(s.full.filter(n => !s.core.includes(n)))]]   // only what's added after the core (Muzzy 2026-12-21)
    : [['Start', start], ...(FIRSTBACK[sh] ? [['First back', one(FIRSTBACK[sh]!)] as [string, [string, number?][]]] : []),
      ['Core', one(b.core)], ['Then offence', one(b.offensive)], ['Or defence', one(b.defensive)]]
  return (
    <div>
      <div className="ihead">
        <h2>Item build</h2>
        {s && <div className="seg" role="group" aria-label="Whose build">
          <button aria-pressed={pick === 'game'} onClick={() => setPick('game')}>Game's pick</button>
          <button aria-pressed={pick === 'sim'} onClick={() => setPick('sim')}>Sim's pick</button>
        </div>}
        <div className="seg" role="group" aria-label="Item view">
          <button aria-pressed={view === 'lineage'} onClick={() => setView('lineage')}>Lineage</button>
          <button aria-pressed={view === 'simple'} onClick={() => setView('simple')}>Simple</button>
        </div>
      </div>
      {pick === 'sim' && tabs && tab && (
        <div className="seg buildtabs" role="group" aria-label="Build">
          {tabs.map(t => <button key={t.id} aria-pressed={t.id === tab.id} onClick={() => setTabId(t.id)}>{t.name}</button>)}
        </div>
      )}
      <div className="steps">
        {rows.map(([t, l]) => (
          <div className="step" key={t}>
            <b>{t}</b>
            {view === 'simple'
              ? <div className="tiles">{l.map(([n, c]) => <ItemTile key={n} n={n} count={c} />)}</div>
              : <div className="lines">{l.map(([n, c]) => <LineageRow key={n} n={n} count={c} />)}</div>}
          </div>
        ))}
        {/* Alt final (only if needed): sell one full-build item, buy this one instead; the sim says which to sell.
            No lineage here: it's just item A for item B (Muzzy 2026-12-21). */}
        {pick === 'sim' && s?.defence?.length ? (
          <div className="step">
            <b>Alt final <small className="if">only if needed</small></b>
            <div className="swaps">
              {s.defence.map(d => (
                <div className="swap" key={d.item}>
                  <ItemTile n={d.sell} />
                  <i className="arrow">›</i>
                  <ItemTile n={d.item} />
                  <p><b>{d.need}</b>{tint(d.when)}</p>
                </div>
              ))}
            </div>
          </div>
        ) : null}
      </div>
      {/* the build's text and its notes come from tools/guide_data.py (each with its source) */}
      <p className="note">{pick === 'sim' && s
        ? s.note ?? "The sim's best items after the first clear on this page and route (not yet tried in a game). Core = the first 3 items in buy order; full build = the best 6."
        : "The game's own suggested build for this shaper."}</p>
      {pick === 'sim' && s?.blind?.length ? (
        <div className="blind">
          <b>What the sim can't see</b>
          <ul>{s.blind.map(t => <li key={t}>{tint(t)}</li>)}</ul>
        </div>
      ) : null}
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
          <div className="side"><Levels sh={sh} /><Loadout sh={sh} /></div>
        </div></section>
        <section className="band alt"><div className="wrap">
          <Items key={sh} sh={sh} />
        </div></section>
      </main>
      <footer className="band"><div className="wrap">
        <b>Where this comes from</b>
        <ul>
          <li>Route, times to kill, Vanquish stops, level-ups 1–5 and the loadout pick: the jungle sim (first clear + gank, level-8 fight).</li>
          <li>Item lists and ability text: the OpenDawngate wiki (read from the 2014 game files).</li>
          <li>Game art: Dawngate © Waystone Games / Electronic Arts, from fan archives and in-game screenshots (see img/CREDITS.md). Guide text © MuzzyMade.</li>
        </ul>
      </div></footer>
    </>
  )
}
