"""The realistic look: finished parts made of photographed stone, wood, rock and tiles. Runs inside scene.py, so everything there works here too.
Put places together from these. x = left and right, y = away from the camera, z = up, metres. Every part stands on z."""
import bmesh
from mathutils import noise, Matrix
PHOTOS = os.path.join(os.path.dirname(HERE), 'materials')
MEAN = dict(stone=(.276, .226, .157), rock=(.232, .145, .084), wood=(.123, .091, .064), roof=(.255, .186, .13), cobble=(.365, .318, .272), dirt=(.078, .048, .027), paint=(.276, .226, .157), cloth=(.276, .226, .157))
#          metres one photo covers, how deep the relief is, how much of the photo's own colour stays, roughness
FEEL = dict(stone=(2.6, .5, .35, .85), rock=(1.5, 1., .25, .85), wood=(1.5, .5, .55, .7), roof=(1.7, 1., .8, .85), cobble=(2.4, 1., .8, .8), dirt=(2., .9, .6, .95), paint=(3.2, .22, .1, .8), cloth=(.9, .12, .05, .9))
def photo(kind):   # a material whose colour comes from the 'tint' of each part, times the photo
    k = ('photo', kind)
    if k in MATS: return MATS[k]
    m = MATS[k] = bpy.data.materials.new(kind); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    tint = t.nodes.new('ShaderNodeVertexColor'); tint.layer_name = 'tint'
    if kind in ('plain', 'metal', 'leaf'): t.links.new(tint.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = dict(plain=.75, metal=.42, leaf=.62)[kind]; b.inputs['Metallic'].default_value = .55 if kind == 'metal' else 0; b.inputs['Specular IOR Level'].default_value = .3; return m
    size, deep, own, rough = FEEL[kind]
    if kind in ('wood', 'roof'): at = t.nodes.new('ShaderNodeUVMap'); at.uv_map = 'uv'; at = at.outputs[0]
    else: g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeVectorMath'); s.operation = 'SCALE'; s.inputs[3].default_value = 1 / size; t.links.new(g.outputs['Position'], s.inputs[0]); at = s.outputs[0]
    pics = []
    for part, space in (('c', 'sRGB'), ('h', 'Non-Color')):
        i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.join(PHOTOS, f'{"stone" if kind in ("paint", "cloth") else kind}_{part}.jpg'), check_existing=True); i.image.colorspace_settings.name = space; t.links.new(at, i.inputs[0]); pics.append(i)
        if kind not in ('wood', 'roof'): i.projection = 'BOX'; i.projection_blend = .25
    norm = t.nodes.new('ShaderNodeVectorMath'); norm.operation = 'DIVIDE'; norm.inputs[1].default_value = MEAN[kind]; t.links.new(pics[0].outputs[0], norm.inputs[0]); grey = t.nodes.new('ShaderNodeRGBToBW'); t.links.new(norm.outputs[0], grey.inputs[0])
    mx = t.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[0].default_value = own; t.links.new(grey.outputs[0], mx.inputs[6]); t.links.new(norm.outputs[0], mx.inputs[7])
    mu = t.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; ca = t.nodes.new('ShaderNodeMix'); ca.data_type = 'RGBA'; ca.inputs[0].default_value = dict(paint=.3, cloth=.12, stone=.8).get(kind, 1); ca.inputs[6].default_value = (1, 1, 1, 1); t.links.new(mx.outputs[2], ca.inputs[7]); t.links.new(ca.outputs[2], mu.inputs[6]); t.links.new(tint.outputs[0], mu.inputs[7]); t.links.new(mu.outputs[2], b.inputs['Base Color'])
    bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = deep; bp.inputs['Distance'].default_value = .03; t.links.new(pics[1].outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25; return m
class Parts:   # collects many small pieces into one object, which keeps Blender quick
    def __init__(s, kind): s.kind, s.v, s.f, s.t, s.u = kind, [], [], [], []
    def add(s, v, f, col, uv=None, k=1.): n = len(s.v); s.v += v; s.f += [tuple(i + n for i in q) for q in f]; c = rgb(col) if isinstance(col, str) else col; s.t += [(c[0] * k, c[1] * k, c[2] * k, 1)] * len(v); s.u += uv or [(0, 0)] * len(v); return s
    def done(s, smooth=False):
        me = bpy.data.meshes.new(s.kind); me.from_pydata(s.v, [], s.f); me.materials.append(photo(s.kind)); a = me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', [q for c in s.t for q in c]); l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', [q for lp in me.loops for q in s.u[lp.vertex_index]])
        if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(s.kind, me); sc.collection.objects.link(o); return o
    def slab(s, x, y, z, w, d, h, col, bev=.02, turn=0, lean=0, k=1., grain=None):   # one block with soft edges; grain = 0, 1 or 2: the way the wood runs
        H = (w / 2, d / 2, h / 2); bev = min(bev, min(H) * .7); v, idx = [], {}
        for a in range(3):
            for c in range(8):
                g = [1 if c >> i & 1 else -1 for i in range(3)]; idx[a, c] = len(v); v.append(tuple(g[i] * (H[i] - (0 if i == a else bev)) for i in range(3)))
        f = []
        for a in range(3):
            i, j = [q for q in range(3) if q != a]
            for sd in (0, 1): f.append([idx[a, sd << a | p << i | q << j] for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))])
            for p in (0, 1):
                for q in (0, 1): c0 = p << i | q << j; f.append([idx[i, c0], idx[i, c0 | 1 << a], idx[j, c0 | 1 << a], idx[j, c0]])
        f += [[idx[0, c], idx[1, c], idx[2, c]] for c in range(8)]; out = []
        for q in f:
            P = [Vector(v[i]) for i in q]; n = (P[1] - P[0]).cross(P[2] - P[0]); out.append(tuple(q if n.dot(sum(P, Vector())) > 0 else q[::-1]))
        g = grain if grain is not None else max(range(3), key=lambda i: H[i]); o = [i for i in range(3) if i != g]; pl = R.randrange(7); off = R.random(); wide = max(H[o[0]], H[o[1]], .01) * 2
        uv = [((pl + .08 + .84 * min(1, max(0, (p[o[0]] + H[o[0]] if H[o[0]] >= H[o[1]] else p[o[1]] + H[o[1]]) / wide))) / 7, p[g] / 1.5 + off) for p in v]
        M = Matrix.Translation((x, y, z + h / 2)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(lean, 4, 'Y'); return s.add([tuple(M @ Vector(p)) for p in v], out, col, uv, k)
vary = lambda a=.1: 1 + R.uniform(-a, a)

# ---------- parts
def stone_wall(x0, x1, y, high, col='#b4c6d2', band=None, band_col='#5f8cb0', thick=.5, block=(1.05, .55), coping=True, gaps=()):   # gaps: (x0, x1, z0, z1) left open for windows and doors
    p = Parts('stone'); w, h = block; rows = max(1, round(high / h)); h = high / rows; band = band if band is not None else 0
    for j in range(rows):
        z = j * h; x = x0 - (w / 2 if j % 2 else 0)
        while x < x1 - .01:
            cuts = [(max(x, x0), min(x + w, x1))]
            for a, b, c, d in gaps:
                if z + h > c + .01 and z < d - .01:
                    for l, r in cuts:   # what is left of a block just under or over the opening
                        l, r = max(l, a), min(r, b)
                        for lo, hi in ((z, min(z + h, c)), (max(z, d), z + h)): r - l > .03 and hi - lo > .03 and p.slab((l + r) / 2, y + thick / 2, lo, r - l - .008, thick, hi - lo - .006, band_col if z + h / 2 < band else col, .012, k=vary(.05))
                    cuts = [q for l, r in cuts for q in ((l, min(r, a)), (max(l, b), r)) if q[1] - q[0] > .03]
            for l, r in cuts:
                if r - l > .03: p.slab((l + r) / 2, y + thick / 2 + R.uniform(-.006, .006), z, r - l - .008, thick, h - .008, band_col if z + h / 2 < band else col, .014, k=vary(.07))
            x += w
    p.done(); Parts('stone').slab((x0 + x1) / 2, y + thick / 2 + .02, 0, x1 - x0, thick - .05, high, shade(col, .45)).done() if not gaps else None
    if coping:
        q = Parts('rock'); x = x0
        while x < x1: w_ = min(R.uniform(.42, .62), x1 - x); w_ > .08 and q.slab(x + w_ / 2, y + thick / 2, high, w_ - .012, thick + .16, R.uniform(.15, .2), '#d5ccbc', .03, R.uniform(-.03, .03), k=vary(.12)); x += w_
        q.done()
def paving(col='#9b9da1', size=1.2, x0=-6, x1=6, y0=-5, y1=3, moss=True):
    Parts('dirt').slab((x0 + x1) / 2, (y0 + y1) / 2, -.4, x1 - x0, y1 - y0, .37, '#4d4636').done(); p = Parts('stone'); x = x0; g = Parts('leaf')
    while x < x1:
        y = y0
        while y < y1: p.slab(x + size / 2, y + size / 2, -.16 + R.uniform(-.006, .004), size - .022, size - .022, .16, col, .016, k=vary(.08)); y += size
        for i in range(24 if moss else 0): blade(g, x + R.uniform(-.015, .015), R.uniform(y0, y1), 0, R.uniform(.02, .07), '#7fae38') if R.random() < .8 else None
        x += size
    p.done(); moss and g.done()
def cobbles(col='#c9c2b8', x0=-8, x1=8, y0=-6, y1=5): p = Parts('cobble'); p.slab(0, (y0 + y1) / 2, -.2, x1 - x0, y1 - y0, .2, col, .01).done()
def boards(x0, x1, y0, y1, col='#8a5f3e', wide=.24): box((x0 + x1) / 2, (y0 + y1) / 2, -.2, x1 - x0, .1 + y1 - y0, .12, '#1c120d', 0); p = Parts('wood'); x = x0; [p.slab(x0 + wide * (i + .5), (y0 + y1) / 2, -.06, wide - .006, y1 - y0, .06, col, .006, k=vary(.13), grain=1) for i in range(int((x1 - x0) / wide))]; p.done()
def plank_wall(x0, x1, y, high, col='#8a5a3a', wide=.24, upright=True, nails=True):
    p, n = Parts('wood'), Parts('metal'); box((x0 + x1) / 2, y + .13, -.2, x1 - x0, .1, high + .2, '#1c120d', 0)
    for i in range(int(((x1 - x0) if upright else high) / wide)):
        if upright: x = x0 + wide * (i + .5); p.slab(x, y + .04 + R.uniform(-.006, .006), 0, wide - .008, .07, high * (1 + R.uniform(-.004, .004)), col, .008, k=vary(.14), grain=2); q = [(x + a * wide * .3, z) for a in (-1, 1) for z in (.25, high * .5, high - .25)]
        else: z = wide * i; p.slab((x0 + x1) / 2, y + .04 + R.uniform(-.006, .006), z, x1 - x0, .07, wide - .008, col, .008, k=vary(.14), grain=0); q = [(x, z + wide / 2 + a * wide * .28) for a in (-1, 1) for x in (x0 + .12, x1 - .12)]
        nails and [n.slab(a, y, b - .012, .024, .02, .024, '#4a4c52', .006) for a, b in q]
    p.done(); nails and n.done()
def beam(x, y, z, w, d, h, col='#7a5236', turn=0, lean=0): Parts('wood').slab(x, y, z, w, d, h, col, .018, turn, lean).done()
def lathe(kind, x, y, z, profile, col, n=40, uv=1.):   # turned shapes: [(radius, height), ...]
    p = Parts(kind); v = [(x + r * math.cos(i / n * math.tau), y + r * math.sin(i / n * math.tau), z + h) for r, h in profile for i in range(n)]; f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(profile) - 1) for i in range(n)]
    return p.add(v, f, col, [(i / n * uv * 7, h / 1.5) for r, h in profile for i in range(n)]).done(True)
def real_barrel(x=0, y=0, h=.9, r=.32, col='#b0703a'):
    p = Parts('wood'); n = 18; rings = 9; bulge = lambda u: r * (.84 + .16 * math.sin(math.pi * u))
    for i in range(n):
        v, uv = [], []; pl = R.randrange(7); off = R.random(); k = vary(.13)
        for j in range(rings):
            u = j / (rings - 1); q = bulge(u)
            for e, dr in ((.0, -.014), (.09, 0), (.5, .004), (.91, 0), (1., -.014)): a = (i + e) / n * math.tau; v.append((x + (q + dr) * math.cos(a), y + (q + dr) * math.sin(a), u * h)); uv.append(((pl + .1 + .8 * e) / 7, u * h / 1.5 + off))
        p.add(v, [(j * 5 + e, j * 5 + e + 1, j * 5 + e + 6, j * 5 + e + 5) for j in range(rings - 1) for e in range(4)], col, uv, k)
    m = 28; p.add([(x + r * .82 * math.cos(i / m * math.tau), y + r * .82 * math.sin(i / m * math.tau), h - .035) for i in range(m)], [tuple(range(m))], shade(col, .75), [(.5 + .35 * math.cos(i / m * math.tau), .5 + .35 * math.sin(i / m * math.tau)) for i in range(m)]); p.done()
    for u in (.1, .3, .7, .9): a, b = bulge(u - .03), bulge(u + .03); lathe('metal', x, y, (u - .03) * h, [(a - .01, 0), (a + .01, 0), (b + .01, .06 * h), (b - .01, .06 * h)], '#4b4d55', 44)
def real_crate(x=0, y=0, s=.6, col='#a5703f', turn=0, z=0):
    p = Parts('wood'); c, q = math.cos(turn), math.sin(turn); at = lambda a, b: (x + a * c - b * q, y + a * q + b * c); n = 4; w = s / n
    for sd in (-1, 1):
        for i in range(n): X, Y = at(0, sd * s / 2); p.slab(X, Y, z + i * w, s, .035, w - .006, col, .006, turn, k=vary(.13)); X, Y = at(sd * s / 2, 0); p.slab(X, Y, z + i * w, .035, s, w - .006, col, .006, turn, k=vary(.13))
        for e in (-1, 1): X, Y = at(e * (s / 2 - .04), sd * (s / 2 + .025)); p.slab(X, Y, z, .09, .03, s, col, .006, turn, k=.9)
    for i in range(n): X, Y = at(0, (i - (n - 1) / 2) * w); p.slab(X, Y, z + s - .01, s + .04, w - .006, .035, col, .006, turn, k=vary(.13))
    p.done()
def plank_pile(x=0, y=0, n=6, long=1.6, col='#a5703f'): p = Parts('wood'); [p.slab(x + R.uniform(-.06, .06), y + R.uniform(-.05, .05), i * .062, long * vary(.08), .24, .055, col, .007, R.uniform(-.09, .09), k=vary(.15)) for i in range(n)]; p.done()
def rock(x=0, y=0, r=.35, col='#b3aca3', z=0, squash=.78, parts=None):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4 if r > .12 else 2, radius=1); s = Vector((R.uniform(0, 99), R.uniform(0, 99), 0)); v = []
    for q in bm.verts: c = q.co.normalized(); d = 1 + .34 * noise.noise(c * 1.3 + s) + .16 * noise.noise(c * 3 + s) + .05 * noise.noise(c * 8 + s); d = min(d, 1.08); v.append((x + c.x * r * d, y + c.y * r * d * .9, z + r * squash * .72 + c.z * r * d * squash))
    p = parts or Parts('rock'); p.add(v, [tuple(w.index for w in f.verts) for f in bm.faces], col, k=vary(.12)); bm.free(); return p if parts else p.done(r > .12)
def rubble(x=0, y=0, n=14, wide=.9): p = Parts('rock'); [rock(x + R.gauss(0, wide / 2.4), y + R.gauss(0, wide / 4), R.uniform(.03, .11), parts=p) for i in range(n)]; p.done()
def rock_pile(x=0, y=0, high=1., wide=1.2):
    p = Parts('rock')
    for i in range(int(60 * wide * high)): u = R.random(); z = high * (1 - math.sqrt(u)); q = wide * (1 - z / high) ** .8; a = R.random() * math.tau; rock(x + math.cos(a) * q, y + math.sin(a) * q * .7, R.uniform(.13, .26), z=max(0, z - .1), parts=p)
    p.done()
def blade(p, x, y, z, h, col, wide=.012):
    a = R.random() * math.tau; l = R.uniform(.1, .6) * h; c, s = math.cos(a), math.sin(a); w = wide * R.uniform(.7, 1.2); v = []
    for u in (0, .4, .75): q = l * u * u; ww = w * (1 - u * .55); v += [(x + c * q - s * ww, y + s * q + c * ww, z + h * u), (x + c * q + s * ww, y + s * q - c * ww, z + h * u)]
    p.add(v + [(x + c * l, y + s * l, z + h)], [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 6)], col, k=vary(.28))
def weeds(x0, x1, y0, y1, n=20, high=.22, col='#83b23a'):
    p = Parts('leaf')
    for i in range(n): x, y = R.uniform(x0, x1), R.uniform(y0, y1); h = high * R.uniform(.5, 1.4); [blade(p, x + R.gauss(0, .035), y + R.gauss(0, .035), 0, h * R.uniform(.5, 1.1), col) for _ in range(16)]
    p.done()
def meadow(x0, x1, y0, y1, n=22000, high=.16, col='#76a838'): p = Parts('leaf'); [blade(p, R.uniform(x0, x1), R.uniform(y0, y1), 0, high * R.uniform(.5, 1.5), col, .02) for i in range(n)]; p.done()
def bough(kind, pts, col, n=16):   # a bent, tapering limb: [(x, y, z, radius), ...]
    p = Parts(kind); rows = []; P = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        for j in range(8): u = j / 8; P.append([(2 * b[q] + (c[q] - a[q]) * u + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * u * u + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * u ** 3) / 2 for q in range(4)])
    P.append(list(pts[-1])); v, uv = [], []; L = 0
    for i, q in enumerate(P):
        t = (Vector(P[min(i + 1, len(P) - 1)][:3]) - Vector(P[max(i - 1, 0)][:3])).normalized(); a = t.cross(Vector((0, 1, 0)) if abs(t.y) < .8 else Vector((1, 0, 0))).normalized(); b = t.cross(a); L += .1
        for k in range(n): g = k / n * math.tau; r = q[3] * (1 + .07 * math.sin(g * 5 + i * .13) + .05 * math.sin(g * 9 - i * .2)); o = Vector(q[:3]) + a * math.cos(g) * r + b * math.sin(g) * r; v.append(tuple(o)); uv.append((k / n * 2, L / 1.5))
    return p.add(v, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(P) - 1) for k in range(n)], col, uv).done(True)
def leaves(x, y, z, r, col='#5fa032', n=1500, squash=.85):   # one leafy clump
    c = rgb(col); core = Parts('leaf'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); s = Vector((R.uniform(0, 99), 3, 1)); bump = lambda q: 1 + .28 * noise.noise(q * 1.7 + s) + .1 * noise.noise(q * 4 + s)
    core.add([(x + q.co.x * r * .93 * bump(q.co), y + q.co.y * r * .93 * bump(q.co), z + q.co.z * r * .93 * squash * bump(q.co)) for q in bm.verts], [tuple(w.index for w in f.verts) for f in bm.faces], col, k=.42); bm.free(); core.done(True); p = Parts('leaf')
    for i in range(n):
        u = R.uniform(-1, 1); g = R.random() * math.tau; q = Vector((math.sqrt(1 - u * u) * math.cos(g), math.sqrt(1 - u * u) * math.sin(g), u)); o = Vector((x, y, z)) + Vector((q.x, q.y, q.z * squash)) * r * bump(q) * R.uniform(.9, 1.12)
        m = (q + Vector((R.gauss(0, .5), R.gauss(0, .5), R.gauss(.25, .5)))).normalized(); a = m.orthogonal().normalized(); a = (Matrix.Rotation(R.random() * 6.28, 3, m) @ a); b = m.cross(a); S_ = r * R.uniform(.05, .095); p.add([tuple(o + a * S_ * i_ + b * S_ * j_) for i_, j_ in ((-1.2, 0), (-.5, .55), (.4, .5), (1.2, 0), (.4, -.5), (-.5, -.55))], [(0, 1, 2, 3), (0, 3, 4, 5)], c, k=R.uniform(.6, 1.45) * (.82 + .25 * q.z))
    p.done()
def real_tree(x=0, y=0, k=1., col='#5fa032', bark='#7b6350', clumps=7, thick=1.):
    top = 2.0 * k; bough('wood', [(x, y, -.05, .2 * k), (x + .05 * k, y, .6 * k, .14 * k), (x - .04 * k, y, 1.3 * k, .115 * k), (x + .03 * k, y, top, .07 * k)], bark)
    for i in range(clumps):
        a = i * 2.4 + x; q = .72 * k * R.uniform(.7, 1.05) * (i > 0); o = (x + math.cos(a) * q, y + math.sin(a) * q * .8, top + (.35 if i == 0 else R.uniform(-.35, .3)) * k); i and bough('wood', [(x, y, 1.15 * k, .06 * k), ((x + o[0]) / 2, (y + o[1]) / 2, (1.2 * k + o[2]) / 2, .045 * k), (*o, .02 * k)], bark, 10); leaves(*o, (.62 if i == 0 else R.uniform(.4, .55)) * k, col, int(1100 * thick))
def wire(x0, x1, y, z, r=.15):   # coiled wire with posts
    cu = bpy.data.curves.new('wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .008; cu.materials.append(mat('#6f767e', rough=.45)); s = cu.splines.new('POLY'); n = int((x1 - x0) * 46); s.points.add(n - 1)
    for i in range(n): a = i * .8; s.points[i].co = (x0 + (x1 - x0) * i / n, y + math.cos(a) * r, z + r + math.sin(a) * r * vary(.05), 1)
    sc.collection.objects.link(bpy.data.objects.new('wire', cu)); p = Parts('metal'); [p.slab(x0 + i * 1.5 + .1, y, z - .05, .04, .04, r * 2 + .2, '#50565e') for i in range(int((x1 - x0) / 1.5) + 1)]; p.done()
def pipe(x, y, z0, z1, r=.05, col='#6b7f90'): lathe('metal', x, y, z0, [(r, 0), (r, z1 - z0)], col, 20); [lathe('metal', x, y, z, [(r + .012, 0), (r + .012, .06)], shade(col, .75), 20) for z in (z0 + .3, z1 - .4)]
def bars(x, y, z, w=.86, h=.84, n=4, lintel='#8a6040', deep=.34):   # barred window in a gap of the same size
    box(x, y + deep, z, w + .1, .05, h, '#15121b', 0); [lathe('metal', x - w / 2 + w * (i + .5) / n, y + .07, z, [(.024, 0), (.024, h)], '#4d515c', 14) for i in range(n)]
    Parts('wood').slab(x, y - .02, z + h, w + .36, .2, .16, lintel, .02).done(); Parts('rock').slab(x, y - .02, z - .1, w + .24, .22, .1, '#d5ccbc', .02).done()
def real_door(x, y, w=1., h=2.05, col='#8f5f3b', open_=False, swing_=1.9):
    f = Parts('wood'); [f.slab(x + sd * (w / 2 + .07), y, 0, .14, .22, h, '#6f4a32', .015) for sd in (-1, 1)]; f.slab(x, y, h, w + .42, .24, .16, '#6f4a32', .015); f.done(); p, m = Parts('wood'), Parts('metal'); n = 5; a = -swing_ if open_ else 0; hx = x - w / 2; at = lambda u, v: (hx + u * math.cos(a) - v * math.sin(a), y - .02 + u * math.sin(a) + v * math.cos(a))
    for i in range(n): X, Y = at(w * (i + .5) / n, 0); p.slab(X, Y, .02, w / n - .006, .06, h - .03, col, .007, a, k=vary(.12), grain=2)
    for z in (.3, h - .4): X, Y = at(w * .46, -.036); m.slab(X, Y, z, w * .9, .014, .08, '#3f434b', .004, a); [m.slab(*at(w * (i + .5) / n, -.05), z + .03, .024, .02, .024, '#6a6e78', .006, a) for i in range(n)]
    p.done(); m.done(); X, Y = at(w * .86, -.09); ball(X, Y, h * .47, .035, '#c9a24a', line=0)
def tiles(x0, x1, y0, z0, y1, z1, col='#b86a48'):   # a sloping roof side, from its low edge to its ridge
    L = math.hypot(y1 - y0, z1 - z0); p = Parts('roof'); p.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1), (x0, y0, z0 - .08), (x1, y0, z0 - .08)], [(0, 1, 2, 3), (4, 5, 1, 0)], col, [(x0 / 1.7, 0), (x1 / 1.7, 0), (x1 / 1.7, L / 1.7), (x0 / 1.7, L / 1.7), (x0 / 1.7, -.05), (x1 / 1.7, -.05)]).done()
def real_sign(x, y, z, words, size=.2, back='#f0e2ae', ink_='#a5262a', post=True):
    lines = words.split('/'); w = max(map(len, lines)) * size * .68 + .22; h = len(lines) * size * 1.05 + .18; p = Parts('wood'); p.slab(x, y, z, w, .05, h, '#7b3a30', .01); p.done(); q = Parts('stone'); q.slab(x, y - .012, z + .035, w - .07, .05, h - .07, back, .006).done()
    if post: g = Parts('wood'); [g.slab(x + a * w * .36, y + .05, 0, .06, .06, z + h * .7, '#6f4a32', .008) for a in (-1, 1)]; g.done()
    cu = bpy.data.curves.new('words', 'FONT'); cu.body = '\n'.join(lines); cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_line = .85; cu.offset = size * .03; cu.materials.append(mat(ink_)); o = bpy.data.objects.new('words', cu); o.location = (x, y - .041, z + h / 2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o)

INSIDE = S.get('inside', S['place'] in ('cell', 'office', 'cellar'))
# ---------- sky with real clouds, and the light
def real_sky(kind):
    top, low, cloud_c, shadow, power, sun, energy, amount = {'day': ('#1f63c4', '#9ccbf0', '#ffffff', '#a4b2d2', .74, '#ffeccb', 4.9, .5), 'late': ('#2a63bd', '#f3cfa0', '#fff0dc', '#93a2d4', .8, '#ffd9a4', 5.4, .5), 'sunset': ('#4a4596', '#ff9f68', '#ffc09a', '#9a84c4', .75, '#ffab66', 5.0, .52), 'night': ('#0d1440', '#2c3a86', '#5662a8', '#5060b4', .7, '#a9bcff', 1.5, .5)}[kind]
    n = sc.world.node_tree; n.nodes.clear()
    g, s = n.nodes.new('ShaderNodeTexCoord'), n.nodes.new('ShaderNodeSeparateXYZ'); L = n.links.new; L(g.outputs['Generated'], s.inputs[0]); r = n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*rgb(low), 1); r.color_ramp.elements[1].color = (*rgb(top), 1); r.color_ramp.elements[1].position = .5; L(s.outputs[2], r.inputs[0])
    mp = n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.1); mp.inputs['Location'].default_value = (R.uniform(0, 9), 0, 0); L(g.outputs['Generated'], mp.inputs[0]); t = n.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 3.1; t.inputs['Detail'].default_value = 7; t.inputs['Roughness'].default_value = .52; L(mp.outputs[0], t.inputs['Vector'])
    c = n.nodes.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position = amount; c.color_ramp.elements[1].position = amount + .11; L(t.outputs[0], c.inputs[0]); mx = n.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L(c.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*rgb(cloud_c), 1)
    q, b, lp, m2, out = (n.nodes.new('ShaderNode' + k) for k in ('Background', 'Background', 'LightPath', 'MixShader', 'OutputWorld')); L(mx.outputs[2], q.inputs[0]); b.inputs[0].default_value = (*rgb(shadow), 1); b.inputs[1].default_value = power; L(lp.outputs['Is Camera Ray'], m2.inputs[0]); L(b.outputs[0], m2.inputs[1]); L(q.outputs[0], m2.inputs[2]); L(m2.outputs[0], out.inputs[0]); l.color = rgb(sun); l.energy = energy; l.angle = .012
    if INSIDE: b.inputs[0].default_value = (*rgb('#d9c3b0' if kind != 'night' else '#8f9ae0'), 1); b.inputs[1].default_value = .95 if kind != 'night' else .8
    m = S.get('mood')   # the light of this one scene: shade = colour of the dark parts, dark = how strong they are (0.2 deep, 1 flat), sun = colour, power, from = where it comes from (x right, y away, z up)
    if m:
        b.inputs[0].default_value = (*rgb(m.get('shade', shadow)), 1); b.inputs[1].default_value = m.get('dark', .45); l.color = rgb(m.get('sun', sun)); l.energy = m.get('power', energy)
        if m.get('from'): so.rotation_euler = Vector(m['from']).to_track_quat('Z', 'Y').to_euler()

# ---------- indoors
def plaster(x0, x1, y, high, col, z=0, side=0):   # a smooth painted wall; side = -1 or 1 turns it into the left or right wall at x0
    p = Parts('paint'); p.slab((x0 + x1) / 2, y + .1, z, x1 - x0, .2, high - z, col, .01) if not side else p.slab(x0 + side * .1, (x1 + y) / 2, z, .2, y - x1, high - z, col, .01); return p.done()
def real_room(kind='plaster', col='#8fb0a0', floor_col='#8a5f3e', w=6.2, deep=3.2, high=3.2, panel='#6f4a32', beams=None, gaps=(), stone_floor=False):   # kind: plaster, planks or stone
    cobbles('#a9a09a', -w / 2 - .12, w / 2 + .12, -6, deep + .12) if stone_floor else boards(-w / 2 - .12, w / 2 + .12, -6, deep + .12, floor_col)
    if kind == 'planks': plank_wall(-w / 2 - .12, w / 2 + .12, deep, high, col)
    elif kind == 'stone': stone_wall(-w / 2 - .12, w / 2 + .12, deep, high, col, block=(.72, .36), coping=False, gaps=gaps); box(0, deep + .55, 0, w, .05, high, '#0f0d14', 0)
    else:
        xs = sorted({-w / 2, w / 2, *[q for g in gaps for q in g[:2]]})
        for a, b in zip(xs, xs[1:]):
            g = next((g for g in gaps if g[0] <= a + .001 and g[1] >= b - .001), None); plaster(a, b, deep, high if not g else g[2], col); g and plaster(a, b, deep, high, col, g[3])
    for sd in (-1, 1):
        if kind == 'planks': box(sd * (w / 2 + .13), deep - 4.5, 0, .1, 9.4, high, '#1c120d', 0); q = Parts('wood'); [q.slab(sd * (w / 2 + .04), deep - .12 - i * .24, 0, .07, .232, high, col, .008, k=vary(.14), grain=2) for i in range(38)]; q.done()
        elif kind == 'stone': q = Parts('stone'); [q.slab(sd * (w / 2 + .2), deep - .36 - i * .72 + (j % 2) * .36, j * high / 9, .4, .712, high / 9 - .008, col, .014, k=vary(.08)) for i in range(12) for j in range(9)]; q.done()
        else: plaster(sd * w / 2, -6, deep, high, shade(col, .9), side=sd)
    if panel and kind == 'plaster':
        q = Parts('wood'); n = int(w / .3)
        for i in range(n): q.slab(-w / 2 + w * (i + .5) / n, deep - .02, 0, w / n - .008, .05, .82, panel, .008, k=vary(.1), grain=2)
        q.slab(0, deep - .05, .82, w, .11, .07, panel, .015); q.slab(0, deep - .06, 0, w, .09, .16, shade(panel, .85), .015); q.done()
    Parts('wood').slab(0, deep / 2 - 2, high, w + .6, deep + 6, .1, shade(beams or panel or col, .55), .01).done(); beams and [beam(0, y, high - .24, w, .24, .24, beams) for y in (.5, 2.3)]
def daylight(x, y, z, w=1.1, h=1.2, power=190, col='#ffe6bd', bars_=0, out='#cfe8ff', frame='#6f4a32'):   # a bright window in a gap (x-w/2, x+w/2, z, z+h) plus the light it lets in
    box(x, y + .16, z, w + .1, .03, h + .1, out, 0, glow=1.3 if out != '#1b2560' else .8); f = Parts('wood'); [f.slab(x + sd * w / 2, y, z - .04, .09, .16, h + .08, frame, .012) for sd in (-1, 1)]; [f.slab(x, y, z + q, w + .18, .18, .09, frame, .012) for q in (-.08, h)]; f.slab(x, y - .08, z - .12, w + .3, .3, .07, frame, .015)
    if bars_: [lathe('metal', x - w / 2 + w * (i + .5) / bars_, y + .02, z, [(.022, 0), (.022, h)], '#3f434d', 12) for i in range(bars_)]
    else: f.slab(x, y + .04, z, .045, .05, h, frame, .008); f.slab(x, y + .04, z + h * .55, w, .05, .045, frame, .008)
    f.done(); lamp(x, y - .7, z + h * .6, power, col, .35)
def table(x=0, y=0, w=1.5, d=.75, h=.78, col='#8f5f3b'):
    p = Parts('wood'); [p.slab(x, y - d / 2 + d * (i + .5) / 4, h - .06, w, d / 4 - .004, .06, col, .01, k=vary(.1), grain=0) for i in range(4)]; [p.slab(x + a * (w / 2 - .08), y + b * (d / 2 - .08), 0, .08, .08, h - .06, shade(col, .85), .012, grain=2) for a in (-1, 1) for b in (-1, 1)]; [p.slab(x, y + b * (d / 2 - .06), h - .17, w - .14, .04, .11, shade(col, .85), .01, grain=0) for b in (-1, 1)]; p.done()
def real_desk(x=0, y=0, col='#7d4a2e'):
    p, m = Parts('wood'), Parts('metal'); p.slab(x, y, .76, 1.7, .8, .07, col, .02, grain=0); p.slab(x, y - .3, .1, .66, .04, .64, shade(col, .8), .008, grain=0)
    for sd in (-1, 1): p.slab(x + sd * .56, y, .03, .5, .7, .73, shade(col, .9), .012, grain=0); [(p.slab(x + sd * .56, y - .365, .1 + i * .22, .42, .03, .19, col, .012, k=vary(.08), grain=0), m.slab(x + sd * .56, y - .395, .18 + i * .22, .1, .03, .025, '#c9a24a', .008)) for i in range(3)]
    p.done(); m.done()
def chair(x=0, y=0, col='#8f5f3b', turn=0):
    p = Parts('wood'); c, q = math.cos(turn), math.sin(turn); at = lambda a, b: (x + a * c - b * q, y + a * q + b * c); p.slab(*at(0, 0), .44, .44, .42, .05, col, .015, turn); [p.slab(*at(a * .18, b * .17), 0, .05, .05, .44 if b < 0 else .98, shade(col, .85), .01, turn, grain=2) for a in (-1, 1) for b in (-1, 1)]; [p.slab(*at(0, .17), z, .38, .03, .1, col, .01, turn, grain=0) for z in (.62, .82)]; p.done()
def bed(x=0, y=0, col='#6f4a32', sheet='#b9b2a4'): p = Parts('wood'); p.slab(x, y, .32, 1.9, .82, .08, col, .012, grain=0); [p.slab(x + a * .9, y + b * .36, 0, .09, .09, .42, col, .012, grain=2) for a in (-1, 1) for b in (-1, 1)]; p.slab(x + .93, y, .3, .06, .82, .5, col, .012, grain=1); p.done(); Parts('stone').slab(x - .02, y, .4, 1.82, .76, .15, sheet, .06).done(); Parts('stone').slab(x + .65, y, .55, .42, .56, .12, '#e4ded2', .05).done()
def books(x, y, z, w=1.2, tall=.28):
    q = x - w / 2; p = Parts('leaf')
    while q < x + w / 2 - .05: t = R.uniform(.035, .075); h = tall * R.uniform(.7, 1); c = R.choice(('#8c2f35', '#2f6b62', '#b5852f', '#3d3f78', '#6b4433', '#49703b')); p.slab(q + t / 2, y, z, t - .004, .2, h, c, .008, lean=0 if R.random() < .88 else .12); p.slab(q + t / 2, y - .101, z + h * .72, t - .008, .004, .02, '#d8b866', .001); q += t
    p.done()
def real_shelf(x=0, y=0, z=1.4, w=1.4, col='#7d5236'): p = Parts('wood'); p.slab(x, y, z, w, .28, .05, col, .012, grain=0); [p.slab(x + a * (w / 2 - .15), y + .05, z - .16, .05, .16, .16, shade(col, .8), .01) for a in (-1, 1)]; p.done(); books(x, y, z + .05, w - .16)
def bookcase(x=0, y=0, w=1.2, high=2.1, col='#6f4630'): p = Parts('wood'); [p.slab(x + a * (w / 2), y, 0, .06, .34, high, col, .012, grain=2) for a in (-1, 1)]; p.slab(x, y + .15, 0, w, .03, high, shade(col, .7), .006, grain=2); n = 5; [p.slab(x, y, .06 + i * (high - .1) / n, w, .32, .045, col, .01, grain=0) for i in range(n + 1)]; p.done(); [books(x, y, .105 + i * (high - .1) / n, w - .12, (high - .1) / n * .8) for i in range(n)]
def picture(x, y, z, w=.7, h=.9, col='#46635a', frame='#b5852f'):
    p = Parts('wood'); [p.slab(x + a * w / 2, y, z, .09, .06, h + .09, frame, .02, grain=2) for a in (-1, 1)]; [p.slab(x, y, z + q, w + .09, .06, .09, frame, .02, grain=0) for q in (0, h)]; p.done(); q = Parts('paint'); q.slab(x, y + .02, z + .05, w, .03, h, '#9fc0c9', .004)   # a painted landscape
    for a, c in ((.55, '#7c93a0'), (.42, '#5f8060'), (.24, col)): b = R.uniform(0, 6); q.add([(x - w / 2 + w * i / 14, y - .0 - (.6 - a) * .01, z + .05 + (0 if k else h * a * (1 + .22 * math.sin(b + i * .5)))) for i in range(15) for k in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(14)], c)
    q.done()
def lantern(x, y, z, power=150, col='#ffb765', hang=.4):   # hangs from hang metres above it
    m = Parts('metal'); m.slab(x, y, z, .2, .2, .03, '#33353d', .008); m.slab(x, y, z + .28, .2, .2, .04, '#33353d', .015); [m.slab(x + a * .085, y + b * .085, z, .018, .018, .3, '#33353d', .004) for a in (-1, 1) for b in (-1, 1)]; m.done(); lathe('metal', x, y, z + .32, [(.07, 0), (.015, .07), (.008, .07), (.008, hang)], '#33353d', 14); lathe('plain', x, y, z + .03, [(0, 0), (.05, .04), (.055, .1), (0, .22)], '#ffd98a', 16).data.materials[0] = mat('#ffcf78', 6.); lamp(x, y - .02, z + .15, power, col, .14)
def cask(x=0, y=0, r=.75, long=1.4, col='#9a5f34'):   # a big barrel lying down, its lid towards us
    p = Parts('wood'); n = 26
    for i in range(n):
        v, uv = [], []; pl = R.randrange(7); off = R.random(); k = vary(.12)
        for j in range(7):
            u = j / 6; q = r * (.88 + .12 * math.sin(math.pi * u))
            for e, dr in ((0, -.012), (.1, 0), (.9, 0), (1, -.012)): a = (i + e) / n * math.tau; v.append((x + (q + dr) * math.cos(a), y - long / 2 + u * long, r + .14 + (q + dr) * math.sin(a))); uv.append(((pl + .1 + .8 * e) / 7, u * long / 1.5 + off))
        p.add(v, [(j * 4 + e, j * 4 + 4 + e, j * 4 + 5 + e, j * 4 + 1 + e) for j in range(6) for e in range(3)], col, uv, k)
    w = r * 2 / 7; e = r * .87
    for i in range(7):
        a, b = max(-e, -r + w * i) + .003, min(e, -r + w * (i + 1)) - .003; xs = [a + (b - a) * q / 6 for q in range(7)]; H = [math.sqrt(max(0, e * e - q * q)) for q in xs]; v = [(x + q, y - long / 2 + .06, r + .14 - h) for q, h in zip(xs, H)] + [(x + q, y - long / 2 + .06, r + .14 + h) for q, h in zip(xs[::-1], H[::-1])]; pl = R.randrange(7); p.add(v, [tuple(range(14))], shade(col, 1.12), [((pl + .1 + .8 * (q[0] - x - a) / (b - a)) / 7, q[2] / 1.5 + pl * .3) for q in v], vary(.12))
    p.slab(x, y - long / 2 + .035, r + .06, r * 1.5, .04, .16, shade(col, .85), .01, grain=0); [p.slab(x, y + b, 0, r * 1.5, .14, .26, '#5f412d', .02, grain=0) for b in (-long * .3, long * .3)]; p.done()
    for u in (.02, .24, .76): q = r * (.88 + .12 * math.sin(math.pi * u)) + .008; o = lathe('metal', 0, 0, 0, [(q - .02, 0), (q, 0), (q + .004, .07), (q - .02, .07)], '#4b4d55', 52); o.rotation_euler = (-math.pi / 2, 0, 0); o.location = (x, y - long / 2 + u * long, r + .14)
    o = lathe('metal', 0, 0, 0, [(0, 0), (.03, 0), (.03, .16), (0, .16)], '#c9a24a', 14); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, y - long / 2 + .06, r * .55 + .1)

# ---------- outdoors, bigger things
def countryside(y0=3, col='#7a9a45', road=False):   # ground, far hills and trees behind everything
    Parts('dirt').slab(0, 30, -.5, 120, 80, .49, shade(col, .82)).done(); far = Parts('leaf')
    for y, h, c in ((34, 5.5, '#7f9fb4'), (24, 3.6, '#86a86a'), (17, 2., '#7aa04c')): n = 60; v = [(-40 + 80 * i / n, y, (-1 if k else h * (.55 + .45 * math.sin(i * .21 + y) * math.cos(i * .083 + y * 2)))) for i in range(n + 1) for k in (0, 1)]; far.add(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], c)
    far.done(); hedge = Parts('leaf')
    for i in range(46):
        x = -26 + i * 1.15 + R.uniform(-.4, .4); yy = R.uniform(15.5, 17.5); r = R.uniform(.45, 1.15); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); q = Vector((i * 3.1, 0, 0)); hedge.add([(x + v.co.x * r * (1 + .35 * noise.noise(v.co * 2.2 + q)), yy + v.co.y * r, .5 + r * .5 + v.co.z * r * (1 + .4 * noise.noise(v.co * 2.6 + q))) for v in bm.verts], [tuple(w.index for w in f.verts) for f in bm.faces], '#5f9440', k=vary(.2)); bm.free()
        for _ in range(150):
            u = R.uniform(-.2, 1); g = R.random() * math.tau; e = math.sqrt(1 - u * u); c = Vector((x + e * math.cos(g) * r, yy - abs(e * math.sin(g)) * r, .5 + r * .5 + u * r)); z_ = R.uniform(.07, .13); hedge.add([tuple(c + Vector((z_ * a, -.05, z_ * b))) for a, b in ((-1, 0), (0, .8), (1, .1), (.1, -.7))], [(0, 1, 2, 3)], '#6ba348', k=R.uniform(.7, 1.35))
    hedge.done(True)
def house(x, y, w=3., high=3., wall_col='#d9c4a0', roof_col='#b86a48', deep=2.6, door_=True, timber='#6f4a32', win='#3b4a63', lit=False):   # plaster, timber frame, tiled roof
    Parts('paint').slab(x, y + deep / 2, 0, w, deep, high, wall_col, .02).done(); q = Parts('rock'); [q.slab(x - w / 2 + w * (i + .5) / 7, y + .02, 0, w / 7 - .01, .16, .34, '#b3a99a', .03, k=vary(.12)) for i in range(7)]; q.done(); p = Parts('wood')
    for u in (-.5, 0, .5): p.slab(x + u * (w - .14), y - .02, .3, .14, .1, high - .3, timber, .015, grain=2)
    for z in (high * .5, high - .14): p.slab(x, y - .03, z, w, .1, .14, timber, .015, grain=0)
    p.done()
    for u in (-.25, .25):
        for z, h in ((high * .5 + .35, .7), *([(.85, .62)] if not (door_ and u < 0) else [])):
            c = '#ffb04a' if lit else win; box(x + u * w, y - .012, z, .62, .03, h, c, 0, glow=1.05 if lit else .05); lit and box(x + u * w, y - .03, z, .62, .004, h * .22, shade(c, .8), 0, glow=.7); f = Parts('wood'); [f.slab(x + u * w + a * .33, y - .05, z - .04, .07, .09, h + .08, '#f0e6d2', .01, grain=2) for a in (-1, 0, 1)]; [f.slab(x + u * w, y - .05, z + b, .74, .1, .06, '#f0e6d2', .01, grain=0) for b in (-.05, h * .5, h)]; f.done()
    if door_: real_door(x - w * .25, y - .1, .8, 1.35 if high < 2.9 else 1.45)
    rh = w * .42; tiles(x - w / 2 - .2, x + w / 2 + .2, y - .3, high - .08, y + deep / 2, high + rh, roof_col); beam(x, y - .27, high - .16, w + .4, .08, .12, timber); c = Parts('stone'); c.slab(x + w * .28, y + deep / 2, high + rh * .5, .34, .34, rh * .95, '#a8705a', .02); c.done()
def street_lamp(x, y, night=False): lathe('metal', x, y, 0, [(.12, 0), (.1, .12), (.05, .2), (.035, .3), (.035, 2.3), (.06, 2.32), (.03, 2.4)], '#33363f', 18); lantern(x, y, 2.38, 420 if night else 2, hang=.12)
def fence(x0, x1, y, high=.95, col='#8f6a48'): p = Parts('wood'); n = max(1, round((x1 - x0) / 1.3)); [p.slab(x0 + (x1 - x0) * i / n, y, 0, .11, .11, high * vary(.04), col, .015, lean=R.uniform(-.03, .03), k=vary(.1), grain=2) for i in range(n + 1)]; [p.slab((x0 + x1) / 2, y - .07, z, x1 - x0, .04, .13, col, .012, k=vary(.1), grain=0) for z in (high * .35, high * .72)]; p.done()

def water(y0=2, col='#2f7f9c', z=-.6):   # open sea or a lake
    p = Parts('leaf'); nx, ny = 110, 90; at = lambda i, j: (-30 + 60 * i / nx, y0 + 60 * (j / ny) ** 2.2, z + .09 * math.sin(i * 1.3 + j * .7) * math.sin(j * .9 - i * .4) + .05 * noise.noise(Vector((i * .5, j * .5, 0)))); p.add([at(i, j) for j in range(ny + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], col); o = p.done(True); m = photo('leaf').copy(); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .12; m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .8; o.data.materials[0] = m
def snow_ground(x0=-12, x1=12, y0=-6, y1=16, col='#e9f0fa', z=0):
    p = Parts('paint'); nx, ny = 90, 80; p.add([(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, z + .07 * noise.noise(Vector((i * .16, j * .16, 2))) - .03) for j in range(ny + 1) for i in range(nx + 1)], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], col); p.done(True)
def pine(x, y, k=1., col='#3f7050', snow=False):
    bough('wood', [(x, y, -.05, .1 * k), (x, y, .8 * k, .08 * k), (x, y, 2.4 * k, .02 * k)], '#6f5442', 10); p = Parts('leaf')
    for t in range(7):
        z = (.5 + t * .3) * k; r = (.85 - t * .11) * k
        for i in range(int(230 * (1 - t * .1))): a = R.random() * math.tau; q = r * math.sqrt(R.random()); h = z + (r - q) * .55; d = Vector((math.cos(a), math.sin(a), -.35)); s_ = Vector((-math.sin(a), math.cos(a), 0)) * .035 * k; b = Vector((x, y, h)) + Vector((math.cos(a) * q, math.sin(a) * q, 0)); L = R.uniform(.12, .24) * k; p.add([tuple(b - s_), tuple(b + s_), tuple(b + d * L)], [(0, 1, 2)], '#eef4fb' if snow and R.random() < .42 else col, k=R.uniform(.65, 1.35))
    p.done()
def cloth(x, y, z0, z1, w0, w1, col='#e9dfc8', belly=.35, stripes=None):   # a sail, curtain, flag or awning that bulges towards us
    p = Parts('cloth'); n = 24; v = []
    for j in range(n + 1):
        u = j / n; w = w0 + (w1 - w0) * u
        for i in range(n + 1): q = i / n; v.append((x + w * (q - .5), y - belly * math.sin(math.pi * u) * math.sin(math.pi * q), z0 + (z1 - z0) * u))
    for i in range(n): c = stripes if stripes and i // 3 % 2 else col; b = len(p.v); p.add([v[j * (n + 1) + i + k] for j in range(n + 1) for k in (0, 1)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], c)
    p.done(True)
def studs(points, r=.028, col='#aeb4c0'):   # round nail heads on a wall that faces us: [(x, y, z), ...]
    p = Parts('metal'); n = 10
    for x, y, z in points: p.add([(x + r * q * math.cos(i / n * math.tau), y - d * r, z + r * q * math.sin(i / n * math.tau)) for q, d in ((1.15, 0), (.95, .45), (.5, .75)) for i in range(n)] + [(x, y - .85 * r, z)], [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)], col, k=vary(.12))
    p.done(True)
def rope(a, b, sag=.2, r=.02, col='#b89a6a'): bough('wood', [(*(a[i] + (b[i] - a[i]) * u - (sag * math.sin(math.pi * u) if i == 2 else 0) for i in range(3)), r) for u in (0, .25, .5, .75, 1)], col, 8)
def loaf(x, y, z, r=.12, col='#c98840', long=1.6): bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); q = Parts('rock'); q.add([(x + v.co.x * r * long, y + v.co.y * r, z + r * .62 + v.co.z * r * .7) for v in bm.verts], [tuple(w.index for w in f.verts) for f in bm.faces], col, k=vary(.12)); bm.free(); q.done(True)
def arch(x, y, z, w=1., h=.8, thick=.24, col='#b3897a', n=11, inside='#1a1210', glow=0, inside_col=None):   # a stone arch: oven, tunnel, gate
    box(x, y + .1, z, w, .04, h, inside_col or inside, 0, glow=glow); r = w / 2; q = Parts('stone'); s0 = h - r; [q.slab(x + a * (r + thick / 2), y, z, thick, .3, s0, col, .02, k=vary(.1)) for a in (-1, 1)]
    for i in range(n): a = math.pi * (i + .5) / n; R_ = r + thick / 2; q.slab(x + math.cos(a) * R_, y, z + s0 + math.sin(a) * R_ - math.pi * R_ / n / 2, thick, .32, math.pi * R_ / n - .01, col, .015, lean=-a, k=vary(.12))
    q.done()
def oven(x, y, w=1.9, high=2.9, col='#b98a78', fire=True):   # brick wall with a glowing arched mouth
    m = 1.; r = m / 2; q = Parts('stone'); n = int(high / .24)
    for j in range(n):
        z = j * high / n; h = high / n; half = 0 if z + h < .8 or z > 1.72 else r + .02 if z < 1.12 else math.sqrt(max(0, (r + .22) ** 2 - (z - 1.1) ** 2)); X = x - w / 2 - (.2 if j % 2 else 0)
        while X < x + w / 2:
            for a, b in ((max(X, x - w / 2), min(X + .4, x - half if half else 9)), (max(X, x + half if half else 9), min(X + .4, x + w / 2))): b - a > .04 and q.slab((a + b) / 2, y + .25, z, b - a - .012, .5, h - .012, col, .016, k=vary(.12))
            X += .4
    q.done(); box(x, y + .4, 0, w - .06, .1, high - .03, shade(col, .55), 0); arch(x, y + .02, .82, m, .82, .2, shade(col, 1.12), inside_col='#ff8a2e' if fire else '#1a1210', glow=1.2 if fire else 0); Parts('rock').slab(x, y - .06, .74, 1.4, .34, .09, '#c9b9a8', .02).done(); fire and lamp(x, y - .5, 1.25, 80, '#ff8a3a', .2)

# ---------- places
def real_yard(night):
    paving(y1=2.7); G = [(-1.93, -1.07, 1.35, 2.2), (-4.1, -3.24, 1.35, 2.2)]
    stone_wall(-7, .9, 2.7, 2.75, band=.55, gaps=G); stone_wall(.9, 7, 2.7, 2.2, band=.55); [bars((a + b) / 2, 2.7, c) for a, b, c, d in G]; wire(-7, .9, 2.95, 2.9); wire(.9, 7, 2.95, 2.35)
    pipe(.62, 2.62, 0, 2.7); real_sign(-.38, 2.5, 1.12, S.get('sign', 'NO/ESCAPE'), .19); weeds(-6, 6, 2.35, 2.65, 46, .2); rubble(2.0, 2.2, 16, 1.5); rubble(-2.6, 2.3, 10, 1.2)
    real_barrel(2.05, 2.2); real_crate(3.0, 2.0, .62, turn=.3); real_crate(-3.4, 1.7, .66, turn=-.2); Parts('dirt').slab(0, 30, -.5, 90, 54, .45, '#5f7a35').done(); meadow(-14, 16, 3.4, 12, 9000, .3)
    for x, y, k in ((2.6, 6.2, 1.55), (5.0, 7.5, 1.8), (-.4, 9.5, 1.9), (-5.0, 7.5, 1.7)): real_tree(x, y, k)
def real_street(night):
    cobbles(y1=2.6); weeds(-6, 6, 2.5, 2.62, 14, .14); q = Parts('stone'); [q.slab(-6.6 + i * 1.1, 2.75, 0, 1.09, .5, .1, '#a5a19b', .02, k=vary(.08)) for i in range(13)]; q.done()
    for x, w, h, c, r in ((-3.6, 3.1, 3.1, '#d9b98c', '#a8583c'), (-.2, 3.2, 3.5, '#a9bfb4', '#b86a48'), (3.3, 3.1, 2.9, '#d8a08a', '#8f5a48')): house(x, 3.1, w, h, c, r, lit=night)
    street_lamp(1.75, 2.3, night); night and lamp(-1.2, 1.9, 1.5, 60, '#ffb765', .3); real_barrel(-1.75, 2.7); real_crate(-2.45, 2.72, .5, turn=.15); countryside() if not night else None; real_tree(6.2, 5.5, 1.6)
def real_cell(night):
    g = (-1.4, -.4, 1.75, 2.75); real_room('stone', '#918aa2', w=4.8, deep=3, high=3.3, stone_floor=True, gaps=[g]); daylight(-.9, 3.05, 1.75, 1., 1., 150 if not night else 70, '#ffe4b8' if not night else '#8fa6ff', 5, '#d8ecff' if not night else '#1b2560', '#5a5560'); bed(1.3, 2.35); real_barrel(-1.9, 2.5, .5, .2); p = Parts('leaf'); [blade(p, R.gauss(-.6, .9), R.gauss(1.6, .5), .01, R.uniform(.05, .12), '#cda95a') for i in range(500)]; p.done(); lamp(.6, .2, 2.7, 46, '#c9c4ff', .5)
    q = Parts('plain'); [q.slab(.3 + (i % 5) * .09, 2.985, 1.35 + i // 5 * .26, .016, .01, .17, '#e9e4dc', .002, lean=.9 if i % 5 == 4 else 0) for i in range(14)]; q.done()
def real_office(night):
    g = (-2.3, -1.1, 1.3, 2.6); real_room('plaster', '#87a899', w=6.2, deep=3.3, high=3.3, gaps=[g]); daylight(-1.7, 3.36, 1.3, 1.2, 1.3, 230 if not night else 60, '#ffe4b8' if not night else '#8fa6ff', 0, '#d8ecff' if not night else '#1b2560'); real_desk(.9, 1.8); books(1.4, 1.85, .83, .3, .2); Parts('plain').slab(.6, 1.7, .83, .34, .26, .02, '#f2ead8', .004, .15).done(); bookcase(2.45, 3.05, 1.1, 2.2); picture(.75, 3.26, 1.45); lantern(1.1, 1.6, 2.35, 190, hang=.7); q = Parts('paint'); q.slab(0, 1.2, 0, 3.2, 2., .012, '#a8404a', .005); q.slab(0, 1.2, .001, 2.96, 1.76, .013, '#d9b06a', .005); q.slab(0, 1.2, .002, 2.88, 1.68, .014, '#a8404a', .005); q.done()
    'sign' in S and real_sign(-.35, 3.22, 2.0, S['sign'], .13, post=False)
def real_cellar(night):
    real_room('stone', '#8d8494', w=6, deep=3.2, high=3, stone_floor=True, beams='#5f412d'); cask(1.55, 2.3, .72); cask(2.75, 2.5, .55, 1.); cask(.1, 2.65, .5, .9); real_door(-1.6, 3.1); real_crate(-2.6, 2.4, .6, turn=.2); lantern(-.2, 1.5, 2.1, 430, hang=.6); lamp(-.2, .2, 2.3, 60, '#ffc58a', .6); real_barrel(-2.5, 1.5, .8, .28)
def real_field(night):
    countryside(); p = Parts('dirt'); p.slab(-.1, 4, -.09, 2.7, 26, .1, '#c79f72', .01); p.done(); meadow(-9, -1.5, -1.5, 11, 9000, .19); meadow(1.3, 9, -1.5, 11, 9000, .19); [weeds(sd * 1.42 - .12, sd * 1.42 + .02, -1, 9, 26, .2) for sd in (-1, 1)]; q = Parts('rock'); [rock(R.choice((-1, 1)) * R.uniform(.95, 1.4), R.uniform(-1, 7), R.uniform(.03, .09), parts=q) for i in range(40)]; q.done()
    real_sign(1.35, 2.7, .85, S.get('sign', 'TOWN'), .17); fence(1.9, 9, 3.4); fence(-9, -2.2, 4.2); [real_tree(x, y, k) for x, y, k in ((-2.6, 5.2, 1.25), (2.9, 6.4, 1.4), (-4.6, 8, 1.7), (4.9, 9.5, 1.8))]; house(1.6, 13, 3., 2.5, '#e2cfac', '#b0563c', door_=False)
REAL_PLACES = dict(yard=real_yard, street=real_street, cell=real_cell, office=real_office, cellar=real_cellar, field=real_field)
PROPS.update(pine=pine, desk=real_desk, table=table, chair=chair, bed=bed, shelf=real_shelf, bookcase=bookcase, cask=cask, house=house, lamp=street_lamp, barrel=real_barrel, crate=real_crate, plank=plank_pile, rock=lambda x=0, y=0: (rock(x, y, .36), rubble(x + .1, y - .1, 7, .9)), tree=real_tree)
PLACES.update(REAL_PLACES)
barrel, crate, tree, door, room, sign, shelf, desk = real_barrel, real_crate, real_tree, real_door, real_room, real_sign, real_shelf, real_desk   # in this look the short names mean the good ones
# a deep room with side walls and a ceiling: the camera stands inside it. door = (left, right, top), side_gap = (side, from y, to y, bottom, top), low = colour of the lower wall
def long_room(w, y0, y1, high, wall, floor, top, door=None, side_gap=None, low=None, block=(1.3, .62)):
    q = Parts('paint'); bw, bh = block; rows = round(high / bh); bh = high / rows
    def put(x, y, z, a, d, h, c): q.slab(x, y, z, a, d, h, c, .012, k=vary(.035))
    for sd in (-1, 1):
        for j in range(rows):
            y = y0 - (bw / 2 if j % 2 else 0)
            while y < y1:
                a, b = max(y, y0), min(y + bw, y1); z = j * bh; parts = [(a, b)]
                if side_gap and side_gap[0] == sd and z + bh > side_gap[3] + .02 and z < side_gap[4] - .02: parts = [(a, min(b, side_gap[1])), (max(a, side_gap[2]), b)]
                for s_, e_ in parts:
                    if e_ - s_ > .03: put(sd * (w / 2 + .15), (s_ + e_) / 2, z, .3, e_ - s_ - .012, bh - .012, low if low and z < .9 else wall)
                y += bw
    for j in range(rows):
        x = -w / 2 - (bw / 2 if j % 2 else 0)
        while x < w / 2:
            a, b = max(x, -w / 2), min(x + bw, w / 2); z = j * bh; parts = [(a, b)]
            if door and z < door[2] - .02: parts = [(a, min(b, door[0])), (max(a, door[1]), b)]
            for s_, e_ in parts:
                if e_ - s_ > .03: put((s_ + e_) / 2, y1 + .15, z, e_ - s_ - .012, .3, bh - .012, low if low and z < .9 else wall)
            x += bw
    q.slab(0, (y0 + y1) / 2, high, w + .8, y1 - y0 + .6, .15, top, .01); n = max(2, round(w / 1.1)); m = round((y1 - y0) / 1.1)
    for i in range(n):
        for j in range(m): q.slab(-w / 2 + w * (i + .5) / n, y0 + (y1 - y0) * (j + .5) / m, -.1, w / n - .012, (y1 - y0) / m - .012, .1, floor, .008, k=vary(.04))
    q.done(); dk = shade(floor, .45)   # a solid shell behind the blocks, so no daylight comes through the joints
    box(0, (y0 + y1) / 2, -.3, w + 1.4, y1 - y0 + 1.4, .19, dk, 0); box(0, (y0 + y1) / 2, high + .16, w + 1.4, y1 - y0 + 1.4, .1, dk, 0)
    for sd in (-1, 1):
        g = side_gap if side_gap and side_gap[0] == sd else None; X = sd * (w / 2 + .36)
        for a_, b_, z0, z1 in ([(y0 - .4, g[1] - .05, 0, high), (g[2] + .05, y1 + .5, 0, high), (g[1] - .05, g[2] + .05, 0, g[3] - .1), (g[1] - .05, g[2] + .05, g[4] + .1, high)] if g else [(y0 - .4, y1 + .5, 0, high)]): box(X, (a_ + b_) / 2, z0 - .2, .1, b_ - a_, z1 - z0 + .4, dk, 0)
    for a_, b_, z0 in ([(-w / 2 - .4, door[0] - .04, 0), (door[1] + .04, w / 2 + .4, 0), (door[0] - .04, door[1] + .04, door[2] + .04)] if door else [(-w / 2 - .4, w / 2 + .4, 0)]): box((a_ + b_) / 2, y1 + .36, z0 - .2, b_ - a_, .1, high - z0 + .4, dk, 0)
    for y in range(math.ceil(y0) + 1, int(y1), 2): beam(0, y, high - .2, w, .2, .2, shade(top, .75))
def turned(o, x, y, z):   # stands a turned shape up, so its top looks at us
    o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, y, z); return o
def vaultdoor(x, y, z, r=1.5):
    ring = lambda prof, col, n=64, kind='metal': turned(lathe(kind, 0, 0, 0, prof, col, n), x, y, z)
    ring([(r * 1.2, 0), (r * 1.2, .22), (r * 1.14, .27), (r * 1.02, .27), (r * .99, .2), (r * .97, 0)], '#8d929c'); ring([(0, .1), (r * .97, .1)], '#3a3330'); ring([(0, .2), (r * .82, .2), (r * .9, .25), (r * .95, .25), (r * .95, .1)], '#a87a2c')
    ring([(r * .80, .2), (r * .80, .235), (r * .76, .235), (r * .76, .2)], '#8c6420'); ring([(r * .5, .2), (r * .5, .25), (r * .46, .25), (r * .46, .2)], '#8c6420'); m = Parts('metal')
    pt = lambda a, q, h: (x + math.sin(a) * q, y - h, z + math.cos(a) * q)
