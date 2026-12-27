"""Who the people are, how they move and where the camera is. Plain Python, no Blender in here: scene.py draws it with Blender, the engine draws it by itself.
Needs from outside: S (the scene), PLAN, HERE, INK, REAL, math, random, os, sys."""
def rgb(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 3294 for i in (1, 3, 5))
shade = lambda h, k: '#' + ''.join(f'{max(0, min(255, int(int(h[i:i + 2], 16) * k))):02x}' for i in (1, 3, 5))
# ---------- people
ease = lambda k: (lambda k: k * k * k * (k * (6 * k - 15) + 10))(min(max(k, 0), 1))
def glide(k): k = min(max(k, 0), 1); return k * k * (3 - 2 * k)   # speeds up and slows down evenly, never past the end (measured on real hits: .57 s, no overshoot, then still)
MOVE = .58
def keyed(keys, t, table, move=MOVE):   # hold a pose, glide to the next, hold. A new key before the last one is done carries on from where he is
    now = dict(table[keys[0][1]]); last = dict(now)
    for at, name, *_ in keys[1:]:
        if at > t: break
        a = dict(table[name])
        for s_, e_ in (('ls', 'le'), ('rs', 're')):   # a hand going from the mouth to the belly passes in front of him, never out to the side
            if s_ in a and max(last[s_], a[s_]) <= 100:
                d = a[s_] + a[e_] - last[s_] - last[e_]
                if abs(d) > 180: a[e_] -= 360 * round(d / 360)
        k = glide((t - at) / move); now = {n: now[n] + (a[n] - last[n]) * k for n in now}; last = a
    return now
def gait(c, t):   # how he is travelling: (walking 0..1, step phase in cycles, direction -1/0/1, straight at us?, how far one step cycle goes, sliding 0..1)
    for k, a, b, x0, x1, y0, y1 in reversed(moves(c)):
        if a <= t < b:
            T = b - a; e = glide((t - a) / min(.22, T / 3)) * glide((b - t) / min(.22, T / 3)); deep = abs(y1 - y0) > abs(x1 - x0); way = 0 if deep else 1 if x1 > x0 else -1
            if k == 'ride': return 0, 0, 0, False, 1, 0
            if k == 'slide': return 0, 0, way, deep, 1, math.sin(math.pi * travel(k, t, a, b))
            far = math.hypot(x1 - x0, y1 - y0); one = min(1.25 + max(0, far / T - 2.2) * .35, max(.5, far / T * .8)); n = max(1, round(2 * far / one)) / 2; return e, n * travel(k, t, a, b), way, deep, far / n, 0
    return 0, 0, 0, False, 1, 0
def travel(k, t, a, b):   # how much of the way is done: a soft start, steady, a soft stop
    T = b - a; t = min(T, max(0, t - a))
    if k == 'ride': return t / T
    if k == 'slide': return glide(t / T)
    q = min(.22, T / 3); v = 1 / (T - q); g = lambda x: x * x / (2 * q) if x < q else x - q / 2; return v * g(t) if t < T - q else 1 - v * g(T - t)
def roomy(c, t):   # poses for where he stands: an arm that would end on somebody's chest folds up instead
    me = across(c, t); near = [across(o, t) - me for o in S.get('cast', []) if o is not c]; h = PLAN['cast'][c['who']].get('height', 1); out = {}
    for n, q in POSES.items():
        q = dict(q)
        for sd, s_, e_ in ((-1, 'ls', 'le'), (1, 'rs', 're')):
            room = min([sd * d for d in near if sd * d > 0] or [9]) - .54; reach = .16 + .29 * h * math.sin(math.radians(q[s_])) + .27 * h * math.sin(math.radians(q[s_] + q[e_]))
            if 55 < q[s_] < 115 and reach > room: u = min(1, (reach - room) / .1); q[s_] += (28 - q[s_]) * u; q[e_] += (128 - q[e_]) * u
        out[n] = q
    return out
#        arms: angle at shoulder and elbow in degrees, 0 = straight down, + = outwards. l and r are screen left and right
def P(ls=9, le=16, rs=15, re=-34, lean=0, up=0, bend=0): return dict(ls=ls, le=le, rs=rs, re=re, lean=lean, up=up, bend=bend)   # bend = folds at the hips, + = to the right
POSES = dict(stand=P(), point=P(12, 15, 96, -4, 3), point_left=P(96, -4, 12, 15, -3), hips=P(48, -100, 48, -100), shrug=P(42, 78, 42, 78, 0, .05), cheer=P(150, 12, 150, 12, 0, .08), hold=P(30, -125, 30, -125, 2), think=P(35, -105, 38, -160, 3), scared=P(60, 95, 60, 95, -6, .03), hands_up=P(120, 50, 120, 50), bow=P(20, 10, 40, -120, 16),
    rise=P(20, 14, 42, -70, 4, .03), sip=P(12, 8, 66, 120, -5), cup=P(10, 6, 30, -112, 4), shrug_r=P(8, 6, 48, 66, -4), slouch=P(16, -58, 10, 14, -7), across=P(18, -98, 8, 10, 5), lean_in=P(40, -70, 58, 34, 9), droop=P(6, 4, 9, 3, 6, -.02),
    lie=P(152, 88, 48, 84), perch=P(26, -96, 40, 24, -9), lounge=P(58, 20, 24, -112, -12), wave_off=P(14, -70, 62, 78, -8), brag=P(44, -98, 58, 96, -9), hug=P(16, -92, 22, -104, 8), peek=P(8, 6, 30, -118, 13), flinch=P(40, 118, 66, 84, -14, .02))
sm = lambda pts, n=6: [tuple((2 * b[i] + (c[i] - a[i]) * u + (2 * a[i] - 5 * b[i] + 4 * c[i] - d[i]) * u * u + (3 * b[i] - a[i] - 3 * c[i] + d[i]) * u ** 3) / 2 for i in (0, 1)) for j in range(len(pts)) for a, b, c, d in [(pts[j - 1], pts[j], pts[(j + 1) % len(pts)], pts[(j + 2) % len(pts)])] for u in [q / n for q in range(n)]]
oval = lambda x, y, a, b, n=30, s=0: [(x + a * math.cos(i / n * math.tau) * (1 + s * math.sin(i / n * math.tau)), y + b * math.sin(i / n * math.tau)) for i in range(n)]
mix = lambda a, b, k: '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))
LIT = (-.52, .55, .66)
def tone(c, k, shadow='#3a1f7a'):   # k 1 = the plain colour, under 1 goes to a cool shadow, over 1 to a warm light
    return mix(c, '#fff0cf', min(.34, (k - 1) * .6)) if k > 1 else mix(shade(c, .3 + .7 * k), shadow, (1 - k) * .22)
SHEEN = [0.]   # how silky the clothes of the person being drawn are, 0 to 1
def round_(c, ball=False, neck=False, light=True):   # drawn light: flat patches with clean edges, the way a cartoonist inks it. ball = heads and hats, otherwise a tube
    f = lambda u, v=.5: c; f.cel = True; f.c, f.ball, f.neck, f.light, f.sheen = c, ball, neck, light, SHEEN[0]; return f
def cel(pen, pts, f):
    L = len(pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts) + 1e-6; x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts) + 1e-6
    def cut(at, a):   # where the outline crosses a row (a = 1) or a column (a = 0)
        b = 1 - a; q = [p[b] + (r[b] - p[b]) * (at - p[a]) / (r[a] - p[a]) for p, r in ((pts[j], pts[(j + 1) % L]) for j in range(L)) if (p[a] - at) * (r[a] - at) < 0]; return (min(q), max(q)) if q else None
    def strip(rows, up=False):   # rows of (place, from, to, colour from, colour to)
        pen.z += .0004; n = len(pen.v)
        for at, a, b, ca, cb in rows: pen.put(*((at, a) if up else (a, at)), ca); pen.put(*((at, b) if up else (b, at)), cb)
        pen.f += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(len(rows) - 1)]
    c = f.c; base, light, dark, deep = c, mix(shade(c, 1.09), '#fff2c8', .07), tone(c, .66), tone(c, .4); m = 34; R_ = [(v, y0 + (y1 - y0) * v, cut(y0 + (y1 - y0) * v, 1)) for v in [min(max(i / m, .003), .997) for i in range(m + 1)]]; R_ = [r for r in R_ if r[2]]
    edge = lambda v: (.60 + .30 * math.sin(math.pi * min(1, max(0, v * .85 + .12))) ** .8 * (.55 + .45 * v)) if f.ball else .70 + .05 * math.sin(v * 3.1)
    strip([(y, a, b, base, base) for v, y, (a, b) in R_]); strip([(y, a + (b - a) * edge(v), b, dark, deep) for v, y, (a, b) in R_])
    if f.light and not f.ball:
        lo, hi, l, r = (.60, .93, .14, .40) if f.ball else (.13, .80, .11, .33); q = []
        for i in range(25):
            v = lo + (hi - lo) * min(max(i / 24, .004), .996); y = y0 + (y1 - y0) * v; e = cut(y, 1); k = (1 - abs(2 * i / 24 - 1) ** 3.2) ** .5 if 0 < i < 24 else .02; mid = (l + r) / 2 + (.10 * (v - lo) / (hi - lo) if f.ball else 0)
            if e: q.append((y, e[0] + (e[1] - e[0]) * (mid - (r - l) / 2 * k), e[0] + (e[1] - e[0]) * (mid + (r - l) / 2 * k), light, light))
        strip(q)
    if f.neck:   # the shadow the head throws on the chest, and a darker hem
        for lo_, hi_, up in ((None, None, True), (None, None, False)):
            q = []
            for i in range(27):
                u = min(max(i / 26, .004), .996); x = x0 + (x1 - x0) * u; e = cut(x, 0)
                if e: k = y0 + (y1 - y0) * ((.885 - .085 * math.sin(math.pi * u)) if up else .055); q.append((x, max(e[0], k), e[1], tone(c, .55), tone(c, .4)) if up and e[1] > k else (x, e[0], min(e[1], k), tone(c, .5), tone(c, .5)) if not up and e[0] < k else (x, e[1], e[1], c, c) if up else (x, e[0], e[0], c, c))
            strip(q, True)
    if f.sheen: strip([(y, a + (b - a) * .19, a + (b - a) * .24, mix(c, '#ffffff', .6 * f.sheen), mix(c, '#ffffff', .6 * f.sheen)) for v, y, (a, b) in R_ if .2 < v < .72])
cloth_ = lambda c: round_(c)
def metal_(c):   # steel and brass: one narrow bright band
    return lambda u: mix(mix(shade(c, 1.05), '#ffffff', .4 * math.exp(-((u - .25) / .08) ** 2)), shade(c, .55), max(0, (u - .45) / .55) ** 1.4)
class Pen:
    def __init__(s): s.v, s.f, s.c, s.z, s.lift = [], [], [], 0, 0
    def put(s, x, y, c): s.v.append((x, y, s.z + s.lift)); s.c.append((*rgb(c), 1))
    def fill(s, pts, c):
        if getattr(c, 'cel', False): cel(s, pts, c); return
        s.z += .0005; n = len(s.v)
        if not callable(c):
            for x, y in pts: s.put(x, y, c)
            s.f.append(tuple(range(n, n + len(pts)))); return
        a, b = min(p[0] for p in pts), max(p[0] for p in pts); m = 26; L = len(pts); y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts) + 1e-6
        g = 12 if getattr(c, 'grid', False) else 0
        for i in range(m + 1):
            u = min(max(i / m, .004), .996); x = a + (b - a) * u; ys = [p[1] + (q[1] - p[1]) * (x - p[0]) / (q[0] - p[0]) for p, q in ((pts[j], pts[(j + 1) % L]) for j in range(L)) if (p[0] - x) * (q[0] - x) < 0] or [pts[0][1]]
            if g:
                lo, hi = min(ys), max(ys); [s.put(x, lo + (hi - lo) * r / g, c(u, (lo + (hi - lo) * r / g - y0) / (y1 - y0))) for r in range(g + 1)]; continue
            s.put(x, min(ys), mix(c(u), '#4a2a86', getattr(c, 'low', .26))); s.put(x, max(ys), c(u))
        if g: s.f += [(n + i * (g + 1) + r, n + (i + 1) * (g + 1) + r, n + (i + 1) * (g + 1) + r + 1, n + i * (g + 1) + r + 1) for i in range(m) for r in range(g)]; return
        s.f += [(n + 2 * i, n + 2 * i + 2, n + 2 * i + 3, n + 2 * i + 1) for i in range(m)]
    def line(s, pts, w=.018, c=INK, closed=False, taper=False, even=False):
        s.z += .0005; n = len(pts); b = len(s.v)
        for i, (x, y) in enumerate(pts):
            p, q = pts[(i - 1) % n if closed else max(i - 1, 0)], pts[(i + 1) % n if closed else min(i + 1, n - 1)]; dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy) or 1; h = w / 2 if even else w / 2 * (1 - .75 * abs(2 * i / max(n - 1, 1) - 1) ** 2 if taper else 1 + .5 * math.sin(i / n * math.tau - 1.2) if closed else 1); s.put(x - dy / L * h, y + dx / L * h, c); s.put(x + dy / L * h, y - dx / L * h, c)
        for i in range(n if closed else n - 1): j = (i + 1) % n; s.f.append((b + 2 * i, b + 2 * i + 1, b + 2 * j + 1, b + 2 * j))
    def band(s, out, inn, c0, c1, far, w):   # a ribbon between two edges with as many points each; far = the part of it in shadow
        for k, (a, b) in ((1, (0, 1)), (.68, far)):
            s.z += .0005; i0, i1 = round(a * (len(out) - 1)), round(b * (len(out) - 1)); n = len(s.v)
            for o, i in zip(out[i0:i1 + 1], inn[i0:i1 + 1]): s.put(*o, tone(c0, k)); s.put(*i, tone(c1, k))
            s.f += [(n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2) for i in range(i1 - i0)]
        s.line(out + inn[::-1], w, closed=True)
    def shape(s, pts, c, w=.02): s.fill(pts, c); s.line(pts, w, closed=True)
def limb(a, ang, bend, l1, l2, side):
    r = math.radians(ang); e = (a[0] + side * math.sin(r) * l1, a[1] - math.cos(r) * l1); r2 = math.radians(ang + bend); h = (e[0] + side * math.sin(r2) * l2, e[1] - math.cos(r2) * l2)
    return [tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * (e[i] * 1.0) + u * u * h[i] for i in (0, 1)) for u in [q / 12 for q in range(13)]], h
def held(pen, what, h, a):   # h = the hand, a = where the forearm points (degrees, 0 = down, + = right)
    r = math.radians(a); d = (math.sin(r), -math.cos(r)); s = (-d[1], d[0]); at = lambda u, v: (h[0] + d[0] * u + s[0] * v, h[1] + d[1] * u + s[1] * v); q = lambda *p: [at(*k) for k in p]
    up = lambda *p: [(h[0] + x, h[1] + y) for x, y in p]
    if what == 'rifle':
        pen.shape(q((-.20, -.05), (.10, -.028), (.10, .028), (-.20, .035)), cloth_('#8a5230'), .013); pen.shape(q((.10, -.02), (.62, -.013), (.62, .013), (.10, .02)), metal_('#59606e'), .011); pen.shape(q((.10, -.03), (.36, -.026), (.36, .006), (.10, .01)), cloth_('#8a5230'), .01); return
    if what in ('pick', 'hammer', 'broom', 'plank', 'sword'):
        L = dict(pick=.62, hammer=.42, broom=.7, plank=.6, sword=.1)[what]
        if what == 'plank': pen.shape(q((-.5, -.07), (.6, -.07), (.6, .07), (-.5, .07)), cloth_('#c98a4a'), .014); return
        pen.shape(q((-.16, -.02), (L, -.018), (L, .018), (-.16, .02)), '#b5763c', .011)
        if what == 'pick': pen.shape(sm(q((L - .15, -.36), (L - .035, -.17), (L - .005, 0), (L - .035, .17), (L - .15, .36), (L + .035, .19), (L + .07, 0), (L + .035, -.19)), 4), metal_('#aeb9cf'), .015)
        elif what == 'hammer': pen.shape(q((L - .05, -.12), (L + .07, -.12), (L + .07, .12), (L - .05, .12)), metal_('#8f9ab5'), .014)
        elif what == 'broom': pen.shape(q((L, -.05), (L + .3, -.13), (L + .3, .13), (L, .05)), '#e8c15a', .014)
        else: pen.shape(q((L - .02, -.1), (L + .03, -.1), (L + .03, .1), (L - .02, .1)), '#f2c14b', .01); pen.shape(q((L + .03, -.03), (L + .6, -.026), (L + .68, 0), (L + .6, .026), (L + .03, .03)), metal_('#cfd8ea'), .012)
    elif what == 'mug': pen.shape(up((-.055, -.06), (.055, -.06), (.075, .14), (-.075, .14)), cloth_('#f4efe6'), .013); pen.shape(up((-.062, .0), (.062, .0), (.071, .09), (-.071, .09)), cloth_('#3f8f86'), .006); pen.shape(oval(h[0], h[1] + .145, .082, .026, 20), '#fdfaf4', .012); pen.fill(oval(h[0], h[1] + .143, .062, .016, 18), '#8a5630')
    elif what == 'cup':   # an old china coffee cup
        pen.line([(h[0] + .07 + .04 * math.sin(i / 10 * math.pi), h[1] + .09 - .09 * i / 10) for i in range(11)], .03); pen.shape(sm(up((-.045, -.05), (.045, -.05), (.082, .04), (.086, .11), (-.086, .11), (-.082, .04)), 4), '#fbf7ee', .014); pen.line(up((-.078, .05), (.078, .05)), .012, '#4a7ab8'); pen.shape(oval(h[0], h[1] + .11, .086, .02, 20), '#6b4228', .011)
    elif what == 'coconut':   # a coconut with a little umbrella
        pen.shape(sm(up((-.10, .0), (-.085, .09), (-.045, .125), (.045, .125), (.085, .09), (.10, .0), (.07, -.08), (0, -.105), (-.07, -.08)), 5), cloth_('#8a5a36'), .016); [pen.line(up(*q), .007, '#5a3620') for q in (((-.06, .03), (-.045, -.04)), ((.02, -.03), (.035, -.085)), ((.055, .05), (.065, .0)), ((-.015, .06), (-.01, .01)))]
        pen.shape(oval(h[0], h[1] + .12, .068, .024, 20), '#fffaf0', .012); pen.line(up((-.03, .12), (-.085, .29)), .012, '#c98a4a'); pen.shape(sm(up((-.20, .235), (-.10, .345), (.03, .30), (-.03, .285), (-.085, .275), (-.14, .25)), 4), '#ffcf3a', .013); pen.line(up((-.095, .335), (-.085, .28)), .009, '#e8505a')
    elif what == 'beer':
        pen.line([(h[0] + .075 + .055 * math.sin(i / 10 * math.pi), h[1] + .10 - .13 * i / 10) for i in range(11)], .034); pen.line([(h[0] + .075 + .055 * math.sin(i / 10 * math.pi), h[1] + .10 - .13 * i / 10) for i in range(11)], .015, '#e9f2f7')
        pen.shape(up((-.075, -.07), (.075, -.07), (.08, .13), (-.08, .13)), cloth_('#f0a92c'), .015); [pen.line(up((x, -.045), (x, .09)), .012, '#ffd873') for x in (-.04, 0, .04)]
        pen.shape(sm(up((-.092, .11), (.092, .11), (.1, .155), (.055, .195), (0, .18), (-.05, .2), (-.1, .16)), 5), '#fffaf0', .014)
    elif what == 'lantern': pen.line(up((0, 0), (0, -.1)), .014); pen.shape(up((-.07, -.32), (.07, -.32), (.07, -.14), (-.07, -.14)), '#ffe08a', .013); pen.shape(up((-.09, -.14), (.09, -.14), (.03, -.08), (-.03, -.08)), '#2f4858', .011); pen.shape(up((-.09, -.36), (.09, -.36), (.09, -.32), (-.09, -.32)), '#2f4858', .011)
    elif what == 'paper': pen.shape(up((-.1, -.02), (.11, .01), (.09, .3), (-.12, .27)), '#ffffff', .012); [pen.line(up((-.08, .06 + i * .05), (.07, .08 + i * .05)), .008, '#8a86a8') for i in range(4)]
    elif what == 'bag': pen.shape(sm(up((-.12, -.3), (.12, -.3), (.16, -.16), (.04, -.03), (-.04, -.03), (-.16, -.16)), 4), cloth_('#c9a05a'), .015); pen.line(up((-.05, -.05), (.05, -.05)), .02, '#8a5a34')
    elif what == 'key': pen.line([at(.05 + .045 * math.cos(i / 12 * math.tau), .045 * math.sin(i / 12 * math.tau)) for i in range(12)], .02, '#e0a82e', closed=True); pen.line(q((.09, 0), (.24, 0)), .02, '#e0a82e'); pen.line(q((.22, 0), (.22, .045)), .016, '#e0a82e')
SWING = ((0, 158), (.42, 172), (.58, 70), (.66, 76), (.8, 74), (1, 158))   # one hit every .9 s: slow up, fast down, a small bounce
def swinging(c, t):
    for a, b in c.get('swing', []):
        if a <= t < b: u = ((t - a) / .9 + .3) % 1; i = max(j for j, k in enumerate(SWING) if k[0] <= u); (p, x), (q, y) = SWING[i], SWING[i + 1]; k = (u - p) / (q - p); return x + (y - x) * (k * k if y < x - 50 else glide(k))   # the blow speeds up all the way into the hit
def moves(c):   # every walk and slide of a person, in order: (kind, from, to, x0, x1, y0, y1)
    q = []
    for kind in ('walk', 'slide', 'ride'):
        w = c.get(kind) or []
        for m in (w if w and isinstance(w[0], list) else [w] if w else []): q.append((kind, *m[:4], *(m[4:6] if len(m) > 5 else (c['at'][1],) * 2)))
    return sorted(q, key=lambda m: m[1])
def where(c, t):
    q = moves(c); now = [m for m in q if m[1] <= t]
    if not q: return tuple(c['at'])
    k, a, b, x0, x1, y0, y1 = now[-1] if now else q[0]; u = travel(k, t, a, b); return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
def across(c, t): return where(c, t)[0]
exec(compile(open(os.path.join(HERE, 'heads.py'), encoding='utf-8').read(), 'heads.py', 'exec'))
if os.path.exists(os.path.join(HERE, 'more.py')): exec(compile(open(os.path.join(HERE, 'more.py'), encoding='utf-8').read(), 'more.py', 'exec'))
import functools
rgb, mix = functools.lru_cache(200000)(rgb), functools.lru_cache(200000)(mix); sh = functools.lru_cache(100000)(sh)
def slowly(f, t, over=.14):   # the same thing, but it slides there instead of jumping
    q = [f(t - over * i / 6) for i in range(7)]; return tuple(sum(x) / 7 for x in zip(*q)) if isinstance(q[0], tuple) else sum(q) / 7
def face_at(c, t): return FACES[next((k[1] for k in reversed(c.get('face') or []) if k[0] <= t), (c.get('face') or [[0, 'calm']])[0][1])]
def eyes(c, t):
    q = [face_at(c, t - .14 * i / 6).get('look') for i in range(7)]
    if not any(q): return None
    x_ = across(c, t); near = [across(o, t) - x_ for o in S.get('cast', []) if o is not c]; rest = (.45 if (min(near, key=abs) if near else c.get('facing', 1 if x_ <= 0 else -1)) > 0 else -.45, 0); q = [k or rest for k in q]; return tuple(sum(k[i] for k in q) / 7 for i in (0, 1))
def tilted(c, t): return slowly(lambda u: face_at(c, u).get('tilt', 0), t, .2)
def pace(c, t):   # how fast he runs: 0 = walking or standing, 1 = as fast as he can
    for k, a, b, x0, x1, y0, y1 in reversed(moves(c)):
        if a <= t < b: return min(1, max(0, math.hypot(x1 - x0, y1 - y0) / (b - a) - 1.9) / 2.2) if k == 'walk' else 0
    return 0
# things he keeps doing for a while: arms and lean at every moment, u = seconds since he began, w = the side he faces
DOING = dict(flail=lambda u, w: dict(ls=118 + 48 * math.sin(u * 15), le=26 + 34 * math.sin(u * 15 + 1.2), rs=118 + 48 * math.sin(u * 15 + 2.4), re=26 + 34 * math.sin(u * 15 + 3.6), lean=5 * math.sin(u * 7.5)),
    wave=lambda u, w: {**dict(ls=14, le=16, rs=15, re=-34, lean=-4 * w), ('r' if w > 0 else 'l') + 's': 142 + 8 * math.sin(u * 12), ('r' if w > 0 else 'l') + 'e': 12 + 34 * math.sin(u * 12)},
    fist=lambda u, w: {**dict(ls=48, le=-100, rs=48, re=-100, lean=7 * w + 2 * math.sin(u * 17)), ('r' if w > 0 else 'l') + 's': 104 + 16 * math.sin(u * 17), ('r' if w > 0 else 'l') + 'e': 66 + 12 * math.sin(u * 17)},
    fire=lambda u, w: {**dict(lean=-9 * w + 4 * math.sin(u * 43)), ('r' if w > 0 else 'l') + 's': 62 + 7 * math.sin(u * 43), ('r' if w > 0 else 'l') + 'e': 14, ('l' if w > 0 else 'r') + 's': -34 + 7 * math.sin(u * 43 + 1), ('l' if w > 0 else 'r') + 'e': -36},
    stomp=lambda u, w: dict(ls=30 + 40 * abs(math.sin(u * 9)), le=-60, rs=30 + 40 * abs(math.cos(u * 9)), re=-60, lean=6 * math.sin(u * 9)),
    cower=lambda u, w: dict(ls=126, le=88 + 5 * math.sin(u * 40), rs=126, re=88 + 5 * math.sin(u * 40 + 1), lean=-12 * w),
    # the whole body in it: he folds at the hips, the hips go back, the arms reach
    push=lambda u, w: reach(w, 68 + 3 * math.sin(u * 6.5), 10, -60 + 3 * math.sin(u * 6.5), -8, 44 + 4 * math.sin(u * 6.5)),
    pull=lambda u, w: reach(w, 74, 8, -66, -6, -24 - 8 * (.5 - .5 * math.cos(u * 4.4))),
    saw=lambda u, w: reach(w, 34 + 20 * math.sin(u * 7), 22, -18 + 20 * math.sin(u * 7), -22, 40 + 4 * math.sin(u * 7 + .6)),
    inspect=lambda u, w: reach(w, 12, -30, 34, -96, 50 + 2 * math.sin(u * 2.2)),
    puffed=lambda u, w: reach(w, 16, -8, -20, 10, 36 + 5 * math.sin(u * 5.2)))
def reach(w, ns, ne, fs, fe, bend): n, f = ('r', 'l') if w > 0 else ('l', 'r'); return {n + 's': ns, n + 'e': ne, f + 's': fs, f + 'e': fe, 'lean': 0, 'bend': bend * w}   # n = the arm on the side he faces, f = the other one, minus = across his body
HEAVY = dict(push=.45, pull=.45, saw=.4, inspect=.5, puffed=.5)   # a body takes time to fold, arms do not
def doing(c, t, p):   # blends in and out of it, so it never jumps
    for a, b, kind in c.get('do', []):
        if a <= t < b: k = glide((t - a) / HEAVY.get(kind, .16)) * glide((b - t) / HEAVY.get(kind, .2)); q = DOING[kind](t - a, c.get('facing', 1)); p.update({n: p[n] + (v - p[n]) * k for n, v in q.items()})
def height(c, t):   # how far off the floor: standing on something, jumping an arc, bumping along
    z = 0
    for i, (a, h) in enumerate(c.get('z', [])): z += ((h - (c['z'][i - 1][1] if i else 0)) * (1 if i == 0 and a <= 0 else glide((t - a) / .22))) if t >= a else 0
    for a, b, h in c.get('leap', []): u = (t - a) / (b - a); z += h * 4 * u * (1 - u) if 0 < u < 1 else 0
    for a, b, h in c.get('bounce', []): z += h * abs(math.sin((t - a) * 9.5)) * (.6 + .4 * math.sin((t - a) * 23)) if a <= t < b else 0
    return z
def springy(c, t):   # (in the air 0..1, knees bent 0..1): he dips before a jump, pulls his feet up in the air and gives when he lands
    air = dip = 0
    for a, b, h in c.get('leap', []):
        if c.get('sit') or c.get('spin'): continue
        u = (t - a) / (b - a); air = max(air, math.sin(math.pi * u) * min(1, h / .5) if 0 < u < 1 else 0)
        for at, before, after in ((a, .20, .07), (b, .05, .30)): dip = max(dip, min(1, h / .6) * (glide((t - at + before) / before) if t < at else 1 - glide((t - at) / after)) if -before < t - at < after else 0)
    return air, dip
def spun(c, t):   # head over heels
    a = 0
    for f, b, n in c.get('spin', []): a += n * math.tau * min(1, max(0, (t - f) / (b - f)))
    return a
def tremble(c, t): return .009 * math.sin(t * 60) if any(a <= t < b for a, b in c.get('shake', [])) else 0
def tumble(c, t):   # falling over: slow at first, then all at once, one small bounce
    if not c.get('fall') or t < c['fall'][0]: return 0, 0
    a, d = c['fall'][:2]; T_ = c['fall'][2] if len(c['fall']) > 2 else .5; u = (t - a) / T_; k = u ** 2.6 if u < 1 else 1 - .07 * math.sin(min(1, (u - 1) / .45) * math.pi); return d * math.radians(87) * k, min(1, u ** 2) * .33
sm_ = lambda a, k, b: [tuple(a[i] + (k[i] - a[i]) * u for i in (0, 1)) for u in (0, .35, .7, .88)] + [tuple(k[i] + (b[i] - k[i]) * u for i in (0, 1)) for u in (.06, .18, .5, 1)]
def dressed(who): return who.get('dressed', PLAN.get('dressed', False))   # sleeves, trousers and boots instead of thin ink lines
def tube(pen, pts, w, col, rim=.021):   # an arm or a leg in cloth: ink round the outside, the cloth inside, a darker far side
    pen.fill(oval(*pts[0], w / 2 + rim, w / 2 + rim, 16), INK); pen.fill(oval(*pts[-1], w / 2 + rim, w / 2 + rim, 16), INK); pen.line(pts, w + 2 * rim, even=True)
    pen.fill(oval(*pts[0], w / 2, w / 2, 16), col); pen.fill(oval(*pts[-1], w / 2, w / 2, 16), col); pen.line(pts, w, col, even=True)
    n = len(pts); q = [(x + w * .24, y) for x, y in pts[2:n - 1]]; pen.line(q, w * .4, tone(col, .7), taper=True)
def boot_(pen, b, d, heel, col='#2b2230'):   # b = the ankle, d = where the toe points
    x, y = b; y = max(y, .03); q = [(x - d * .052, y + .07), (x + d * .05, y + .07), (x + d * .058, y + .018), (x + d * .135, y + .004 - heel), (x + d * .15, y - .03 - heel), (x - d * .05, y - .03 + heel * .4)]; pen.shape(sm(q, 4), col, .02)
def fist(pen, h, skin, up=0): pen.shape(oval(h[0], h[1], .055, .052, 20), skin, .02)
def turned(c, t):   # he is a ball, not a sticker: when the camera goes round him, his face slides round the other way. Only what changed since the shot began counts, so a camera that stands still changes nothing
    at = lambda e, u: (lambda q: math.atan2(e[0] - q[0], max(.3, q[1] - e[1])))(where(c, u)); a = max([0] + [k[0] for k in S.get('camera', []) if len(k) > 3 and k[3].get('cut') and k[0] <= t])
    return max(-.55, min(.55, -1.5 * math.sin(at(view(t)[0], t) - at(framed(a)[0], a))))
def person(pen, c, t):
    SHEEN[0] = PLAN['cast'][c['who']].get('sheen', PLAN.get('sheen', 0))
    who = PLAN['cast'][c['who']]; who = {**who, 'turning': (c['turns'][1], min(1, max(0, (t - c['turns'][0]) / (c['turns'][2] if len(c['turns']) > 2 else 1.1))))} if c.get('turns') else who; seed = sum(map(ord, c['who'])); f = mood(c, t, seed); p = keyed(c.get('pose', [[0, 'stand']]), t, pz_ := roomy(c, t)); late = keyed(c.get('pose', [[0, 'stand']]), t - .06, pz_); say = max([0] + [glide((t - a) / .25) * glide((b - t) / .25) for a, b in c.get('talk', [])]); drift = .45 * math.sin(t * 1.1 + seed)
    sw_ = swinging(c, t); way_ = c.get('facing', 1); thing = next((k[1] for k in reversed(c.get('hold', [])) if k[0] <= t), None)
    if sw_ is not None: near, far = ('r', 'l') if way_ > 0 else ('l', 'r'); sk = max(glide((t - a) / .25) * glide((b - t) / .25) for a, b in c['swing'] if a <= t < b); p.update({n: p[n] + (v - p[n]) * sk for n, v in ((near + 's', sw_ - 14), (near + 'e', 14), (far + 's', 24), (far + 'e', -70), ('lean', (sw_ - 115) * -.05 * way_))})
    doing(c, t, p); fast = pace(c, t); go, step, way, deep_, one_, slid = gait(c, t); ph = step * math.tau; br = math.sin(t * 2.1 + seed) * .003; fat, tall = who.get('width', 1), who.get('height', 1); skin, shirt = who.get('skin', '#f3ecff'), who.get('shirt', '#2fa58e'); trousers = who.get('trousers', '#3a3350'); sleeve = skin if who.get('undies') else who.get('sleeve', shade(shirt, .96))
    air, dip = springy(c, t); doing(c, t - .07, late); bend, bent = math.radians(p['bend']), math.radians(late['bend']); back = 0 if c.get('sit') else -.20 * math.sin(bend) * tall
    lean = math.radians(p['lean'] + (6 + 13 * fast) * way * go - 11 * way * slid + random.Random(seed).choice((-5, 5)) * max(0, 1 - abs(p['lean']) / 4) * (1 - go) + drift); hip = (.56 if c.get('sit') else .74) * tall + ((.022 + .03 * fast) * math.cos(2 * ph + 2.5) - .035) * go - (0 if c.get('sit') else (.16 * (1 - math.cos(bend)) + .15 * dip * (1 - go))) * tall; top = hip + .56 * tall + br + p['up']; skew = lambda x, y: (x + (y - hip) * math.sin(lean) * (.40 + .60 * min(1.1, max(0, y - hip) / (.56 * tall))) * 1.12, y); w = .178 * fat
    if bend: flat, cb, sb = skew, math.cos(bend), math.sin(bend); skew = lambda x, y: (lambda q: (back + q[0] * cb + (q[1] - hip) * sb, hip + (q[1] - hip) * cb - q[0] * sb))(flat(x, y))
    if c.get('sit'):   # legs bent over the edge of whatever he sits on
        pass
    for sd in () if c.get('sit') or who.get('print') == 'robe' else (-1, 1):   # thin ink legs
        # the foot on the floor stays where it is while he passes over it, the other one swings through with a bent knee
        q = (step + (.5 if sd > 0 else 0)) % 1; A_ = one_ / 4 * (.16 if deep_ else 1); u = max(0, q - .5) * 2; fx = (A_ * (1 - 4 * q) if q < .5 else A_ * (2 * glide(u) - 1)) * (way or 1); lift = ((.20 if deep_ else .12) + .16 * fast) * math.sin(math.pi * u)
        a = (back + sd * .095 * fat * (1 - .45 * go * abs(way)), hip + .06); b = (sd * .115 * fat * (1 - .75 * go * abs(way)) + fx * go + sd * .10 * air * (1 - go), .02 + lift * go + (.30 if sd > 0 else .22) * air * (1 - go)); dx, dy = b[0] - a[0], b[1] - a[1]; d_ = math.hypot(dx, dy); L_ = .405 * tall; bow = max(.0, L_ * L_ - d_ * d_ / 4) ** .5; f_ = way or sd; n_ = (-dy / d_ * f_, dx / d_ * f_)
        k = tuple((a[i] + b[i]) / 2 + n_[i] * (bow * max(go, min(1, 2 * max(air, dip))) + .025 * (1 - go)) for i in (0, 1)); m0, m1 = (tuple(o[i] + (k[i] - o[i]) * .62 for i in (0, 1)) for o in (a, b)); d = way if way and go > .3 else sd; heel = .05 * go * (math.sin(math.pi * u) if q >= .5 else 0)
        if dressed(who): tube(pen, [a] + [tuple((1 - v) ** 2 * m0[i] + 2 * v * (1 - v) * k[i] + v * v * m1[i] for i in (0, 1)) for v in [j / 9 for j in range(10)]] + [b], .078, trousers); boot_(pen, b, d, heel); continue
        pen.line([a] + [tuple((1 - v) ** 2 * m0[i] + 2 * v * (1 - v) * k[i] + v * v * m1[i] for i in (0, 1)) for v in [j / 9 for j in range(10)]] + [b], .044); pen.line([(b[0] - d * .022, b[1] + heel * .4), (b[0] + d * .1, b[1] - .004 - heel)], .034); pen.fill(oval(b[0], b[1] + .004, .027, .024, 12), INK); pen.fill(oval(b[0] + d * .1, b[1] - .002 - heel, .022, .017, 12), INK)
    x_ = across(c, t); near = [across(o, t) - x_ for o in S.get('cast', []) if o is not c]; look = c.get('look') or eyes(c, t) or ((.45 if min(near, key=abs) > 0 else -.45, 0) if near else (.45 * (way if way and go > .3 else c.get('facing', 1 if x_ <= 0 else -1)), 0)); 
    cam_ = turned(c, t); side_ = max(-1, min(1, (way * go if not deep_ else 0) + .30 * look[0] / .45 * (1 - go) + .9 * cam_)); look = (look[0] + cam_, look[1]); straight = skew
    turn = .72 * side_ * (0 if c.get('sit') or c.get('recline') else 1); skew = lambda x, y: straight(w * wrap(x / w, turn), y)   # a barrel turned the way he goes: his front goes round with it and his side comes into view, the outline stays
    look = (max(-1.1, min(1.1, look[0] + .5 * side_ * go)), look[1])
    legs_end = len(pen.v); draw_body(pen, who, w, hip, top, straight, look, turn); pen.form = [len(pen.v)]; [pen.put(*q, INK) for q in (straight(0, (hip + top) / 2), straight(w, (hip + top) / 2), straight(0, top))]; pr = None if who.get('undies') else who.get('print')
    if pr == 'buttons':
        for sd in (-.34, .34):
            for k in (.12, .24, .36): pen.shape(oval(*skew(sd * w, hip + k * tall), .017, .017, 12), '#ffd04a', .007)
    elif pr == 'police':   # collar, tie, buttons, pockets, shoulder tabs, badge, belt
        g, dk, tr = lambda x, y: skew(x * w, y), shade(shirt, .6), who.get('trim', '#f2c14b'); pen.line([g(.02, top - .12), g(.02, hip + .1)], .009, dk)
        for x in (-.52, .54):
            pen.shape([g(x - .24, top - .26), g(x + .24, top - .26), g(x + .23, top - .36), g(x - .23, top - .36)], shade(shirt, .94), .008); pen.shape([g(x - .27, top - .245), g(x + .27, top - .245), g(x + .25, top - .29), g(x, top - .305), g(x - .25, top - .29)], shade(shirt, 1.12), .008); pen.fill(oval(*g(x, top - .28), .009, .009, 10), tr)
        for sd in (-1, 1): pen.shape([g(sd * .5, top - .03), g(sd * .78, top - .07), g(sd * .84, top - .12), g(sd * .5, top - .075)], shade(shirt, .8), .008); pen.fill(oval(*g(sd * .56, top - .06), .01, .01, 10), tr); pen.shape([g(0, top), g(sd * .46, top + .01), g(sd * .5, top - .06), g(sd * .22, top - .12)], shade(shirt, 1.18), .01)
        pen.shape([g(-.1, top - .05), g(.12, top - .05), g(.17, top - .24), g(.01, top - .3), g(-.15, top - .24)], shade(shirt, .45), .009)
        for k in (.13, .2, .27): pen.shape(oval(*g(.1, hip + k), .012, .012, 12), tr, .005)
        x, y = g(.54, top - .17); pen.shape([(x + r * math.sin(i / 10 * math.tau), y + r * math.cos(i / 10 * math.tau)) for i in range(10) for r in [.048 if i % 2 == 0 else .026]], metal_(tr), .008); pen.fill(oval(x, y, .012, .012, 12), shade(tr, .6))
        pen.shape([g(-1.1, hip + .1), g(1.1, hip + .1), g(1.07, hip + .035), g(-1.07, hip + .035)], round_('#3a2a2e', light=False), .009); pen.shape([g(-.16, hip + .108), g(.2, hip + .108), g(.2, hip + .027), g(-.16, hip + .027)], metal_(tr), .008); pen.fill([g(-.08, hip + .085), g(.12, hip + .085), g(.12, hip + .05), g(-.08, hip + .05)], '#3a2a2e')
        pen.shape([g(.62, hip + .11), g(.92, hip + .11), g(.9, hip - .0), g(.66, hip - .0)], round_('#3a2a2e', light=False), .008)
    elif pr == 'sash': pen.shape([skew(-w * .8, top - .03), skew(-w * .3, top), skew(w * 1.02, hip + .16), skew(w * 1.0, hip + .04)], who.get('trim', '#ffd04a'), .012)
    if who.get('undies'): draw_shorts(pen, who, w, hip, lambda x, y: straight(x + .40 * turn * w * max(0, 1 - (x / w) ** 2), y), 3 * math.sin(t * 2 + seed))
    if c.get('sit'):
        for sd in () if c.get('recline') else (-1, 1):
            w_ = c.get('facing', 1); z = .035 * math.sin(t * 1.9 + seed + sd * .8); a = (sd * .075 * fat, hip + .075); b = (sd * .085 * fat + w_ * .10 + z, .045 + .02 * (sd > 0)); k = (sd * .11 * fat + w_ * .17 + z * .3, (a[1] + b[1]) / 2 + .10); 
            if dressed(who): tube(pen, [tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * k[i] + u * u * b[i] for i in (0, 1)) for u in [q / 12 for q in range(13)]], .078, trousers); boot_(pen, b, w_, 0); continue
            pen.line([tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * k[i] + u * u * b[i] for i in (0, 1)) for u in [q / 12 for q in range(13)]], .044); pen.fill(oval(*a, .022, .022, 12), INK); pen.line([b, (b[0] + w_ * .085, b[1] - .012)], .036); pen.fill(oval(*b, .022, .022, 12), INK); pen.fill(oval(b[0] + w_ * .085, b[1] - .012, .021, .018, 12), INK)
    body_end = len(pen.v)
    # head: big, a bit crooked, everyone's own shape
    hr = random.Random(seed); hx, hy = straight(.004 * math.sin(t * 1.1 + seed - .9), top); ny = hy; hx, hy = hx + .2555 * who.get('head', 1) * math.sin(bent * .7), hy + .2555 * who.get('head', 1) * math.cos(bent * .7); tip = math.radians(who.get('tip', hr.choice((-1, 1)) * hr.uniform(4, 9)) + late['lean'] * .8 + .7 * math.sin(t * 1.1 + seed - .8) + say * 2.2 * math.sin(t * 3.3 + seed)) - tilted(c, t) - bent * .5
    draw_head(pen, lambda x, y: (hx + x * math.cos(tip) - y * math.sin(tip), hy + x * math.sin(tip) + y * math.cos(tip)), who, f, look, seed); pen.form.append(len(pen.v)); [pen.put(hx + q * math.cos(tip), hy + q * math.sin(tip), INK) for q in (0, HR * U * who.get('head', 1))]   # loose points nobody sees: where his body and head are, for the light
    head_end = len(pen.v)
    arm = {}; props_ = []; hides = 0 if c.get('sit') or c.get('recline') or sw_ is not None or abs(side_) < .55 else 1 if side_ > 0 else -1   # turned sideways, the arm on the side he goes is behind his body
    for sd, s_, e_ in ((-1, 'ls', 'le'), (1, 'rs', 're')):   # thin ink arms over everything
        arm[sd] = len(pen.v); f0_ = len(pen.f); near_ = .9 - .42 * max(0, -sd * side_) * (0 if c.get('sit') or c.get('recline') else 1)
        pts, h = limb(straight(sd * w * near_, top - .11), p[s_] + (min(p[s_], 138) - p[s_]) * go + math.sin(ph + (0 if sd > 0 else math.pi)) * (17 + 30 * fast if p[s_] < 100 else 5) * sd * go + .4 * math.sin(t * 1.1 + seed - .5), p[e_], .29 * tall, .27 * tall, sd); (tube(pen, pts, .066, sleeve) if dressed(who) else (pen.line(pts, .041), pen.fill(oval(*pts[0], .023, .023, 12), INK))); ((thing and sd == way_) and props_.append((len(pen.v), h))); (thing and sd == way_ and held(pen, thing, h, sd * ((p[s_] + p[e_]) if thing not in ('pick', 'broom', 'hammer', 'plank', 'sword', 'rifle') else (lambda rest: rest + (p[s_] + p[e_] - rest) * (sk if sw_ is not None else 0))(128 if thing == 'pick' else 158 if thing != 'plank' else 90)))); (fist(pen, h, skin) if dressed(who) else pen.fill(oval(h[0], h[1], .039, .036, 16), INK))
        if props_ and sd == way_: props_[0] = (*props_[0], len(pen.v))
        if sd == hides and not (thing and sd == way_): moved = pen.f[f0_:]; pen.f[f0_:] = []; pen.f[:0] = moved; pen.v[arm[sd]:] = [(x, y, z - .2) for x, y, z in pen.v[arm[sd]:]]
    if c.get('recline'):   # lying back on a lounger: the body tips over at the hip, the head comes half way up again, the legs lie out along it
        fw = c.get('facing', 1); A_ = math.radians(c['recline']) * fw; spin = lambda q, o, a: (o[0] + (q[0] - o[0]) * math.cos(a) - (q[1] - o[1]) * math.sin(a), o[1] + (q[0] - o[0]) * math.sin(a) + (q[1] - o[1]) * math.cos(a)); O_ = (0, hip); neck = spin(straight(0, top), O_, A_)
        back = (arm[-fw], arm[fw] if arm[fw] > arm[-fw] else len(pen.v))   # the far arm goes behind his head
        for i, (x, y, z) in enumerate(pen.v):
            x, y = spin((x, y), O_, A_)
            if body_end <= i < head_end: x, y = spin((x, y), neck, -A_ * .62)
            pen.v[i] = (x, y, z - .22 if back[0] <= i < back[1] else z)
        if props_:
            n0, h, n1 = props_[0]; H = spin(h, O_, A_)
            for i in range(n0, n1): x, y, z = pen.v[i]; pen.v[i] = (*spin((x, y), H, -A_), z)
            if c.get('straw'): m_ = spin(spin((hx + c['straw'][0], hy + c['straw'][1]), O_, A_), neck, -A_ * .62); t_ = (H[0] + .02, H[1] + .15); q = q2(t_, ((t_[0] + m_[0]) / 2 + .03 * fw, max(t_[1], m_[1]) + .02), m_); pen.line(q, .036, even=True); pen.line(q, .02, '#ff5d6c', even=True)
        for sd, up_k in ((-1, .0), (1, .30)):   # one leg flat, one knee up
            a = (fw * .02, hip + (.02 if sd < 0 else .05)); b = (fw * (.80 if sd < 0 else .62) * tall, hip - .10); k = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2 * up_k + .03)
            pen.line([tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * k[i] + u * u * b[i] for i in (0, 1)) for u in [q / 16 for q in range(17)]], .044); pen.fill(oval(*b, .026, .026, 12), INK); toe = (b[0] + fw * .045, b[1] + .085) if sd < 0 else (b[0] + fw * .09, b[1] - .005); pen.line([b, toe], .036); pen.fill(oval(*toe, .021, .019, 12), INK)
        return neck
    keys = [(k[0], .042) for k in c.get('face', [])[1:]] + [(m[2] - .06, .022) for m in moves(c)] + [(h + .42, .055) for h in c.get('hop', [])]
    def spring(t, late=0):   # a soft dip when something hits him: down in a tenth of a second, up in two
        q = 0
        for k, amt in keys: u = t - k - late + .03; q = min(q, -amt * (glide(u / .13) if u < .13 else 1 - glide((u - .13) / .25)) if 0 < u < .38 else 0)
        return q
    a, b = spring(t), spring(t, .03); ty = ny * (1 + a)
    for i, (x, y, z) in enumerate(pen.v):
        if (i < legs_end if bend else y < hip) and not c.get('sit'): pen.v[i] = (x, y * (1 + a), z); continue
        if i < body_end or i >= head_end: pen.v[i] = (x * (1 - a * .9), y * (1 + a), z)
        else: pen.v[i] = (hx * (1 - a * .9) + (x - hx) * (1 - b * 1.1), ty + (y - ny) * (1 + b * 1.3), z)
    n = skew(0, top + .02); n = (n[0] * (1 - a * .9), n[1] * (1 + a)); an, up_ = tumble(c, t); J = max([0] + [.26 * 4 * u * (1 - u) for h in c.get('hop', []) for u in [(t - h) / .42] if 0 < u < 1]); C, S_ = math.cos(an), math.sin(an); J += height(c, t); W_ = spun(c, t); cw, sw = math.cos(W_), math.sin(W_); mid_ = .95 * tall; spin_ = lambda x, y: (x * cw + (y - mid_) * sw, mid_ + (y - mid_) * cw - x * sw); turn = lambda x, y: (lambda x, y: (x * C + y * S_ + tremble(c, t), y * C - x * S_ + up_ + J))(*(spin_(x, y) if W_ else (x, y)))
    if an or J or W_ or c.get('shake'): pen.v = [(*turn(x, y), z) for x, y, z in pen.v]
    return turn(*n)

# ---------- camera: [time, size, who/prop or [x,y,z], {side, high, lens, roll, take, cut, drift}]
SIZE = dict(far=(5.6, 1.9), both=(4.1, 1.05), full=(2.5, 1.02), waist=(1.35, 1.36), chest=(.98, 1.46), face=(.68, 1.55), prop=(1.0, .35))
SHAKES = [k for k in S.get('fx', []) if k[1] == 'shake']
def gone(how, t, T):   # how far along a prop's drive is, the same sums as the engine
    u = t / T
    if how == 'away': return u * u
    if how == 'stop': return u * (2 - u)
    if how != 'walk': return u
    q = min(.22, T / 3); v = 1 / (T - q); g = lambda x: x * x / (2 * q) if x < q else x - q / 2; return v * g(t) if t < T - q else 1 - v * g(T - t)
def thing(name, t):   # where a prop is: the camera can ride along with it, like with a person
    q = next((q for q in S.get('props', []) if name in (q.get('id'), q['what'])), None)
    if not q: raise SystemExit(f'the camera looks for "{name}", but nobody and nothing in this scene is called that')
    x, y = q['at'][:2]; z = q.get('z', 0); g = q.get('scale', 1)
    if q.get('drop'):
        a, H = q['drop'][:2]; D = max(.12, .3 * math.sqrt(H)); u = (t - a + D) / D; z += H if u < 0 else H * (1 - u * u) if u < 1 else 0
    if q.get('slide'): a, b, x0, x1 = q['slide'][:4]; x = x0 + (x1 - x0) * ease((t - a) / (b - a))
    d = q.get('drive') or []
    for i, m in enumerate(d if d and isinstance(d[0], list) else [d] if d else []):
        a, b, x0, x1 = m[:4]
        if not i or t >= a: x = x0 + (x1 - x0) * gone(m[4] if len(m) > 4 else None, min(b - a, max(0, t - a)), b - a)
    for a, b, H in q.get('leap', []):
        u = (t - a) / (b - a)
        if 0 < u < 1: z += H * 4 * u * (1 - u)
    return x, y, z + q.get('roll', q.get('size', .6) / 2) * g
def frame(k, t):
    h, mid = SIZE[k[1]] if isinstance(k[1], str) else (k[1], 1); g = k[2] if len(k) > 2 else S['cast'][0]['who']
    if isinstance(g, str) and '+' in g: q = [next((where(c, t) for c in S['cast'] if c['who'] == n), None) or thing(n, t)[:2] for n in g.split('+')]; x, y, z = (min(a for a, _ in q) + max(a for a, _ in q)) / 2, min(b for _, b in q), mid; h = max(h if k[1] != 'both' else 2.6, (max(a for a, _ in q) - min(a for a, _ in q) + 1.0) * 16 / 9 * .97); z = max(mid, h * .36) if k[1] == 'both' else mid   # wide enough for everybody
    elif isinstance(g, str) and not any(c['who'] == g for c in S['cast']): x, y, z = thing(g, t); z = max(z, .32 * h)
    elif isinstance(g, str): c = next(c for c in S['cast'] if c['who'] == g); x, y = where(c, t); z = (mid if isinstance(k[1], str) else max(.9, 1.745 - .29 * h)) * PLAN['cast'][g].get('height', 1)   # close pictures aim at the head, wide ones at the middle
    else: x, y, z = g
    o = k[3] if len(k) > 3 else {}; a = max(0, t - k[0]); a = a * a / (a + .5); sd = o.get('side', 0); dr = o.get('drift', .03) * 3.5 * (1 - math.exp(-a / 3.5))   # it never quite stands still: a slow push that starts from nothing
    return (x, y, z), [math.log(h * (1 - dr)), sd + (1 if sd >= 0 else -1) * dr * 40 * (1 if o.get('drift', 1) else 0), o.get('high', 5), o.get('lens', 38), o.get('roll', 0)]
def flight(K, t):   # "flow": one unbroken flight through every framing. It slows where the picture turns round, it never stops and starts again
    a = max([j for j, k in enumerate(K) if k[0] <= t and (j == 0 or len(k) > 3 and k[3].get('cut'))] or [0]); b = next((j for j in range(a + 1, len(K)) if len(K[j]) > 3 and K[j][3].get('cut')), len(K)); K = K[a:b]
    L = []   # "hold": lands here and stays that many seconds, drifting slowly closer and round: a frozen camera looks dead
    for j, k in enumerate(K):
        L.append(k); h = k[3].get('hold') if len(k) > 3 else 0
        if h and isinstance(k[1], (int, float)): L.append([min(k[0] + h, K[j + 1][0] - .3 if j + 1 < len(K) else 1e9), k[1] * (1 - .065 * min(h, 3)), k[2], {**k[3], 'side': k[3].get('side', 0) + math.copysign(3 * min(h, 3), k[3].get('side', 0) - (K[j - 1][3].get('side', 0) if j and len(K[j - 1]) > 3 else 0) or 1)}])
    K = [k for j, k in enumerate(L) if j == 0 or k[0] > L[j - 1][0] + .02]
    if t >= K[-1][0] or len(K) == 1: at, q = frame(K[-1], t); 
    T = [k[0] for k in K]; V = [[*x[0], *x[1]] for x in (frame([1e9, *k[1:]], t) for k in K)]; n = len(K)
    if n == 1: return at, q
    if t <= T[0]: return V[0][:3], V[0][3:]
    out = []
    for c in range(8):
        d = [(V[i + 1][c] - V[i][c]) / max(.05, T[i + 1] - T[i]) for i in range(n - 1)]; m = [d[0] * .9] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, n - 1)] + [d[-1] * .12]
        if t >= T[-1]: e = t - T[-1]; out.append((at + tuple(q))[c] + m[-1] * .5 * (1 - math.exp(-e / .5))); continue
        i = max(j for j in range(n - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h; out.append((2 * u ** 3 - 3 * u * u + 1) * V[i][c] + (u ** 3 - 2 * u * u + u) * h * m[i] + (3 * u * u - 2 * u ** 3) * V[i + 1][c] + (u ** 3 - u * u) * h * m[i + 1])
    return out[:3], out[3:]
# from one scene into the next in one move: the old scene starts it, the new one ends it. "enter" on the new scene, make.py writes "leave" on the old one
def swing(t):   # -> (turn, tilt, how far away)
    y = p = z = 0; n = S['dur']; i, o = S.get('enter'), S.get('leave')
    for kind, u, sgn in ((o, lambda D: max(0, (t - n + D) / D), 1), (i, lambda D: max(0, 1 - t / D), -1)):
        if kind in ('left', 'right'): y += sgn * (1 if kind == 'right' else -1) * 32 * u(.32) ** 2
        elif kind in ('in', 'out'): f = sgn * (-1 if kind == 'in' else 1); z += .62 * u(.27) ** 2 if f > 0 else -1.15 * u(.50) ** 2   # same speed on both sides, but not so far back that the edge of the set shows
        elif kind == 'sky': p += ease(min(1, u(.62)))   # 0 to 1: all the way up to the sky
    return y, p, z
def view(t):
    eye, at, d, lens, roll = framed(t); y, p, z = swing(t) if S.get('enter') or S.get('leave') else (0, 0, 0)
    if z: k = math.exp(z); eye = [at[0] + (eye[0] - at[0]) * k, at[1] + (eye[1] - at[1]) * k, max(.16, at[2] + (eye[2] - at[2]) * k)]; d *= k
    if y or p:   # it turns on the spot, like a head
        f = [b - a for a, b in zip(eye, at)]; L = math.sqrt(sum(v * v for v in f)); a = math.atan2(f[0], f[1]) + math.radians(y); e = math.asin(f[2] / L); e += max(0, math.radians(54) - e) * min(1, p); at = [eye[0] + L * math.cos(e) * math.sin(a), eye[1] + L * math.cos(e) * math.cos(a), eye[2] + L * math.sin(e)]
    return eye, at, d, lens, roll
def framed(t):   # [time, size, target, {side, high, lens, roll, take, cut, drift}]
    K = S['camera']; i = max([j for j, k in enumerate(K) if k[0] <= t] or [0]); at, q = frame(K[i], t)
    if S.get('flow'): at, q = flight(K, t)
    elif i + 1 < len(K):
        o = K[i + 1][3] if len(K[i + 1]) > 3 else {}; mv = min(o.get('take', .85), (K[i + 1][0] - K[i][0]) * .95); u = (t - K[i + 1][0] + mv) / mv; u = 0 if o.get('cut') else (glide(u) + ease(u)) / 2
        if u > 0: a2, q2_ = frame(K[i + 1], t); at = tuple(a + (b - a) * u for a, b in zip(at, a2)); q = [a + (b - a) * u for a, b in zip(q, q2_)]
    h, sd, hi, lens, roll = q; d = math.exp(h) / 2 / math.tan(math.radians(lens / 2)) * 1.05; sd, hi = math.radians(sd), math.radians(hi); eye = [at[0] + d * math.sin(sd) * math.cos(hi), at[1] - d * math.cos(sd) * math.cos(hi), max(at[2] + d * math.sin(hi), .16)]
    J = sum(k[2] * math.exp(-(t - k[0]) * 8) * math.sin((t - k[0]) * 52) for k in SHAKES if k[0] <= t < k[0] + .6); eye[2] += J; return eye, [at[0], at[1], at[2] + J * .6], d, lens, roll
