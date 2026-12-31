from t10 import *
UN = ["Hope","Subjugation","Faith","Order","Inevitability","Betrayal"]; NW = ["Hope","Inevitability","Subjugation","Rebirth","Vengeance","Ambition"]
def rr(j):
    it, n, h, ph, foes = j; lv, t, v, k = PT[n]; kits.enemy_damage_split = lambda: (2 * ph, 2 * (1 - ph))
    r = stand(setup("branson", items=it[:n], passive=W, pol={"h": h}), lv, t, v, k=k, foes=foes, cap=90, dt=.05); r.pop("e"); return r
HS, PS = (.4, .5, .6, .7), (.3, .5, .7, .9)
if __name__ == "__main__":
    with ProcessPoolExecutor(18) as p:
        for n in range(1, 7):
            lv, t, v, k = PT[n]; f = lg.make_enemy(lv, v); one = 2 * k * (f.attack + f.power) / f.interval
            print(f"{n} items, level {lv}: ONE enemy {one:.0f} raw dps (x{k} incl.; basics {f.attack+f.power:.0f} every {f.interval:.2f} s), {f.max_hp:.0f} Health, Armor {f.armor:.0f}, MR {f.mr:.0f}")
            for nm, it in (("Unkillable", UN), ("New player", NW)):
                for foes in (2, 1):
                    R = list(p.map(rr, [(it, n, h, ph, foes) for h in HS for ph in PS])); A = lambda q: sum(x[q] for x in R) / 16
                    tot = sum(x["dmg"] for x in R) / sum(x["live"] for x in R)
                    print(f"   {nm:10} vs {foes}: live {A('live'):5.1f} | dps first 10 s {A('ten')/min(10,A('live')):4.0f} | dps whole fight {tot:4.0f} | per enemy {tot/foes:4.0f} | needs {f.max_hp/(tot/foes):4.0f} s to kill each")
