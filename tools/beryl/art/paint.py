# The brushes for Beryl's gear, in the pillar's manner: crystal, metals, leather, moss. See gauntlet.py for the use.
from artkit import *
c = lambda *v: np.array(v) / 255.0
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

class Paint:
    # one long list of the texels in use; z: patterns per unit (the pillar is 1; small gear needs finer ones)
    def __init__(s, m, size, z=1.0, far=2.2, step=6, light=(-.45, .6, .66)):
        r = raster(m, size); on = s.on = r['on']; s.size = size; s.mats, s.M = r['mats'], r['M'][on]
        s.ao = np.clip(shade(m, r, max(2, step * size // 1024), 40, far), 0, 1)[on]
        s.P, s.N, s.E, s.C = (r[k][on].astype(np.float32) for k in 'PNEC'); s.E = s.E * z * 1.9; s.Q = s.P * z; S = r['S'][on]; n = len(S)
        s.D, s.G, s.Sp, s.H = np.zeros((n, 3)), np.zeros(n), np.zeros((n, 3)), np.zeros(n)
        s.facet, s.facet2 = (np.random.default_rng(k).random(4000)[S % 4000] for k in (5, 6))
        s.light = s.N @ unit(light); s.up = ss(-.6, .5, s.light); s.wob = fbm(s.Q, 1.6, 3); s.fine = fbm(s.Q, 7, 9, 3); s.dirt = ss(.55, .75, fbm(s.Q, 2.7, 31))
        s.scr = ss(.8, .86, noise(s.Q @ rot([1, 1, 0], 40).T * [1, 9, 1], 2.2, 5))
    def on_(s, q): return s.M == s.mats.index(q) if q in s.mats else np.zeros(len(s.M), bool)
    def crystal(s, q='crystal', glow=1.0):
        w = s.on_(q); base = .15 + .34 * s.light + .62 * (s.facet - .5) + .45 * (s.wob - .5) + .25 * (s.C @ np.array([.55, .8]) - .6)
        col = mix(c(4, 44, 56), c(10, 96, 98), ss(-.05, .3, base)); col = mix(col, c(28, 152, 126), ss(.25, .55, base)); col = mix(col, c(112, 222, 176), ss(.55, .95, base))
        col = mix(col, col * .55 + c(58, 190, 96) * .5, ss(.5, .7, fbm(s.Q + 40, .8, 21)) * .6)
        edge = 1 - ss(.02, .09, s.E + (s.fine - .5) * .05); halo = 1 - ss(.05, .4, s.E)
        col = mix(col, c(120, 232, 196), halo * .34); col = mix(col, c(186, 250, 228), edge * (.12 + .7 * s.up))
        s.D[w] = col[w]; s.G[w] = (glow * (.14 + .3 * ss(.3, .9, base) + .15 * edge + .08 * halo))[w]; s.Sp[w] = mix(c(60, 90, 90), c(200, 235, 225), ss(.3, .9, base))[w]; s.H[w] = (edge * .4)[w]
    def metal(s, q, dark, mid, lit, hi, wear=1.0, spec=.6, grime=.4):
        w = s.on_(q); v = .36 + .40 * s.light + .5 * (s.wob - .5) + .22 * (s.fine - .5) + .12 * (s.facet2 - .5) + .16 * (s.C[:, 1] - .5)
        a = mix(dark, mid, ss(.05, .45, v)); a = mix(a, lit, ss(.45, .9, v)); ed = (1 - ss(.015, .08, s.E + (s.fine - .5) * .06)) * wear; inn = ss(.08, .13, s.E) * (1 - ss(.13, .25, s.E))
        a = mix(a, dark, inn * .3); a = mix(a, hi, ed * (.12 + .7 * s.up)); a = mix(a, dark * .8, s.dirt * grime); a = mix(a, hi, s.scr * .12)
        s.D[w] = a[w]; s.Sp[w] = (a * spec + ed[:, None] * .35 * spec)[w]; s.H[w] = (-.5 * (1 - ss(0, .06, s.E)))[w]
    def bronze(s, q='bronze'): s.metal(q, c(52, 27, 14), c(134, 80, 34), c(196, 134, 62), c(250, 214, 136), 1, .7, .3)
    def copper(s, q='copper'): s.metal(q, c(58, 26, 16), c(150, 78, 42), c(212, 134, 78), c(255, 206, 156), .5, .8)
    def steel(s, q='steel'): s.metal(q, c(18, 22, 28), c(48, 54, 62), c(86, 94, 104), c(160, 172, 182), .8, .6)
    def leather(s, q='leather'): s.metal(q, c(30, 16, 11), c(78, 44, 28), c(120, 74, 46), c(176, 124, 82), .7, .16, .25)
    def moss(s, q='moss'):
        # old bronze plate with grain, green growing in from the hollows
        s.metal(q, c(36, 26, 14), c(98, 68, 32), c(150, 108, 50), c(226, 186, 110), 1, .4, .2); w = s.on_(q)
        grain = ss(.55, .8, noise(s.Q * [1, 1, .22], 5, 14)); g = ss(.46, .6, fbm(s.Q, 1.3, 61) + .12 * (1 - s.ao) + .05 * (s.fine - .5)) * ss(.03, .12, s.E)
        tuft = ss(.35, .75, s.fine) ; green = mix(c(44, 66, 20), c(116, 146, 48), tuft * .75 + .35 * s.up - .1)
        a = mix(s.D, s.D * .5, grain * .6); a = mix(a, green, g); s.D[w] = a[w]; s.Sp[w] *= (1 - .85 * g)[w][:, None]; s.H[w] += (g * (.3 + tuft))[w]
    def finish(s, path, glowing=('crystal',), hollow=.28):
        cr = np.zeros(len(s.M), bool)
        for q in glowing: cr |= s.on_(q)
        s.D *= np.minimum(np.where(cr, .62 + .38 * s.ao, hollow + (1.05 - hollow) * s.ao), 1.06)[:, None]
        s.D += np.where(cr, 0, (1 - s.ao) * .12)[:, None] * c(60, 220, 180); s.D += ((fbm(s.Q, 22, 50, 2) - .5) * .05)[:, None]; s.Sp *= (.35 + .65 * s.ao)[:, None]
        full = lambda a: (lambda o: (o.__setitem__(s.on, a), o)[1])(np.zeros((s.size, s.size) + a.shape[1:])); grow = lambda a: spread(full(np.clip(a, 0, 1)), s.on, 8)
        png(path + '_D.png', np.concatenate([grow(s.D), grow(s.G[:, None])], 2)); png(path + '_S.png', grow(s.Sp)); png(path + '_N.png', spread(bump(full(s.H), dict(on=s.on), 1.4), s.on, 8))
