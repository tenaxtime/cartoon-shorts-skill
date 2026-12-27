# Faces, hair, hats and prints. Loaded by scene.py. Sizes are in drawing units: a head is 120 across the middle to the edge, y goes down.
# A face is eyes + brows + mouth, all plain numbers, so a new one is one line in FACES.
U, HR = .00253, 120
MORE_HATS, MORE_PRINTS = {}, {}   # name: how to draw it
def _f(eye='dot', bl=(.36, 0, .05, 1), br=None, m='line', w=.16, h=0, c=.03, eyeR=None, lid=.35, sz=1, gap=.27, slant=0, look=None, sk=0, mx=0, my=.42, tongue=0, blush=0, sweat=0, shade=0, tilt=0, shut=0, tears=0):
    return dict(tears=tears, eye=eye, bl=bl, br=br or bl, m=m, w=w, h=h, c=c, eyeR=eyeR or eye, lid=lid, sz=sz, gap=gap, slant=slant, look=look, sk=sk, mx=mx, my=my, tongue=tongue, blush=blush, sweat=sweat, shade=shade, tilt=tilt, shut=shut)
# brow: height above the eye, tilt (+ angry, - worried), bend, length. bl = left, br = right when it differs
FACES = dict(
    calm=_f(bl=(.40, 0, .05, 1)),
    smug=_f('lid', (.34, -.06, .08, 1.05), (.40, -.10, .09, 1.05), 'smirk', .19, .10, lid=.34, mx=.05, tilt=.06),
    grin=_f('dot', (.44, -.04, .07, 1), m='grin', w=.50, h=.25, my=.40, sz=1.05),
    happy=_f('dot', (.42, -.08, .07, 1), m='smirk', w=.17, h=.10, blush=1, tilt=.05),
    laugh=_f('happy', (.42, -.06, .07, 1), m='open', w=.33, h=.21, c=.10, my=.46, tongue=1, tilt=-.08),
    worried=_f('dot', (.38, -.24, .03, 1), m='wave', w=.21, h=.05, my=.45),
    scared=_f('wide', (.47, -.30, .02, 1), m='grit', w=.25, h=.16, my=.52, sz=1.1, sweat=1, tilt=.05),
    angry=_f('lid', (.17, .26, -.01, 1.05), m='line', w=.17, c=-.05, lid=.32),
    shout=_f('wide', (.24, .42, -.01, 1.15), m='open', w=.27, h=.25, c=-.04, my=.52, tongue=1, sz=.92),
    sad=_f('lid', (.34, -.36, .05, 1), m='frown', w=.20, h=.12, my=.45, lid=.22, slant=-.9),
    surprised=_f('dot', (.52, -.12, .08, 1), m='blob', w=.065, h=.075, my=.45, sz=1.12),
    shocked=_f('dot', (.50, -.22, .06, 1), m='open', w=.12, h=.13, c=0, my=.47, sz=1.12),
    evil=_f('glare', (.21, .44, -.02, 1.25), m='grin', w=.36, h=.17, my=.44),
    sly=_f('lid', (.20, .24, .02, 1), (.36, -.05, .07, 1), 'blob', .09, .04, lid=.34, sk=-.35, mx=.05, look=(.5, 0), tilt=-.04),
    think=_f('dot', (.30, .10, .02, 1), (.50, -.14, .09, 1), 'line', .13, 0, 0, sk=.28, mx=.04, tilt=.11, look=(.35, -.5)))
FACES['sip'] = _f('lid', (.30, .10, .04, 1), (.34, -.04, .07, 1), 'blob', .055, .045, lid=.42, mx=.05, look=(.4, 0))
SOUNDS = [dict(m='blob', w=.13, h=.045, c=0), dict(m='line', w=.13, h=0, c=.01), dict(m='blob', w=.10, h=.095, c=0), dict(m='line', w=.09, h=0, c=0), dict(m='blob', w=.17, h=.055, c=.01), dict(m='open', w=.15, h=.09, c=.02, tongue=1), dict(m='blob', w=.075, h=.07, c=0)]
def mood(c, t, seed):   # the face right now. A change squeezes the eyes shut for a beat, pops a little too far, then settles
    keys = c.get('face') or [[0, 'calm']]; i = max([j for j, k in enumerate(keys) if k[0] <= t] or [0])
    if keys[i][1] not in FACES: sys.exit(f"there is no face called {keys[i][1]}. Use one of: {', '.join(FACES)}")
    f = dict(FACES[keys[i][1]]); u = t - keys[i][0]
    if i and u < .4:
        if u < .084: f = dict(FACES[keys[i - 1][1]], shut=u / .084)
        else: q = (u - .084) / .316; f['shut'] = max(0, 1 - q * 5); f['sz'] *= 1 + .07 * math.sin(math.pi * min(1, q * 1.4)) if q < .714 else 1
    if any(a <= t < b for a, b in c.get('talk', [])): n = int(t * 8.5); f.update(SOUNDS[[4, 2, 0, 5, 1, 6, 4, 0, 2, 3, 5, 0, 6][(n * 5 + seed) % 13]]); f['bl'], f['br'] = [(v[0] + .035 * math.sin(t * 3.1 + seed), *v[1:]) for v in (f['bl'], f['br'])]
    b = (t + seed * .37) % 3.1
    if b < .17: f['shut'] = max(f['shut'], 1 - abs(b / .085 - 1))
    return f
def sh(c, k): r = rgb_(c); return '#' + ''.join('%02x' % round(min(255, max(0, x * (1 + k) if k < 0 else x + (255 - x) * k))) for x in r)
def rgb_(c): return [int(c[i:i + 2], 16) for i in (1, 3, 5)]
def q2(a, c, b, n=10): return [tuple((1 - u) ** 2 * a[i] + 2 * u * (1 - u) * c[i] + u * u * b[i] for i in (0, 1)) for u in [j / n for j in range(n + 1)]]
def c3(a, c, d, b, n=10): return [tuple((1 - u) ** 3 * a[i] + 3 * u * (1 - u) ** 2 * c[i] + 3 * u * u * (1 - u) * d[i] + u ** 3 * b[i] for i in (0, 1)) for u in [j / n for j in range(n + 1)]]
def el(x, y, a, b, n=20): return [(x + a * math.cos(i / n * math.tau), y + b * math.sin(i / n * math.tau)) for i in range(n)]
def rows_(poly, y):   # where a level line crosses a shape, left to right
    r = []; ax, ay = poly[-1]
    for bx, by in poly:
        if (ay > y) != (by > y): r.append(ax + (bx - ax) * (y - ay) / (by - ay))
        ax, ay = bx, by
    r.sort(); return r
def in_(poly, p): return sum(x > p[0] for x in rows_(poly, p[1] + 1e-7)) % 2 == 1
def bend_(q, k):   # a polygon with its corners rounded off, k = how far from the corner the curve starts, one for each point
    at = lambda a, b, u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u); n = len(q); return [p for i in range(n) for p in (q2(at(q[i], q[i - 1], k[i]), q[i], at(q[i], q[(i + 1) % n], k[i]), 5) if k[i] else [q[i]])]
def closer(spans, y0, r0, y1, r1, deep=5):   # rows of a shape between two heights, finer only where it splits in two or joins up
    if len(r0) == len(r1) and all(min(b, e) > max(a, d) for (a, b), (d, e) in zip(r0, r1)): return [(y0, r0, y1, r1)]
    if not deep: r = spans((y0 + y1) / 2); return [(y0, r, y1, r)]
    m = (y0 + y1) / 2; r = spans(m); return closer(spans, y0, r0, m, r, deep - 1) + closer(spans, m, r, y1, r1, deep - 1)
class Draw:   # a drawing board: move, turn and stretch, then fill shapes and pull ink lines
    def __init__(s, pen, place, step=.00007): s.pen, s.place, s.step, s.m = pen, place, step, [(1, 0, 0, 1, 0, 0)]
    def push(s, x=0, y=0, r=0, sx=1, sy=1): a, b, c, d, e, f = s.m[-1]; C, S_ = math.cos(r), math.sin(r); k = (C * sx, S_ * sx, -S_ * sy, C * sy); s.m.append((a * k[0] + c * k[1], b * k[0] + d * k[1], a * k[2] + c * k[3], b * k[2] + d * k[3], a * x + c * y + e, b * x + d * y + f))
    def pop(s): s.m.pop()
    def to(s, q): a, b, c, d, e, f = s.m[-1]; return [s.place(a * x + c * y + e, b * x + d * y + f) for x, y in q]
    def fill(s, q, c):   # c = a colour, or a function of x and y
        s.pen.z += s.step; n = len(s.pen.v)
        for p, w in zip(q, s.to(q)): s.pen.put(*w, c(*p) if callable(c) else c)
        s.pen.f.append(tuple(range(n, n + len(q))))
    def region(s, polys, c, m=56):   # only where all the shapes overlap
        lo, hi = max(min(p[1] for p in q) for q in polys), min(max(p[1] for p in q) for q in polys)
        if hi <= lo: return
        s.pen.z += s.step; last = None
        def spans(y):
            out = None
            for q in polys:
                r = rows_(q, y); r = list(zip(r[::2], r[1::2])); out = r if out is None else [(max(a, d), min(b, e)) for a, b in out for d, e in r if min(b, e) > max(a, d)]
            return out
        for i in range(m + 1):
            y = lo + (hi - lo) * min(max(i / m, .002), .998); now = spans(y)
            for y0, r0, y1, r1 in closer(spans, *last, y, now) if last and (last[1] or now) else []:
                for (a, b), (d, e) in zip(r0, r1):
                    n = len(s.pen.v); q = [(a, y0), (b, y0), (e, y1), (d, y1)]
                    for p, w in zip(q, s.to(q)): s.pen.put(*w, c(*p) if callable(c) else c)
                    s.pen.f.append((n, n + 1, n + 2, n + 3))
            last = (y, now)
    def soft(s, polys, c, m=48, k=26):   # like region, but with many columns, so the colour can change smoothly across
        lo, hi = max(min(p[1] for p in q) for q in polys), min(max(p[1] for p in q) for q in polys)
        if hi <= lo: return
        s.pen.z += s.step; last = None; seen = {}
        def spans(y):
            out = None
            for q in polys:
                r = rows_(q, y); r = list(zip(r[::2], r[1::2])); out = r if out is None else [(max(a, d), min(b, e)) for a, b in out for d, e in r if min(b, e) > max(a, d)]
            return out
        for i in range(m + 1):
            y = lo + (hi - lo) * min(max(i / m, .002), .998); now = spans(y)
            for y0, r0, y1, r1 in closer(spans, *last, y, now) if last and (last[1] or now) else []:
                for (a, b), (d, e) in zip(r0, r1):
                    n = len(s.pen.v); q = [(a + (b - a) * j / k, y0) for j in range(k + 1)] + [(d + (e - d) * j / k, y1) for j in range(k + 1)]
                    for p, w in zip(q, s.to(q)):
                        if p not in seen: seen[p] = c(*p)
                        s.pen.put(*w, seen[p])
                    s.pen.f += [(n + j, n + j + 1, n + k + 2 + j, n + k + 1 + j) for j in range(k)]
            last = (y, now)
    def brush(s, q, w, c=INK, clip=None):   # an outline pulled by hand: heavy underneath and to the right, light on top, never quite the same width
        r = []; n = len(q)
        for i in range(n): a, b = q[i], q[(i + 1) % n]; m = max(1, min(60 if clip else 12, round(math.hypot(b[0] - a[0], b[1] - a[1]) / (3 if clip else 9)))); r += [(a[0] + (b[0] - a[0]) * j / m, a[1] + (b[1] - a[1]) * j / m) for j in range(m)]
        r = [p for i, p in enumerate(r) if math.hypot(p[0] - r[i - 1][0], p[1] - r[i - 1][1]) > .4]; m = len(r)
        if m < 3: return
        sg = 1 if sum(r[i - 1][0] * r[i][1] - r[i][0] * r[i - 1][1] for i in range(m)) > 0 else -1; K = n * .28 + w; L = 0; P = s.to(r); C = s.to([(0, 0), (1, 0), (0, 1)]); k = abs((C[1][0] - C[0][0]) * (C[2][1] - C[0][1]) - (C[1][1] - C[0][1]) * (C[2][0] - C[0][0])) ** .5
        s.pen.z += s.step; dots, at, out = [], [], []; ok = [in_(clip, p) for p in r] if clip else None
        H = []
        for i in range(m):
            a, p, z = r[i - 1], r[i], r[(i + 1) % m]; dx, dy = z[0] - a[0], z[1] - a[1]; l = math.hypot(dx, dy) or 1; L += math.hypot(p[0] - a[0], p[1] - a[1]); nx, ny = sg * dy / l, -sg * dx / l
            H.append(w * (.88 + .28 * max(0, ny * .8 + nx * .5) - .06 * max(0, -ny) + .13 * (math.sin(L * .019 + K) * .5 + math.sin(L * .043 + K * 2.3) * .32 + math.sin(L * .11 + K * 4.1) * .18)) / 2 * k)
        for _ in range(4): H = [(H[i - 1] + 2 * H[i] + H[(i + 1) % m]) / 4 for i in range(m)]
        for i in range(m):
            a, p, z, h = r[i - 1], r[i], r[(i + 1) % m], H[i]
            t = math.atan2(p[1] - a[1], p[0] - a[0]) - math.atan2(z[1] - p[1], z[0] - p[0]); A, B, Z = P[i - 1], P[i], P[(i + 1) % m]; bend = abs(math.sin(t / 2)) > .22
            if bend and (not ok or ok[i]): dots.append((B, h))
            at.append(len(s.pen.v))
            for S1, S2 in ([(A, B), (B, Z)] if bend else [(A, Z)]): X, Y = S2[0] - S1[0], S2[1] - S1[1]; l = math.hypot(X, Y) or 1; s.pen.put(B[0] - Y / l * h, B[1] + X / l * h, c); s.pen.put(B[0] + Y / l * h, B[1] - X / l * h, c)
            out.append(len(s.pen.v) - 2)
        for i in range(m):
            j = (i + 1) % m
            if not ok or ok[i] or ok[j]: s.pen.f.append((out[i], out[i] + 1, at[j] + 1, at[j]))
        for p, h in dots: s.pen.fill(oval(*p, h, h, 10), c)
    even = False
    def line(s, q, w, c=INK, closed=False, clip=None):
        if closed and w >= 3 and not s.even: s.brush(q, w * 1.12, c, clip); return
        if clip:
            run = []
            for p in list(q) + ([q[0]] if closed else []) + [None]:
                if p and in_(clip, p): run.append(p)
                else: len(run) > 1 and s.line(run, w, c); run = []
            return
        a, b, c_, d, _, _ = s.m[-1]; k = abs(a * d - b * c_) ** .5 * U * HS[0]; q = s.to(q); s.pen.z += s.step; W = w * k; s.pen.line(q, W, c, closed, even=True); n = len(q)
        for i in range(n):   # round ends and corners
            p, r = q[i - 1], q[(i + 1) % n]; end = not closed and i in (0, n - 1); a1, a2 = math.atan2(q[i][1] - p[1], q[i][0] - p[0]), math.atan2(r[1] - q[i][1], r[0] - q[i][0])
            if end or abs(math.sin((a2 - a1) / 2)) > .3: s.pen.fill(oval(*q[i], W / 2, W / 2, 10), c)
    def shape(s, q, c, w=8, clip=None): c and s.fill(q, c); w and s.line(q, w, closed=True)
    def taper(s, a, c, b, w, col=INK, edge=.55):
        dx, dy = b[0] - a[0], b[1] - a[1]; d = math.hypot(dx, dy) or 1; n = (-dy / d * w, dx / d * w); q = q2(a, (c[0] - n[0], c[1] - n[1]), b)[:-1] + q2(b, (c[0] + n[0], c[1] + n[1]), a)[:-1]; s.fill(q, col); s.line(q, w * edge, col, closed=True)
MORE_BEARDS = {}
HS = [1]
step_ = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
def thick(q, side, drop, grow, out=0):   # the outline: heavy underneath and on the shaded side, thin toward the light
    cx, cy = sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q); return [(cx + (x - cx) * grow + side, cy + (y - cy) * grow + drop) for x, y in q]
def lit3(c, w=125):   # light from the left, dark at the far edge
    A, B_, C = sh(c, -.12), sh(c, .30), sh(c, -.42); return lambda x, y: mix(mix(c, B_, .75 * step_(.55, 0, abs(x / w + .45))), C, .85 * step_(-.05, 1.05, x / w))
def down(c, y0, y1): A, B_ = sh(c, .16), sh(c, -.28); return lambda x, y: mix(A, B_, min(1, max(0, (y - y0) / (y1 - y0))))
def draw_face(g, X, Y, f, look, ink):
    R = HR * 1.02; side = max(-1, min(1, look[0])); lw = R * .060; sk = f['shut']; INK = '#0a0608'; g.even = True   # the face is bigger and blacker than the rest, and its lines are steady
    if f['blush']: [g.fill(el(X + d * R * .47, Y + R * .22, R * .13, R * .065), '#f7b0b8') for d in (-1, 1)]
    for d in (-1, 1):
        far = 1 - .16 * max(0, d * side); kind = f['eyeR'] if d > 0 else f['eye']; x = X + d * R * f['gap'] * (.88 if f['eye'] == 'wide' else 1) * (1 - .10 * d * side); wide = kind == 'wide'
        if sk > .6: kind = 'shut'
        z = (min(1, f['sz']) * .92 if kind == 'shut' else f['sz']) * R; g.push(x, Y, 0, far)
        if kind == 'dot': g.fill(el(side * R * .02, look[1] * R * .02, z * .092, z * .155 * (1 - .8 * sk)), INK); g.fill(el(side * R * .02 + z * .025, -z * .07, z * .022, z * .03, 10), '#f4f2f6')
        elif kind == 'lid':
            ly = -z * .155 + z * .31 * f['lid']; g.push(r=d * f['slant'] * .16); a, b = z * .098, z * .165; oy = look[1] * R * .015; q = [p for p in el(side * z * .05, oy, a, b, 48) if p[1] > ly]; e = math.sqrt(max(0, 1 - ((ly - oy) / b) ** 2)) * a
            g.fill(sorted(q, key=lambda p: math.atan2(p[1] - ly, p[0] - side * z * .05)) + [(side * z * .05 - e, ly), (side * z * .05 + e, ly)], INK); g.line(q2((-z * .185, ly + z * .012), (0, ly - z * .022), (z * .185, ly + z * .006)), lw); g.pop()
        elif kind == 'wide': r = z * .215 * (1 - .5 * sk); g.shape(el(0, 0, r, r * 1.02 * (1 - .7 * sk), 30), '#ffffff', lw * .95); g.fill(el(side * r * .42, look[1] * r * .42, R * .068, R * .068, 16), INK)
        elif kind == 'happy': g.line(c3((-z * .17, z * .06), (-z * .09, -z * .13), (z * .09, -z * .13), (z * .17, z * .06)), lw * 1.05)
        elif kind == 'squeeze': g.line([(-d * z * .13, -z * .11), (d * z * .10, 0), (-d * z * .13, z * .10)], lw * 1.05)
        elif kind == 'shut' and f['eye'] != 'shut': g.line(q2((-z * .16, z * .035), (0, z * .165), (z * .16, z * .035)), lw * 1.05)   # a blink: a soft curve, clear of the eyebrow
        elif kind == 'shut': g.push(r=f['slant'] if f['eye'] == 'shut' else 0); g.line(q2((-z * .17, 0), (0, z * .035), (z * .17, 0)), lw * 1.1); g.pop()
        elif kind == 'glare':
            g.push(sx=d); g.shape(q2((-z * .20, z * .03), (-z * .02, -z * .11), (z * .24, -z * .16))[:-1] + q2((z * .24, -z * .16), (z * .22, z * .10), (z * .02, z * .12))[:-1] + q2((z * .02, z * .12), (-z * .12, z * .11), (-z * .20, z * .03))[:-1], '#ffffff', lw)
            g.fill(el(z * .03 + d * side * z * .05, 0, z * .055, z * .055, 14), INK); g.line(q2((-z * .10, z * .19), (z * .06, z * .20), (z * .18, z * .11)), lw * .55); g.pop()
        g.pop(); b = f['br'] if d > 0 else f['bl']; g.push(x + d * R * .015, Y - R * (b[0] + (.06 if wide else 0)) + sk * R * .012, d * -b[1], far); L = R * .175 * b[3]; h = R * .044; B = R * (.012 + b[2] * .55); q = 1 if d < 0 else -1   # a blunt dab of a brush, thick end toward the nose
        g.shape([(-q * L * 1.04, R * .035 + h * .55), (-q * L * .98, R * .035 - h * .55)] + q2((-q * L * .98, R * .035 - h * .55), (-q * L * .05, -B - h * 2.3), (q * L, R * .02 - h))[1:] + [(q * L * 1.07, R * .02 + h * .75)] + q2((q * L * 1.07, R * .02 + h * .75), (q * L * .10, -B + h * .15), (-q * L * 1.04, R * .035 + h * .55))[1:-1], ink, 0); g.pop()
    m, w, h, c = f['m'], R * f['w'] * (1 - .10 * abs(side)), R * max(f['h'], .001), R * f['c']; g.push(X + R * (f['mx'] + .06 * side), Y + R * f['my'], f['sk'])
    if m == 'line': g.taper((-w, -c), (0, c * 1.6), (w, -c), R * .040)
    elif m == 'smirk': g.shape(q2((-w, -h * .30), (-w * .1, h * .30), (w * .92, -h * .62))[:-1] + q2((w * .92, -h * .62), (w * .75, h * .85), (w * .02, h * .92))[:-1] + q2((w * .02, h * .92), (-w * .55, h * .75), (-w, -h * .30))[:-1], INK, lw * .5)
    elif m == 'blob': g.shape(c3((-w, -h * .1 + c), (-w * .7, -h * 1.1), (w * .6, -h * 1.15), (w, -h * .05 + c))[:-1] + c3((w, -h * .05 + c), (w * .75, h * 1.1), (-w * .65, h * 1.1), (-w, -h * .1 + c))[:-1], INK, lw * .35)
    elif m == 'open':
        a = (-w, -h * .55 - c * .7); q = c3(a, (-w * .45, -h * .82 + c * .4), (w * .45, -h * .82 + c * .4), (w, a[1]))[:-1] + c3((w, a[1]), (w * 1.08, h * .45), (w * .62, h), (0, h))[:-1] + c3((0, h), (-w * .62, h), (-w * 1.08, h * .45), a)[:-1]; g.fill(q, '#2a0f1c')
        if f['tongue']: g.region([q, el(w * .05, h * .88, w * .66, h * .48, 24)], '#d95468', 14)
        if h > R * .12: g.region([q, el(0, -h * .92, w * .80, h * .34, 24)], '#ffffff', 12)
        g.line(q, lw * .9, closed=True)
    elif m == 'grin':
        a = (-w, -h * .42 - c); b = (w, -h * .52 - c); q = q2(a, (0, h * .10 + c * .3), b, 14)[:-1] + c3(b, (w * .86, h * .55), (w * .42, h * .98), (-w * .05, h * .98))[:-1] + c3((-w * .05, h * .98), (-w * .48, h * .98), (-w * .86, h * .45), a)[:-1]; g.fill(q, '#ffffff'); n = 2 if w > R * .42 else 1.5
        for i in range(int(2 * n) + 1): k = (i - n) / (n + .75); g.line(q2((w * k * .98, -h), (w * k * .94, 0), (w * k * .72, h), 40), lw * .55, clip=q)
        g.line(q2((-w, h * .02), (0, h * .98), (w, -h * .08), 40), lw * .55, clip=q); g.line(q, lw * .95, closed=True)
    elif m == 'grit':
        r = min(w, h) * .5; q = [(sx * (w - r) + r * math.cos(o + i / 5 * math.pi / 2), sy * (h - r) + r * math.sin(o + i / 5 * math.pi / 2)) for sx, sy, o in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, math.pi * 1.5)) for i in range(6)]; g.fill(q, '#ffffff'); n = 1 if h < R * .08 or w <= R * .2 else 2; l = lw * (.45 if h < R * .08 else .62)
        for i in range(-n, n + 1): k = i * w * (.42 if n > 1 else .6); g.line([(k, -h), (k, h)], l)
        g.line([(-w, 0), (w, 0)], l); g.line(q, lw, closed=True)
    elif m == 'frown':
        Q = [(u * w * (1 + .04 * u), h * (.62 - 1.2 * (1 - u * u) ** 1.25 + .16 * u)) for u in [i / 8 - 1 for i in range(17)]]
        for i in range(16): g.line(Q[i:i + 2], lw * (.72 + .62 * math.sin((i + .5) / 16 * 2.7 + .25)))
    elif m == 'wave': g.line(c3((-w, h * .3), (-w * .7, -h), (-w * .5, -h), (-w * .33, 0)) + c3((-w * .33, 0), (-w * .15, h), (w * .05, h), (w * .2, 0))[1:] + c3((w * .2, 0), (w * .4, -h), (w * .7, -h * .9), (w, h * .2))[1:], lw)
    g.pop()
    g.even = False
    if f['tears']:
        for d in (-1, 1):
            for x, y, z in ((.58, .10, .085), (.70, .36, .065)): z *= R * f['tears']; g.push(X + d * R * x, Y + R * y, -d * .4); g.shape(sm([(0, -z * 1.5), (z * .8, 0), (z * .55, z * .85), (-z * .55, z * .85), (-z * .8, 0)], 4), '#8fd0ee', z * .3); g.pop()
    if f['sweat']: z = R * .105; g.push(X - R * (.74 + .3 * side), Y - R * .36, .15); g.shape(c3((0, -z * 1.5), (z * .35, -z * .6), (z * .85, -z * .1), (z * .85, z * .35))[:-1] + c3((z * .85, z * .35), (z * .85, z * 1.1), (-z * .85, z * 1.1), (-z * .85, z * .35))[:-1] + c3((-z * .85, z * .35), (-z * .85, -z * .1), (-z * .35, -z * .6), (0, -z * 1.5))[:-1], '#8fd0ee', z * .24); g.pop()
OUTLINE = ((-1.03, .02), (-.91, -.50), (-.53, -.86), (-.02, -.985), (.52, -.86), (.90, -.51), (1.04, 0), (.93, .47), (.55, .84), (.03, .985), (-.50, .87), (-.89, .51))   # nearly a ball, no two sides the same
def over(c, a, k): return mix(c, a, k)
def glasses(g, who, X, Y, look, R):
    k = who.get('glasses')
    if not k: return
    w, h, rim = (R * .25, R * .19, '#e3b04a') if k == 'shades' else (R * .235, R * .225, INK); sd = max(-1, min(1, look[0]))
    for d in (-1, 1): g.line([(X + d * R * .50, Y - R * .03), (X + d * R * (.98 - .25 * d * sd), Y - R * .10)], 5, INK)
    for d in (-1, 1):
        x = X + d * R * .285 * (1 - .10 * d * sd); q = sm([(x - w, Y - h * .85), (x, Y - h), (x + w, Y - h * .85), (x + w * .92, Y + h * .25), (x + d * w * .15, Y + h * 1.05), (x - w * .92, Y + h * .25)]) if k == 'shades' else el(x, Y, w, h, 34)
        if k == 'shades':
            g.soft([q], lambda x_, y_: mix('#2a5fa8', '#f0954a', step_(-.7, .7, (y_ - Y) / h)), 20, 8)
            for o in (-.30, .10): g.region([q, [(x + w * o, Y - h * 2), (x + w * (o + .22), Y - h * 2), (x + w * (o - .25), Y + h * 2), (x + w * (o - .47), Y + h * 2)]], '#e9f4ff', 14)
            g.line(q, 9.5, closed=True); g.line(q, 4, rim, closed=True)
        else: g.line(q, 5, closed=True)
    g.line(q2((X - R * .06, Y - R * .04), (X, Y - R * .09), (X + R * .06, Y - R * .04)), 5, INK)
glint = lambda c: '#ffcf9a' if max(rgb_(c)) - min(rgb_(c)) > 40 else sh(c, .7)   # warm light on brown and red hair, plain light on grey, white and black
tuft_ = lambda who: who.get('style', 'tuft' if who.get('hair') and not who.get('hat') else None) == 'tuft'   # the tuft stands behind the head, the rest sits on it
def topper(g, who, hair, R, look, seed):   # what breaks the round outline: a tuft, a knot, or a whole head of curls
    st = who.get('style', 'tuft' if hair and not who.get('hat') else None); dk = sh(hair, -.62) if hair else INK
    if who.get('hat') or not hair: return
    ball = lambda cx, cy, r_: (lambda x, y: over(over(hair, glint(hair), .30 * step_(.75, 0, math.hypot(x - cx + r_ * .4, y - cy + r_ * .45) / r_)), '#1c0a18', .50 * step_(.35, 1.5, math.hypot(x - cx + r_ * .4, y - cy + r_ * .45) / r_)))
    if st == 'tuft':   # two or three fat locks, drawn like the rest of him
        for pts, k in ((((-.30, -.84), (-.34, -1.10), (-.12, -1.30), (.20, -1.36), (.06, -1.18), (.16, -.96), (.02, -.80)), -.20), (((-.02, -.86), (-.04, -1.10), (.18, -1.26), (.52, -1.24), (.38, -1.10), (.44, -.92), (.26, -.80)), .02)):
            q = sm([(R * x, R * y) for x, y in pts]); g.shape(q, down(sh(hair, k), -R * 1.34, -R * .72), 8)
    elif st == 'knot':
        q = sm([(-20, -112), (-27, -134), (-10, -156), (12, -178), (18, -152), (30, -134), (22, -112)]); g.shape(thick(q, 2.5, 1, 1.07), INK, 4); g.soft([q], ball(2, -138, 34), 24, 12); g.line(q, 5, closed=True); g.line(q2((-10, -122), (-6, -145), (8, -160)), 2, dk)
    elif st == 'curls':
        C = [(-104, -46, 25), (-88, -80, 29), (-52, -106, 31), (-8, -119, 33), (38, -112, 31), (78, -88, 29), (104, -50, 24), (-60, -76, 25), (-18, -84, 27), (28, -83, 26), (66, -68, 23)]
        for x, y, z in C: g.fill(el(x + 3, y + 1, z + 7, z + 7, 22), INK)
        wave = lambda x, y: over(over(hair, glint(hair), .26 * step_(100, 0, math.hypot(x + 46, y + 116))), '#1c0a18', .46 * step_(-30, 120, x * .8 + (y + 84) * .9))
        for x, y, z in C: g.soft([el(x, y, z, z, 24)], wave, 14, 10)
        for x, y, z, v, n in ((-84, -76, 19, 2.6, 8), (-48, -98, 21, 3.4, 9), (-4, -108, 22, 3.0, 8), (42, -100, 20, 3.9, 9), (80, -78, 17, 4.4, 8), (-30, -74, 15, .4, 7), (22, -72, 16, .2, 8), (62, -60, 13, .6, 7)): g.line([(x + z * math.cos(v + j * .30), y + z * math.sin(v + j * .30)) for j in range(n)], 3, dk)
def draw_head(pen, T, who, f, look, seed):
    HS[0] = who.get('head', 1); hr = random.Random(seed); g = Draw(pen, lambda x, y: T(x * U * HS[0], -y * U * HS[0])); R = HR; own = hr.uniform(0, 4)
    sx, sy = (hr.uniform(.985, 1.02), hr.uniform(.975, 1.01)); h = sm([(R * (.5 * x + .5 * x / math.hypot(x, y)) * (sx + .008 * math.sin(i * 2.7 + own * 5.1)), R * (.5 * y + .5 * y / math.hypot(x, y)) * (sy + .008 * math.sin(i * 2.7 + own * 5.1))) for i, (x, y) in enumerate(OUTLINE)])
    who.get('hair') and tuft_(who) and topper(g, who, who['hair'], R, look, seed); g.shape(thick(h, 1.4, 1.8, 1.018), INK, 8.5); skin = who.get('skin', '#fffdf8')
    def glow(x, y):   # a white ball: warm where the light lands, soft lavender rolling round the shaded side and under the chin
        u, v = x / R, y / R; d = step_(.50, 1.22, math.hypot(u + .30, v + .30)); warm = 'skin' in who; c = over(skin, sh(skin, -.30), .62 * d) if warm else over(skin, '#a99ac8', .40 * d); return over(c, '#fff3da', (.28 if warm else .55) * step_(.62, .0, math.hypot(u + .42, v + .40)))   # real skin gets a darker skin shadow: purple on peach turns pink
    if who.get('turning'):   # his colour changes, climbing from the chin to the hair
        col, k = who['turning']; edge = R * (1.05 - 2.9 * k); plain = glow; low = lambda y: min(1, max(0, (y - edge) / (R * .8))); glow = lambda x, y: (lambda a, b: '#%02x%02x%02x' % tuple(round(p * (1 - low(y) + low(y) * q / 255)) for p, q in zip(a, b)))(rgb_(plain(x, y)), rgb_(col))
    g.soft([h], glow, 56, 34)
    if f['shade']: g.region([h, [(-200, -200), (200, -200), (200, R * .3), (-200, R * .3)]], lambda x, y: mix(glow(x, y), '#1c0e28', min(.88, .62 * min(1, (R * .3 - y) / (R * .325)) + .26 * max(0, (-y - .025 * R) / (R * .975)))), 40)
    hair, lx = who.get('hair'), look[0] * 7; slid = .75 * math.tanh(look[0] / .75); past = math.copysign(max(0, abs(look[0]) - .45), look[0]); fx, fy = R * (.02 + .30 * slid), R * (.02 + .12 * look[1])
    if hair:
        th = max(-.62, min(.62, look[0] * .42 + past * .9 + who.get('part', .25 if seed % 2 else -.2))); X_ = lambda a: R * 1.16 * math.sin(a) if abs(a) < 1.57 else None; l, r = X_(th - 1.24), X_(th + 1.24); E = 170; up_ = max(0, max(f['bl'][0], f['br'][0]) + (.06 if 'wide' in (f['eye'], f['eyeR']) else 0) - .36) * .95; l = -E if l is None else l; r = E if r is None else r; y = -R * (.50 + up_)   # high eyebrows push the hair up, so they never vanish into it
        q = [(-E, -170), (E, -170), (E, R * .16)] + ([(min(E, r + 16), R * .20), (r, -R * .12)] if r < R * .96 else []); K = [0] * 3 + [.45] * (len(q) - 3); a, b = min(r, E) - 10, max(l, -E) + 10
        for u, v in ((0, .12), (.09, .02), (.15, .05), (.23, -.045), (.33, -.02), (.39, -.075), (.52, -.05), (.57, -.085), (.70, -.035), (.75, -.06), (.87, .03), (.92, .015), (1, .13)): q.append((a + (b - a) * u, y + R * (v + .03))); K.append(.20)   # locks: small points along the edge
        side_ = [(l, -R * .12), (max(-E, l - 16), R * .20)] if l > -R * .96 else []; q = bend_(q + side_ + [(-E, R * .16)], K + [.45] * len(side_) + [0]); base = down(hair, -R, R * .4); far = q2((-R * .62, -R * 1.2), (-R * .40, -R * .78), (-R * .72, -R * .30)) + q2((-R * .72, -R * .30), (-R * .86, 0), (-R * .70, R * .7))[1:] + [(-200, R), (-200, -200)]
        def tone_(x, y): u, v = x / R, y / R; c = over(sh(hair, -.10), '#1c0a18', .55 * step_(.1, 1.05, u * .75 + v * .35 + .25)); return over(c, glint(hair), .30 * step_(.55, .0, math.hypot(u + .38, (v + .74) * 1.7)))
        h2 = [(x * 1.004, y * 1.004) for x, y in h]; g.region([h2, q], sh(hair, -.10), 48); g.soft([h2, q], tone_, 44, 22)
        g.line(q, 4.5, closed=True, clip=h2)
    if who.get('stubble'):   # short strokes along the jaw
        c = who['stubble'] if isinstance(who['stubble'], str) else '#857a7c'; no = lambda i, k: math.sin(i * 127.1 + k * 311.7) * 43758.5 % 1
        for i in range(26): a = .46 + (i + .8 * no(i, 1)) / 26 * 2.2; rr = R * (.76 + .17 * no(i, 2)); x, y = fx * .5 + math.cos(a) * rr, math.sin(a) * rr; a += .5 * (no(i, 3) - .5); l = 2.5 + 4 * no(i, 4); g.line([(x, y), (x + math.cos(a) * l, y + math.sin(a) * l)], 2.4 + 1.1 * no(i, 5), c, clip=h)
    tuft_(who) or topper(g, who, hair, R, look, seed); beard = who.get('beard') or who.get('chin'); fy += R * ((.09 if beard else .13) if who.get('hat') or who.get('style') == 'curls' else 0); f = dict(f, my=f['my'] + .06) if who.get('mustache') else f
    if beard: c = beard if isinstance(beard, str) else hair or '#7a4522'; low = fy + R * (f['my'] + (.05 if f['m'] in ('line', 'wave', 'frown') else max(f['h'], .04))); draw_beard(g, who.get('beard_style', 'goatee'), c, fx + R * .02, min(R * .86, max(R * .66, low + R * .07)), R, slid)
    draw_face(g, fx, fy, f, look, '#1a1114'); glasses(g, who, fx, fy, look, R)
    if who.get('mustache'):
        mx, my = fx * 1.05, fy + R * .29; c = down(who['mustache'], my - 14, my + 16)
        for d in (-1, 1): k = 1 - .12 * max(0, d * look[0]); g.shape(sm([(mx + d * x * k, my + y) for x, y in ((-1, -6), (16, -12), (36, -5), (54, 2), (66, -10), (62, 9), (44, 16), (22, 12), (3, 7))], 4), c, 5)
    hat = who.get('hat')
    if hat: g.push(lx * .5, 0); draw_hat(g, hat, who.get('hat_color', '#8a5a34'), who.get('band', '#e8333f'), who.get('print') == 'police' and who.get('trim', '#f2c14b')); g.pop()
def fur(g, q, c, y0, y1, lines=()):   # one piece of beard: outline, light from the left, a few strands
    g.shape(thick(q, 1.5, 2, 1.02), INK, 5); g.region([q], c, 40); g.soft([q], lambda x, y: over(over(c, sh(c, .35), .35 * step_(10, -70, x)), '#1c0a18', .42 * step_(y0, y1, y + x * .35)), 26, 24)
    for l in lines: g.line(l, 2.2, sh(c, -.45), clip=q)
    g.line(q, 5.5, closed=True)
def draw_beard(g, kind, c, X, Y, R, turn):   # X = under the mouth, Y = just below it. Every beard starts there and hangs from the chin, so it can never cover the mouth
    if kind in MORE_BEARDS: MORE_BEARDS[kind](g, c, X, Y, R, turn); return
    b = R * 1.01; q = sm([(X - .20 * R, Y + .06 * R), (X, Y), (X + .20 * R, Y + .06 * R), (X + .21 * R, b), (X + .10 * R, b + .20 * R), (X + .01 * R, b + .32 * R), (X - .10 * R, b + .20 * R), (X - .21 * R, b)])
    fur(g, q, c, Y, b + .4 * R, [q2((X - .07 * R, b - .02 * R), (X - .06 * R, b + .10 * R), (X - .01 * R, b + .20 * R)), q2((X + .08 * R, b), (X + .07 * R, b + .08 * R), (X + .03 * R, b + .16 * R))])
def draw_hat(g, hat, c, b, star):
    B = -HR * .55
    def solid(q, fill):
        q = sm([(x, B + y) for x, y in q]); cx, cy = 0, -90; g.shape([(cx + (x - cx) * 1.02 + 4, cy + (y - cy) * 1.02 + 3) for x, y in q], INK, 5); (g.soft([q], fill, 30, 26) if callable(fill) else g.region([q], fill, 40)); g.line(q, 5.5, closed=True)
    flat = lambda q, col, w: (lambda z: (g.soft([z], lambda x, y: over(col, '#1c0a30', .42 * step_(10, 125, x)), 10, 20), g.line(z, w * .6, sh(col, -.75), closed=True)))(sm([(x, B + y) for x, y in q]))
    def ball(x, y, r, col='#e8bb52'): g.fill(el(x + 1, B + y + 1, r + 3, r + 3, 18), INK); g.fill(el(x, B + y, r, r, 18), col); g.fill(el(x - r * .3, B + y - r * .3, r * .4, r * .4, 12), sh(col, .6))
    if hat == 'top':
        solid([(-80, 2), (-76, -80), (-86, -150), (0, -160), (88, -150), (78, -80), (82, 2)], lit3(c, 90)); flat([(-80, -30), (0, -40), (81, -30), (82, 2), (0, -10), (-80, 2)], b, 5); solid([(-138, -4), (-110, -14), (0, -18), (110, -14), (140, -6), (96, 16), (0, 12), (-94, 16)], lit3(c, 140))
    elif hat in MORE_HATS: MORE_HATS[hat](g, B, c, b, solid, flat, ball)
    elif hat == 'cap':
        solid([(-104, -4), (-134, -60), (-90, -96), (0, -106), (92, -98), (138, -62), (106, -4)], lit3(c, 135)); flat([(-110, -32), (0, -44), (110, -32), (112, 4), (0, -8), (-112, 4)], b, 6); solid([(-104, 2), (0, -12), (106, 2), (92, 30), (0, 22), (-88, 30)], '#1d1622')
        if star: g.shape([(r * math.sin(i / 10 * math.tau), B - 66 - r * math.cos(i / 10 * math.tau)) for i in range(10) for r in [24 if i % 2 == 0 else 12]], star, 4)
        else: ball(0, -26, 12)
    elif hat == 'engineer':   # a soft striped cap: a dome seen from the front. The stripes run out from the button and bend down over the edge
        ca, sa, wd, up, dn = math.cos(.07), math.sin(.07), 136, 54, 50
        def dome(ph, th):   # ph = round the cap (0 toward us), th = 0 at the button, 1 at the edge
            a = th * math.pi / 2; u = math.sin(a) * math.sin(ph); v = -math.cos(a) + math.sin(a) * math.cos(ph); r = math.hypot(u, v); k = r / (abs(u) ** 2.5 + abs(v) ** 2.5) ** .4 if r > .05 else 1; k = 1 + (min(k, 1.16) - 1) * min(1, r) ** 2; u *= wd * k; v *= (up if v < 0 else dn) * k
            return 2 + u * ca - v * sa, B - 62 + u * sa + v * ca
        q9 = math.pi / 2; crown = [dome(math.radians(a), 1) for a in range(-90, 91, 5)] + [dome(q9, 1 - i / 14) for i in range(1, 14)] + [dome(-q9, i / 14) for i in range(14)]
        g.line(q2((-118, B - 30), (0, B + 2), (120, B - 24)), 20, INK); solid([(-106, -14), (0, -14), (108, -10), (104, 14), (0, 10), (-94, 12)], lit3(c, 120)); [g.line(q2((-98 + y, B + y - 6), (0, B + y - 3), (100, B + y - 3)), 2, '#c4d4ee') for y in (0, 6, 12)]
        g.shape(crown, INK, 9); g.soft([crown], lambda x, y: mix(sh(c, -.12), sh(c, .16), step_(20, 130, x)), 40, 30); n = 17
        for i in range(-1, n + 1):
            a = -q9 + (i + .5) / n * math.pi; w = math.pi / n * .195; T_ = [.03, .15, .3, .45, .6, .74, .86, 1.0]
            if abs(a) < q9 + .03: g.region([crown, [dome(a - w * min(1, .35 + t), t) for t in T_] + [dome(a + w * min(1, .35 + t), t) for t in T_[::-1]]], lambda x, y: mix('#f4f8fb', '#cfe0f2', step_(30, 140, x)), 30)
        g.line(crown, 5.5, closed=True); x, y = dome(0, 0); g.fill(el(x, y, 11, 10, 16), INK); g.fill(el(x, y, 7.5, 7, 16), '#f6f4f2')
    elif hat == 'crown':
        q = [(-92, B + 6), (-104, B - 74), (-62, B - 42), (-44, B - 104), (-8, B - 50), (22, B - 112), (48, B - 48), (92, B - 82), (96, B + 4), (0, B - 12)]; g.shape(thick(q, 4, 3, 1.03), INK, 6); g.soft([q], lambda x, y: mix(mix('#ffe58c', '#e0a030', step_(-90, 40, x)), '#8a4e18', .75 * step_(20, 120, x)), 40, 26); g.line(q, 5.5, closed=True)
        flat([(-93, -20), (0, -36), (96, -22), (96, 4), (0, -11), (-93, 6)], b, 5); [ball(x, y, 7) for x, y in ((-104, -76), (-44, -108), (22, -116), (92, -86))]; [ball(x, y, 7.5, '#5fd0c0') for x, y in ((-52, -13), (4, -22), (58, -14))]
    elif hat == 'beanie':
        solid([(-112, 2), (-108, -52), (-62, -88), (0, -96), (64, -88), (110, -50), (112, 0)], lit3(c, 118)); [g.line(q2((x * 1.02, B - 8), (x * .86, B - 58), (x * .32, B - 93)), 2.2, sh(c, -.5)) for x in (-78, -44, -8, 30, 66, 92)]; flat([(-117, -24), (0, -36), (117, -26), (116, 10), (0, 0), (-116, 12)], sh(c, .12), 5)
    elif hat == 'chef':
        solid([(-78, 0), (-84, -60), (-124, -92), (-104, -142), (-52, -136), (0, -164), (52, -138), (108, -142), (122, -92), (84, -60), (80, 0)], lambda x, y: mix('#ffffff', '#b3a6d4', .62 * step_(-10, 120, x + (y - B + 60) * .3))); flat([(-82, -34), (0, -44), (82, -34), (82, 4), (0, -8), (-82, 4)], '#fbf9ff', 5); [g.line([(x, B - 54), (x * 1.05, B - 84)], 2, '#a79fc0') for x in (-50, -24, 4, 32, 56)]
    elif hat == 'wide':
        solid([(-84, 4), (-88, -52), (-66, -104), (-22, -96), (10, -112), (62, -100), (84, -50), (86, 4)], down(c, B - 110, B)); flat([(-88, -26), (0, -38), (88, -26), (88, 2), (0, -10), (-88, 2)], b, 5); solid([(-176, 8), (-120, -10), (0, -18), (96, -14), (150, -70), (172, -96), (164, -30), (128, 18), (60, 18), (0, 14), (-90, 22), (-150, 26)], lit3(c, 170)); ball(126, -30, 10)
def draw_robe(g, who, W, b, floor, coat, sd, lt, ink):   # a long skirt down to the floor, with a hem band
    tr = who.get('trim', '#e0a83c'); q = sm([(-W * .92, b - 84), (W * .92, b - 84), (W * 1.04, (b + floor) / 2), (W * 1.24, floor - 8), (W * .6, floor + 3), (-W * .6, floor + 3), (-W * 1.22, floor - 6), (-W * 1.04, (b + floor) / 2)])
    def cloth(x, y): u = x / (W * 1.2); c = over(coat, lt, .28 * step_(.40, 0, abs(u + .45))); c = over(c, sd, .62 * step_(.05, 1.0, u)); k = (x / W * 2.1 + .3) % 1; return over(c, sd, .22 * step_(.45, 1, k) * step_(b, floor, y))
    g.shape(thick(q, 5, 4, 1.03), INK, 5); g.soft([q], cloth, 34, 34)
    band = q2((-W * 1.4, floor - 34), (0, floor - 18), (W * 1.4, floor - 36)) + q2((W * 1.4, floor - 16), (0, floor), (-W * 1.4, floor - 14)); g.soft([q, band], lambda x, y: over(tr, '#2a1230', .5 * step_(-W * .2, W * 1.2, x)), 14, 20)
    for x in (-.42, .10, .52): g.line(q2((W * x, b + 20), (W * (x + .05), (b + floor) / 2), (W * x * 1.25, floor - 36)), 2, over(coat, ink, .6), clip=q)
    g.line(q, 5.5, closed=True)
def wrap(u, turn):   # his front, wound round a barrel that is turned: u = -1..1 across him. The strip that comes round from behind is stretched out of the edge, so belts and hems carry on round his side
    if not turn or abs(u) >= 1: return u
    if turn < 0: return -wrap(-u, -turn)
    at = lambda v: math.sin(min(math.pi / 2, math.asin(v) + turn))
    return at(u) if u > -.97 else -1 + (u + 1) / .03 * (at(-.97) + 1)
def draw_body(pen, who, w, hip, top, skew, look, turn=0):   # the clothes: a light side, a dark side, folds, a hem, and the shade of the head
    HS[0] = 1; a = -217 * (top - hip) / .549; g = Draw(pen, lambda x, y: skew(x * U, hip - y * U)); k = w / .178; W0, W1 = 72 * k, 86 * k; b, m = 12, (a + 12) / 2; coat, pr = who.get('shirt', '#2fa58e'), who.get('print'); bare = who.get('undies')
    q = sm([(-W0 * .55, a), (W0 * .55, a), (W0 * .98, a + 44), (W1 * 1.03, m + 16), (W1 * .99, b - 40), (W1 * .60, b), (-W1 * .60, b), (-W1 * .99, b - 40), (-W1 * 1.03, m + 16), (-W0 * .98, a + 44)]); mid = (a + b) / 2; W = W1; lt = sh(coat, .62); sd = '#' + ''.join('%02x' % round(v * .38 + z) for v, z in zip(rgb_(coat), (14, 4, 26))); ink = sh(coat, -.55)
    g.shape(thick(q, 3, 3.5, 1.026), INK, 6)
    if pr == 'robe': draw_robe(g, who, W, b, hip / U - 6, coat, sd, lt, ink)
    far = lambda x: .30 * min(1, max(0, (x / W - .35) / .65)) + .08 * max(0, -x / W - .6)
    paint = lambda col, k_: (lambda x, y: over(over(coat, col, k_) if k_ else coat, '#180a2c', far(x))); g.region([q], paint(coat, 0), 30)
    left = [(-W * 1.2, a - 20), (-W * .42, a - 20)] + q2((-W * .42, a - 20), (-W * .52, a + 90), (-W * .36, b + 30))[1:] + [(-W * 1.2, b + 30)]; soft = [(-W * .22, a - 20)] + q2((-W * .22, a - 20), (-W * .34, a + 90), (-W * .18, b + 30))[1:] + q2((-W * .36, b + 30), (-W * .52, a + 90), (-W * .42, a - 20))
    dark = [(W * 1.3, a - 20), (W * .40, a - 20)] + q2((W * .40, a - 20), (W * .02, a + 80), (W * .16, a + 150))[1:] + q2((W * .16, a + 150), (W * .24, b - 30), (W * .62, b + 30))[1:] + [(W * 1.3, b + 30)]; edge = [(W * 1.3, a + 40), (W * .80, a + 40)] + q2((W * .80, a + 40), (W * .62, a + 130), (W * .84, b + 30))[1:] + [(W * 1.3, b + 30)]
    lit = lambda v: -.70 + .05 * math.sin(v * 9 + .6) + .16 * max(0, v - .75); shd = lambda v: .47 + .07 * math.sin(v * 7 + .8) - 1.2 * max(0, v - .72)
    def cloth(x, y, side=None):   # two painted planes with crisp edges: a light one, a dark one, the plain colour between
        u = x / W; v = (y - a) / (b - a); c = over(coat, lt, .34 * (side == -1 if side is not None else step_(lit(v) + .012, lit(v) - .012, u))); c = over(c, sd, .34 * (side == 1 if side is not None else step_(shd(v) - .012, shd(v) + .012, u))); return over(c, '#18082c', .34 * step_(.45, 1.1, u) + .12 * step_(-.75, -1.1, u))
    g.soft([q], lambda x, y: cloth(x, y, 0), 44, 24); V = [i / 40 for i in range(-3, 44)]
    for d, e in ((-1, lit), (1, shd)): g.soft([q, [(W * e(v), a + (b - a) * v) for v in V] + [(d * W * 1.4, b + 40), (d * W * 1.4, a - 40)]], lambda x, y, d=d: cloth(x, y, d), 60, 8)
    flat = g
    def round_him(x, y):   # everything from here on is on his clothes, so it goes round him when he turns
        r = rows_(q, min(b - 1, max(a + 1, y)))
        if turn and len(r) > 1: m_, h_ = (r[0] + r[-1]) / 2, (r[-1] - r[0]) / 2; x = m_ + h_ * wrap((x - m_) / h_, turn)
        return skew(x * U, hip - y * U)
    if turn: g = Draw(pen, round_him)
    line = lambda p, wd, c: g.line(q2(*p) if len(p) == 3 else p, wd, c); belt = pr in ('buttons', 'police')
    if not bare:
        g.taper((-W * .80, b - 84), (-W * .1, b - 52), (W * .74, b - 78), 1.5, over(coat, ink, .55), .5); g.taper((W * .72, a + 66), (W * .5, a + 76), (W * .36, a + 104), 1.6, over(coat, ink, .7), .5)
    if not bare and not belt:
        g.region([q, [(-W * 1.2, b - 30)] + q2((-W * 1.2, b - 30), (0, b - 18), (W * 1.2, b - 38))[1:] + [(W * 1.2, b + 30), (-W * 1.2, b + 30)]], lambda x, y: over(cloth(x, y), sd, .10), 14); line([(-W * .99, b - 29), (0, b - 18), (W * .99, b - 35)], 2, over(coat, ink, .75)); [line([(W * x, b - 31), (W * x + 2, b - 19)], 1.6, over(coat, ink, .7)) for x in (-.72, -.60, -.05, .07, .55)]
    if pr == 'arrows' and not bare:
        for x, y, r, z in ((-40, 58, -.16, 1), (34, 50, .12, .92), (-4, 118, .05, 1.08), (56, 136, .2, .95), (-54, 150, -.12, .96), (14, 192, -.06, 1)):
            if y < b - a - 14:
                g.push(x * k, a + y, r, z, z); c = who.get('trim', '#33203a')
                for p0, p1 in (((1, -20), (-1, 24)), ((1, -21), (-17, -2)), ((1, -21), (18, 1))): g.taper(p0, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 + .1), p1, 3.4, c, 1.2)
                g.pop()
    if not bare:
        pass
    else:
        for s in (-1, 1): line([(s * 12, a + 66), (s * 30, a + 76), (s * 48, a + 62)], 4.5, '#8b7280')
        for x, y in ((-7, 44), (2, 50), (10, 43)): line([(x, a + y), (x + 3, a + y + 12)], 3.5, '#5a3018')
        g.fill(el(2, a + 140, 5, 7, 12), '#8b7280')
    if pr == 'suit' and not bare:
        g.shape(sm([(-34, a - 6), (34, a - 6), (2, a + 112)]), '#fbf8f4', 4); t = who.get('trim', '#ffd04a'); g.shape(sm([(-9, a + 6), (9, a + 6), (6, a + 22), (17, a + 104), (1, a + 124), (-14, a + 104), (-6, a + 22)]), t, 4); [line([(-8, a + 48 + i * 24), (10, a + 38 + i * 24)], 5, sh(t, .45)) for i in range(3)]
        for s in (-1, 1): g.shape(sm([(s * 32, a - 8), (s * 58, a + 30), (s * 46, a + 42), (s * 54, a + 56), (s * 3, a + 122)]), over(coat, sd if s > 0 else lt, .22), 2.4)
        line([(2, a + 122), (5, b - 6)], 2.4, ink); [g.shape(el(-13, a + y, 5, 5, 12), INK, 0) for y in (146, 178)]
    g.soft([q, el(look[0] * 8 + 8, a - 10, W * 1.0, 58, 40)], lambda x, y: over('#fbf8f4' if pr == 'suit' and abs(x) < 26 else cloth(x, y), '#2a1550', .46 * step_(a + 56, a + 18, y)), 14, 20) if pr != 'suit' else None
    if pr == 'robe':
        t_ = who.get('trim', '#e0a83c')
        for s_ in (1, -1): z = [(s_ * 40, a - 8), (s_ * 62, a + 4), (-s_ * 6, a + 104), (-s_ * 26, a + 88)]; g.soft([q, z], lambda x, y: over(t_, '#3a1230', .35 * step_(-10, 60, x)), 20, 8); g.line(z, 2.4, ink, closed=True, clip=q)
        z = q2((-W * 1.2, b - 66), (0, b - 50), (W * 1.2, b - 70)) + q2((W * 1.2, b - 40), (0, b - 20), (-W * 1.2, b - 36)); g.region([q, [(-900, b - 40), (900, b - 40), (900, b + 40), (-900, b + 40)]], over(coat, sd, .25), 12); g.soft([q, z], lambda x, y: over(t_, '#2a1230', .5 * step_(-W * .3, W, x)), 12, 20); g.line(z, 2.4, ink, closed=True, clip=q)
    if pr == 'jacket':   # an open jacket over a striped jumper
        in_c = who.get('trim', '#4b3a62'); z = q2((-W * .30, a - 6), (-W * .42, m), (-W * .26, b + 20)) + q2((W * .30, b + 20), (W * .38, m), (W * .24, a - 6)); g.soft([q, z], lambda x, y: over(over(in_c, '#ffffff', .10 if (x + 400) % 17 < 3 else 0), '#140a20', .40 * step_(-10, W * .4, x)), 40, 40); g.line(z, 3.2, closed=True, clip=q); [g.shape(el(-W * .50, a + y, 6, 6, 14), sh(coat, -.45), 2) for y in (96, 142)]
    if pr == 'overalls' and not bare:   # work overalls: two straps, a bib with a pocket, stitches, brass buckles and a button. trim = their colour
        o = who.get('trim', '#4c5f86'); od, ol, st = sh(o, -.55), sh(o, .30), '#efe3d2'; t0 = a + 92
        paint_o = lambda x, y: (lambda u, v: over(over(over(o, ol, .55 * step_(lit(v) + .012, lit(v) - .012, u)), od, .42 * step_(shd(v) - .012, shd(v) + .012, u)), od, .30 * step_(.5, 1.1, u)))(x / W, (y - a) / (b - a))
        z = [(-W * .50, t0)] + q2((-W * .50, t0), (0, t0 + 9), (W * .54, t0 - 1))[1:] + q2((W * .54, t0 - 1), (W * .64, t0 + 48), (W * 1.2, t0 + 58))[1:] + [(W * 1.2, b + 30), (-W * 1.2, b + 30), (-W * 1.2, t0 + 58)] + q2((-W * 1.2, t0 + 58), (-W * .62, t0 + 48), (-W * .50, t0))[1:]
        for p0, p1, p2 in (((-W * .66, a - 2), (-W * .52, a + 46), (-W * .40, t0 + 16)), ((W * .62, a - 2), (W * .54, a + 46), (W * .44, t0 + 14))):
            c_ = q2(p0, p1, p2); g.line(c_, 25, INK, clip=q); g.line(c_, 18, over(o, od, .45 if p0[0] > 0 else .08), clip=q); g.line([(x - 5, y) for x, y in c_], 1.6, over(o, '#ffffff', .30), clip=q)
        g.region([q, z], INK, 40); g.soft([q, thick(z, 0, 3.4, 1.0)], paint_o, 44, 44); g.line(z, 4.4, INK, closed=True, clip=q)
        def stitch(p, n):   # a dashed line along a curve
            for i in range(0, len(p) - 1, 2): g.line(p[i:i + 2], 2, st, clip=q)
        stitch(q2((-W * .46, t0 + 10), (0, t0 + 18), (W * .50, t0 + 9), 26), 26); stitch(q2((-W * .53, t0 + 14), (-W * .66, t0 + 56), (-W * 1.0, t0 + 66), 22), 22); stitch(q2((W * .58, t0 + 13), (W * .69, t0 + 56), (W * 1.0, t0 + 66), 22), 22)
        z = sm([(-W * .24, t0 + 34), (W * .28, t0 + 34), (W * .27, t0 + 74), (W * .02, t0 + 84), (-W * .23, t0 + 74)], 2); g.shape(z, INK, 3); g.soft([z], lambda x, y: over(paint_o(x, y), '#ffffff', .16 * step_(t0 + 84, t0 + 34, y)), 14, 14); g.line([(-W * .22, t0 + 44), (W * .26, t0 + 44)], 2, od)
        for x in (-W * .40, W * .44):
            z = sm([(x - 11, t0 - 5), (x + 11, t0 - 5), (x + 11, t0 + 14), (x - 11, t0 + 14)], 3); g.shape(z, INK, 5); g.fill(z, '#e2b53c'); g.line([(x - 7, t0 - 3), (x + 6, t0 - 3)], 2, '#fbe28c'); g.fill(sm([(x - 5, t0 + 1), (x + 5, t0 + 1), (x + 5, t0 + 9), (x - 5, t0 + 9)], 3), od)
    if pr in MORE_PRINTS and not bare: MORE_PRINTS[pr](g, q, W, a, b, who, coat, cloth)
    if who.get('scarf') and not bare:   # a folded neckerchief: folds, dots and a light edge
        t = who['scarf']; z = sm([(-46, a + 6), (4, a + 20), (52, a + 4), (40, a + 58), (10, a + 112), (-20, a + 62)], 4); g.shape(z, INK, 6); g.soft([z], lambda x, y: mix(t, sh(t, -.42), step_(-6, 44, x)), 18, 18)
        for p in (((-26, a + 14), (-10, a + 52), (4, a + 98)), ((6, a + 22), (12, a + 58), (11, a + 100)), ((34, a + 14), (26, a + 54), (15, a + 98))): g.line(q2(*p), 2.6, sh(t, -.5), clip=z)
        for x, y in ((-24, 32), (-3, 42), (20, 36), (36, 26), (-10, 64), (18, 62), (6, 86)): g.region([z, el(x, a + y, 3.4, 3.1, 10)], '#fbf4ea', 8)
        g.line(q2((-40, a + 18), (-20, a + 66), (6, a + 104)), 3.2, over(t, '#ffffff', .6), clip=z); g.line(z, 4, closed=True)
    if pr == 'number':   # prison shirt: button line, pocket tag
        g.line(q2((W * .10, a + 34), (W * .13, m), (W * .06, b - 26)), 1.8, over(coat, ink, .7)); [g.shape(el(W * (.12 if y < 150 else .10), a + y, 4.5, 4.5, 12), '#f2efe6', 1.6) for y in (64, 104, 144)]
        z = [(-W * .72, a + 74), (-W * .10, a + 78), (-W * .10, a + 102), (-W * .72, a + 98)]; g.shape(z, '#f6f3ea', 2.2); [g.line([(-W * (.62 - i * .13), a + 82 + i * .8), (-W * (.62 - i * .13), a + 93 + i * .8)], 3, '#2a1c2c') for i in range(4)]
    if pr == 'buttons':
        z = q2((-W * 1.2, b - 56), (0, b - 40), (W * 1.2, b - 60)) + q2((W * 1.2, b - 34), (0, b - 14), (-W * 1.2, b - 30)); g.soft([q, z], lambda x, y: mix('#3a2c34', '#140c18', step_(-W, W, x)), 14, 16); z = sm([(-17, b - 52), (15, b - 52), (15, b - 19), (-17, b - 19)], 3); g.shape(z, '#e8bb52', 3.5); g.shape(sm([(-8, b - 44), (6, b - 44), (6, b - 27), (-8, b - 27)], 3), '#2a1c24', 2)
    if who.get('chain'):
        P_ = q2((-W * .52, a + 16), (-2, a + 178), (W * .56, a + 16), 15)
        for i, (x, y) in enumerate(P_): z = el(x, y, 7.5, 6, 12); g.shape(z, INK, 5); g.fill(z, '#efc04c' if i % 2 else '#c98f2c'); g.fill(el(x - 2, y - 2, 2.4, 2, 8), '#fff0b8')
        x, y = P_[7]; g.shape(el(x, y + 20, 19, 19, 24), INK, 6); g.soft([el(x, y + 20, 18, 18, 24)], lambda u, v: mix('#ffe08a', '#b87a22', step_(-22, 26, (u - x) + (v - y - 20))), 12, 8); g.line(el(x, y + 20, 11, 11, 18), 2.2, '#8a5a1c', closed=True)
    if abs(turn) > .3 and not bare and pr != 'robe':   # his side: a shade darker than his front, with the seam where the two meet
        d_ = 1 if turn > 0 else -1; k_ = min(1, (abs(turn) - .3) / .3); s_ = -d_ * math.cos(turn); seam = [(s_ * (r[-1] - r[0]) / 2 + (r[0] + r[-1]) / 2, y) for y in [a + 12 + (b - a - 18) * i / 20 for i in range(21)] for r in [rows_(q, y)] if len(r) > 1]
        side = seam + [(-d_ * W * 1.3, b + 30), (-d_ * W * 1.3, a - 20)]; n0 = len(pen.c); flat.region([q, side], '#180a2c', 30); pen.c[n0:] = [(*c_[:3], .30 * k_) for c_ in pen.c[n0:]]; flat.line(seam, 2.4, sh(coat, -.6), clip=q)
    flat.line(q, 7, closed=True, clip=[(-900, -900), (900, -900), (900, b - 52), (-900, b - 52)] if pr == 'robe' else None)
def draw_shorts(pen, who, w, hip, skew, sway):
    HS[0] = 1; g = Draw(pen, lambda x, y: skew(x * U, hip - y * U)); k = w / .178; s = sway; q = sm([(-82 * k, -46), (0, -38), (82 * k, -46), (92 * k + s, 6), (90 * k + s, 54), (50 * k + s, 60), (12 * k + s, 52), (s * .6, 22), (-12 * k + s, 52), (-50 * k + s, 60), (-90 * k + s, 54), (-92 * k + s, 6)])
    g.shape([(x * 1.02 + 3, y * 1.02 + 3) for x, y in q], INK, 7); g.region([q], '#fffdf5', 50); g.region([q, [(30 * k, -60), (200, -60), (200, 90), (30 * k, 90)]], '#dcd8d8', 40)
    for x, y in ((-62, -14), (-24, -6), (18, -18), (58, -4), (-46, 28), (36, 26), (-74, 46), (72, 40), (-8, 18)): g.region([q, el(x * k + s * .5, y, 9.5, 9.5, 18)], who['undies'], 10)
    g.line(q, 8, closed=True); g.line(q2((-80 * k, -36), (0, -28), (80 * k, -36)), 5)
