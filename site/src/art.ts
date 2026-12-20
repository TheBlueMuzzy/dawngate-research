// Official art (public/img, see public/img/CREDITS.md). The list of files is data/art.json.
// Every lookup returns undefined when a picture is missing, so the page falls back to text.
import art from './data/art.json'

type Art = {
  items?: Record<string, string>
  spells?: Record<string, string>
  abilities?: Record<string, Record<string, string>>
  portraits?: Record<string, string>
  loadout?: Record<string, string>
  camps?: Record<string, string>
  map?: { file: string; width: number; height: number }
}
const A = art as Art
const url = (p?: string) => (p ? import.meta.env.BASE_URL + 'img/' + p : undefined)

export const itemImg = (n: string) => url(A.items?.[n])
export const spellImg = (n: string) => url(A.spells?.[n])
export const abilityImg = (shaper: string, slot: string) => url(A.abilities?.[shaper]?.[slot])
export const portraitImg = (shaper: string) => url(A.portraits?.[shaper])
export const loadoutImg = (key: string) => url(A.loadout?.[key])
export const campImg = (key: string) => url(A.camps?.[key])
export const mapArt = () => (A.map ? { ...A.map, src: url(A.map.file)! } : undefined)
