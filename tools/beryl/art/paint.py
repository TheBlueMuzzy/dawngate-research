# The brushes for Beryl's gear, in the pillar's manner: crystal, metals, leather, moss. See gauntlet.py for the use.
from artkit import *
c = lambda *v: np.array(v) / 255.0
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[..., None]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

class Paint:
    # one long list of the texels in use; z: patterns per unit (the pillar is 1; small gear needs finer ones)
    def __init__(s, m, size, z=1.0, far=2.2, step=6, rays=40, light=(-.45, .6, .66)):
        r = raster(m, size); on = s.on = r['on']; s.size = size; s.mats, s.M = r['mats'], r['M'][on]
        s.ao = np.clip(shade(m, r, max(2, step * size // 1024), rays, far), 0, 1)[on]
        s.P, s.N, s.E, s.C, s.X = (r[k][on].astype(np.float32) for k in "PNECX"); s.E = s.E * z * 1.9; s.Q = s.P * z; s.ZZ = s.P[:, 2]; S = r['S'][on]; n = len(S)
        s.D, s.G, s.Sp, s.H = np.zeros((n, 3)), np.zeros(n), np.zeros((n, 3)), np.zeros(n)
        s.facet, s.facet2 = (np.random.default_rng(k).random(4000)[S % 4000] for k in (5, 6))
        s.light = s.N @ unit(light); s.up = ss(-.6, .5, s.light); s.wob = fbm(s.Q, 1.6, 3); s.fine = fbm(s.Q, 7, 9, 3); s.dirt = ss(.55, .75, fbm(s.Q, 2.7, 31))
        s.scr = ss(.8, .86, noise(s.Q @ rot([1, 1, 0], 40).T * [1, 9, 1], 2.2, 5))
    def on_(s, q): return s.M == s.mats.index(q) if q in s.mats else np.zeros(len(s.M), bool)
    def crystal(s, q='crystal', glow=1.0):
        w = s.on_(q); base = .30 + .34 * s.light + .75 * (s.facet - .5) + .45 * (s.wob - .5) + .25 * (s.C @ np.array([.55, .8]) - .6)
        col = mix(c(4, 44, 56), c(10, 96, 98), ss(-.05, .3, base)); col = mix(col, c(28, 152, 126), ss(.25, .55, base)); col = mix(col, c(112, 222, 176), ss(.55, .95, base))
        green = ss(.10, .42, s.E) * (.35 + .65 * ss(.35, .55, fbm(s.Q + 40, .8, 21))) * (.55 + .45 * (s.facet2 > .35)); col = mix(col, mix(c(44, 164, 92), c(184, 248, 118), ss(.1, .7, base)), green * .92)  # green light in the middle, teal at the edges
        d1, d2, ci = cells(s.Q * [1, 1, .55] + (s.wob[:, None] - .5) * .9, 1.5, 3); inner = 1 - ss(0, .10, d2 - d1)  # cracks and clouds inside, as in the pillar
        col = mix(col, col * .74, ss(.5, .9, ci) * .5); col = mix(col, c(176, 246, 216), inner * .34 * ss(.2, .7, base + .2)); col = mix(col, c(196, 252, 226), ss(.62, .8, noise(s.Q * [3.2, 3.2, .55], 1.3, 8)) * ss(.3, .7, base) * .3)
        edge = 1 - ss(.02, .09, s.E + (s.fine - .5) * .05); halo = 1 - ss(.05, .4, s.E)
        col = mix(col, c(120, 232, 196), halo * .16); col = mix(col, c(186, 250, 228), edge * (.12 + .7 * s.up))
        s.D[w] = col[w]; s.G[w] = (glow * (.16 + .16 * green + .3 * ss(.3, .9, base) + .15 * edge + .08 * halo))[w]; s.Sp[w] = mix(c(60, 90, 90), c(200, 235, 225), ss(.3, .9, base))[w]; s.H[w] = (edge * .4)[w]
    def metal(s, q, dark, mid, lit, hi, wear=1.0, spec=.6, grime=.4):
        w = s.on_(q); v = .36 + .40 * s.light + .5 * (s.wob - .5) + .22 * (s.fine - .5) + .12 * (s.facet2 - .5) + .16 * (s.C[:, 1] - .5)
        a = mix(dark, mid, ss(.05, .45, v)); a = mix(a, lit, ss(.45, .9, v)); ed = (1 - ss(.015, .08, s.E + (s.fine - .5) * .06)) * wear; inn = ss(.08, .13, s.E) * (1 - ss(.13, .25, s.E))
        a = mix(a, dark, inn * .3); a = mix(a, hi, ed * (.12 + .7 * s.up)); a = mix(a, dark * .8, s.dirt * grime); a = mix(a, hi, s.scr * .12)
        s.D[w] = a[w]; s.Sp[w] = (a * spec + ed[:, None] * .35 * spec)[w]; s.H[w] = (-.5 * (1 - ss(0, .06, s.E)))[w]
    def bronze(s, q='bronze'): s.metal(q, c(52, 27, 14), c(134, 80, 34), c(196, 134, 62), c(250, 214, 136), 1, .7, .3)
    def gold(s, q='gold'): s.metal(q, c(52, 26, 10), c(140, 84, 32), c(204, 140, 60), c(255, 224, 140), 1, .8, .2)
    def teal(s, q='teal'):
        # teal metal: dark in the hollows, a broad sheen along the plate, worn light edges, no glow
        s.metal(q, c(6, 34, 36), c(26, 96, 88), c(62, 158, 134), c(176, 240, 212), .9, .95, .12); w = s.on_(q)
        sheen = np.exp(-((s.C[:, 1] - .62) / .16) ** 2) * ss(-.2, .5, s.light); a = mix(s.D, c(128, 214, 170), sheen * .45); a = mix(a, c(120, 176, 84), ss(.5, .7, s.wob) * sheen * .5)
        s.D[w] = a[w]; s.Sp[w] += (sheen[:, None] * .3)[w]
    def scale(s, q='scale'):
        # dark cracked stone scales
        w = s.on_(q); s.steel(q); d1, d2, ci = cells(s.Q * [1, 1, 1.5], 2.6, 7); cr = 1 - ss(.04, .16, d2 - d1); lip = ss(.16, .22, d2 - d1) * (1 - ss(.22, .36, d2 - d1))
        a = s.D * (.62 + .6 * ci)[:, None]; a = mix(a, c(150, 164, 168), lip * .28 * s.up); a = mix(a, c(8, 12, 15), cr * .9); s.D[w] = a[w]; s.H[w] -= (cr * .8)[w]
    def bark(s, q='bark'):
        # weathered bark-like bronze: long cracks, ridges, moss in the hollows and at the edges
        w = s.on_(q); s.metal(q, c(34, 24, 12), c(92, 66, 32), c(140, 106, 54), c(206, 170, 104), .4, .3, .1)
        n1 = noise(s.Q + (s.wob[:, None] - .5) * 1.2, 2.4, 14); z_ = s.ZZ; run = noise(np.stack([s.C[:, 0] * 9 + (s.wob - .5) * 2.4, s.C[:, 1] * 2.2, z_ * 0], -1), 1.0, 15); run2 = noise(np.stack([s.C[:, 0] * 16 + (s.wob - .5) * 3, s.C[:, 1] * 4, z_ * 0], -1), 1.0, 25); near = np.minimum(np.abs(run - .5), np.abs(run2 - .5) * 1.3); crack = 1 - ss(.02, .08, near); ridge = ss(.08, .12, near) * (1 - ss(.12, .22, near))
        a = mix(s.D, c(20, 15, 8), crack * .85); a = mix(a, c(196, 160, 98), ridge * .6 * s.up)
        g = ss(.50, .60, fbm(s.Q, 1.1, 61) + .10 * crack + .08 * (n1 - .5)); tuft = ss(.35, .75, s.fine); a = mix(a, mix(c(40, 62, 18), c(126, 158, 50), tuft * .7 + .4 * s.up - .1), g * .9)
        s.D[w] = a[w]; s.Sp[w] *= (1 - .85 * g)[w][:, None]; s.H[w] += (g * (.2 + tuft * .8) - crack * 1.1)[w]
    def copper(s, q='copper'): s.metal(q, c(74, 28, 14), c(178, 84, 40), c(236, 140, 78), c(255, 214, 160), .5, .8, .1)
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
        s.D += np.where(cr, 0, (1 - s.ao) * .05)[:, None] * c(60, 220, 180); s.D += ((fbm(s.Q, 22, 50, 2) - .5) * .05)[:, None]; s.Sp *= (.35 + .65 * s.ao)[:, None]
        full = lambda a: (lambda o: (o.__setitem__(s.on, a), o)[1])(np.zeros((s.size, s.size) + a.shape[1:])); grow = lambda a: spread(full(np.clip(a, 0, 1)), s.on, 8)
        png(path + '_D.png', np.concatenate([grow(s.D), grow(s.G[:, None])], 2)); png(path + '_S.png', grow(s.Sp)); png(path + '_N.png', spread(bump(full(s.H), dict(on=s.on), 1.4), s.on, 8))
