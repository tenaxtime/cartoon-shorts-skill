"""Blender side. blender -b --factory-startup -P scene.py -- plan.json SCENE OUTDIR [--scale 40] [--still] [--at 0.5,1.2]
Flat drawn people (built from curves, no image files) standing in a 3D place. Needs nothing but Blender."""
import bpy, json, math, os, random, sys, time
from mathutils import Matrix, Quaternion, Vector
A = sys.argv[sys.argv.index('--') + 1:]
opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
[q.reconfigure(encoding='utf-8', errors='replace') for q in (sys.stdout, sys.stderr) if hasattr(q, 'reconfigure')]
PLAN, SID, OUT = json.load(open(A[0], encoding='utf-8')), A[1], A[2]
S = next(s for s in PLAN['scenes'] if s['id'] == SID); FPS = PLAN.get('fps', 24); R = random.Random(SID)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; INK = '#1d1026'

def rgb(h): return tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 3294 for i in (1, 3, 5))
MATS = {}; PEOPLE_GLOW, PEOPLE_LIT = (S.get('mood') or {}).get('people', .74), .36   # people carry most of their own light, so a face stays white in a dark room; the room only tints them
shade = lambda h, k: '#' + ''.join(f'{max(0, min(255, int(int(h[i:i + 2], 16) * k))):02x}' for i in (1, 3, 5))
def mat(h, glow=0., rough=.85):
    k = (h, glow)
    if k not in MATS:
        m = bpy.data.materials.new(str(k)); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; c = (*rgb(h), 1)
        b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .15
        if glow: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = glow
        MATS[k] = m
    return MATS[k]
def people():
    if 'people' not in MATS:
        m = bpy.data.materials.new('people'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; a = n.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'; b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Emission Strength'].default_value = PEOPLE_GLOW
        dim = n.nodes.new('ShaderNodeVectorMath'); dim.operation = 'SCALE'; dim.inputs[3].default_value = PEOPLE_LIT; n.links.new(a.outputs[0], dim.inputs[0]); n.links.new(dim.outputs[0], b.inputs['Base Color']); n.links.new(a.outputs[0], b.inputs['Emission Color']); MATS['people'] = m
    return MATS['people']
def bricks(c, line='#6b2452', w=.62, h=.3):   # drawn bricks, no image files
    if ('brick', c) not in MATS:
        m = bpy.data.materials.new('brick'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; t, g, s, k = (n.nodes.new('ShaderNode' + x) for x in ('TexBrick', 'NewGeometry', 'SeparateXYZ', 'CombineXYZ')); t.inputs['Color1'].default_value = (*rgb(c), 1); t.inputs['Color2'].default_value = (*rgb(shade(c, .88)), 1); t.inputs['Mortar'].default_value = (*rgb(line), 1)
        for a, v in (('Scale', 1), ('Mortar Size', .011), ('Mortar Smooth', .15), ('Brick Width', w), ('Row Height', h)): t.inputs[a].default_value = v
        q = n.nodes.new('ShaderNodeMath'); q.operation = 'ADD'; n.links.new(g.outputs['Position'], s.inputs[0]); n.links.new(s.outputs[0], q.inputs[0]); n.links.new(s.outputs[1], q.inputs[1]); n.links.new(q.outputs[0], k.inputs[0]); n.links.new(s.outputs[2], k.inputs[1]); n.links.new(k.outputs[0], t.inputs['Vector']); n.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .1; MATS[('brick', c)] = m
    return MATS[('brick', c)]
def ink():
    if 'ink' not in MATS:   # drawn line around set pieces: a slightly bigger shell that only shows from behind
        m = bpy.data.materials.new('ink'); m.use_nodes = True; n = m.node_tree; e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rgb(INK), 1)
        t, g, x = n.nodes.new('ShaderNodeBsdfTransparent'), n.nodes.new('ShaderNodeNewGeometry'), n.nodes.new('ShaderNodeMixShader')
        lp, mx = n.nodes.new('ShaderNodeLightPath'), n.nodes.new('ShaderNodeMath'); mx.operation = 'SUBTRACT'; mx.inputs[0].default_value = 1; both = n.nodes.new('ShaderNodeMath'); both.operation = 'MAXIMUM'; n.links.new(lp.outputs['Is Camera Ray'], mx.inputs[1]); n.links.new(mx.outputs[0], both.inputs[0]); n.links.new(g.outputs['Backfacing'], both.inputs[1]); n.links.new(both.outputs[0], x.inputs[0]); n.links.new(e.outputs[0], x.inputs[1]); n.links.new(t.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], n.nodes['Material Output'].inputs[0])
        m.use_backface_culling = True; m.use_backface_culling_shadow = True; MATS['ink'] = m
    return MATS['ink']

# ---------- the place
def mesh(name, v, f, m, line=.02):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if line:
        me.materials.append(ink()); d = o.modifiers.new('ink', 'SOLIDIFY'); d.thickness = line; d.offset = 1; d.use_flip_normals = True; d.use_rim = False; d.material_offset = 1
    return o
def box(x, y, z, w, d, h, c, line=.03, turn=0, lean=0, glow=0):
    a, b = w / 2, d / 2; v = [(i * a, j * b, k * h) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    o = mesh('box', v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat(c, glow), line); o.location = (x, y, z); o.rotation_euler = (0, lean, turn); return o
def tube(x, y, z, r, h, c, r2=None, n=20, line=.02, glow=0):
    r2 = r if r2 is None else r2; v = [(q * math.cos(i / n * math.tau), q * math.sin(i / n * math.tau), k) for q, k in ((r, 0), (r2, h)) for i in range(n)]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]; o = mesh('tube', v, f, mat(c, glow), line); o.location = (x, y, z); return o
def ball(x, y, z, r, c, squash=1., line=.02):
    n, k = 18, 10; v = [(r * math.sin(j / k * math.pi) * math.cos(i / n * math.tau), r * math.sin(j / k * math.pi) * math.sin(i / n * math.tau), r * squash * math.cos(j / k * math.pi)) for j in range(k + 1) for i in range(n)]
    o = mesh('ball', v, [((j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n, j * n + i) for j in range(k) for i in range(n)], mat(c), line); o.location = (x, y, z)
    for p in o.data.polygons: p.use_smooth = True
    return o
def lamp(x, y, z, power, c='#ffb45e', r=.12):
    l = bpy.data.lights.new('lamp', 'POINT'); l.energy = power; l.color = rgb(c); l.shadow_soft_size = r; o = bpy.data.objects.new('lamp', l); o.location = (x, y, z); sc.collection.objects.link(o)
def house(x, y, w, h, wall, roof, lit):
    box(x, y, 0, w, 2.4, h, wall, .05); box(x, y - .06, h - .16, w + .12, 2.5, .16, '#f3dcae'); a = w / 2 + .22; b = 1.45; t = h * .42
    mesh('roof', [(x - a, y - b, h), (x + a, y - b, h), (x + a, y + b, h), (x - a, y + b, h), (x - a * .8, y, h + t), (x + a * .8, y, h + t)], [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4), (3, 2, 1, 0)], mat(roof), .05)
    for i in range(9): bx, bz = x + R.uniform(-w * .42, w * .42), R.uniform(.3, h - .5); mesh('brick', [(bx + a, y - 1.206, bz + b) for a, b in ((-.13, 0), (.13, 0), (.13, .1), (-.13, .1))], [(0, 1, 2, 3)], mat(shade(wall, .84)), 0)
    f = y - 1.2; box(x - w * .22, f - .03, 0, .82, .08, 1.75, '#6b3f2a'); box(x - w * .22, f - .06, 0, .64, .06, 1.6, '#a8623a', .012); ball(x - w * .22 + .22, f - .12, .8, .045, '#f2c14b', line=.008)
    for wx, wz in ((w * .22, .75), (-w * .22, h * .66), (w * .22, h * .66)):
        box(x + wx, f - .03, wz, .74, .08, .84, '#6b3f2a'); box(x + wx, f - .06, wz + .08, .58, .06, .68, '#ffd36b' if lit else '#8fd0e8', .012, glow=2.2 if lit else 0); box(x + wx, f - .1, wz + .08, .05, .05, .68, '#6b3f2a', 0); box(x + wx, f - .1, wz + .39, .58, .05, .05, '#6b3f2a', 0)
        box(x + wx, f - .1, wz - .1, .9, .2, .09, '#f3dcae')
def street(night):
    box(0, 4, -.3, 40, 24, .3, '#c9a06a' if not night else '#8a86b8', 0)
    base, stones = ('#c9a06a', ['#d9b581', '#cfa873', '#e2c190', '#c2985f']) if not night else ('#6a6796', ['#7d7aab', '#7471a2', '#8885b6', '#6f6c9c'])
    for c in stones:   # paving, one mesh per colour
        v, f = [], []
        for j in range(26):
            for i in range(30):
                if R.random() < .3 and stones[(i * 7 + j * 3) % 4] == c:
                    x, y, a, b = -7 + i * .48 + (j % 2) * .24, -3.6 + j * .31, .21 * R.uniform(.85, 1), .125; n = len(v); v += [(x + a * math.copysign(abs(math.cos(t)) ** .5, math.cos(t)), y + b * math.copysign(abs(math.sin(t)) ** .5, math.sin(t)), .004) for t in [q / 14 * math.tau for q in range(14)]]; f.append(tuple(range(n, n + 14)))
        v and mesh('stones', v, f, mat(c), 0)
    box(0, 4.55, 0, 40, .9, .12, '#e6cf9d' if not night else '#8f8cbd', .03)
    for (x, w, h, a, b) in ((-7.6, 3.1, 3.4, '#e8a13c', '#4b7f9c'), (-4.2, 3.2, 4.1, '#e2604a', '#5a4a8c'), (-.8, 3.2, 3.3, '#f0c65a', '#c2452f'), (2.6, 3.2, 4.4, '#4fae9a', '#7a3b63'), (6.1, 3.3, 3.6, '#e88aa0', '#3f6f9c')): house(x, 6.2, w, h, a, b, night)
    for x in (-2.6, 3.9): tube(x, 3.6, 0, .06, 2.7, '#2f4858'); tube(x, 3.6, 2.7, .15, .34, '#ffe08a', .2, 6, glow=4 if night else .3); tube(x, 3.6, 3.04, .24, .16, '#2f4858', .02, 6); night and lamp(x, 3.45, 2.85, 260)
    for x, y in ((-3.6, 3.9), (-3.05, 4.15), (4.7, 3.7)): tube(x, y, 0, .29, .74, '#a8623a', .27); [tube(x, y, z, .305, .06, '#4a5560', line=0) for z in (.12, .54)]
    for i in range(3): box(1.0 + i * .62, 4.35, 0, .58, .58, .5, '#c98a4a', turn=.1 * i); 
def desk(x=0, y=0): box(x, y, 0, 2.0, .7, .78, '#a8623a'); box(x, y, .78, 2.2, .86, .08, '#c98a4a')
def barrel(x=0, y=0):
    tube(x, y, 0, .27, .4, '#c2703a', .33, n=40, line=.03); tube(x, y, .4, .33, .4, '#c2703a', .27, n=40, line=.03)
    for z, r in ((.12, .3), (.62, .305)): tube(x, y, z, r, .08, '#4a4f6e', r + (.012 if z < .4 else -.012), n=40, line=0)
    tube(x, y, .795, .22, .012, '#5e2c1c', n=40, line=0)
PROPS = {'desk': desk, 'barrel': barrel, 'crate': lambda x=0, y=0: box(x, y, 0, .7, .7, .6, '#c98a4a'),
 'coins': lambda x=0, y=0: [tube(x + (q := R.random() ** .7 * .42) * math.cos(i * 2.4), y + q * .6 * math.sin(i * 2.4), max(0, (.4 - q) * R.random() * .62), .052, .02, '#f7c52f', line=.007) for i in range(150)]}
def floor(c, w=1.0, d=.62, y0=-6, y1=4, n=9, gap=.022):   # paving with lines that run away from the camera
    v, f = [], []; k = 0
    def strip(a, b, c_, d_): n_ = len(v); v.extend([(a, c_, .003), (b, c_, .003), (b, d_, .003), (a, d_, .003)]); f.append((n_, n_ + 1, n_ + 2, n_ + 3))
    x = -n
    while x < n:
        strip(x, x + gap, y0, y1); y = y0 + (k % 2) * w / 2
        while y < y1:
            strip(x, x + d, y, y + gap)
            if R.random() < .24: mesh('slab', [(x + gap, y + gap, .002), (x + d, y + gap, .002), (x + d, min(y + w, y1), .002), (x + gap, min(y + w, y1), .002)], [(0, 1, 2, 3)], mat(shade(c, R.choice((.9, 1.07)))), 0)
            y += w
        x += d; k += 1
    mesh('floor lines', v, f, mat(shade(c, .62)), 0)
def sign(x, y, z, words, back='#fff3d6', ink_='#c22a35', size=.26):   # a board people can read: one to three words
    lines = words.split('/'); w = max(map(len, lines)) * size * .66 + .24; h = len(lines) * size * 1.02 + .2; box(x, y, z, w, .07, h, back, .03)
    cu = bpy.data.curves.new('words', 'FONT'); cu.body = '\n'.join(lines); cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_line = .85; cu.offset = size * .035; cu.materials.append(mat(ink_)); o = bpy.data.objects.new('words', cu); o.location = (x, y - .045, z + h / 2); o.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(o)
def hills(y, z, c, n=9, high=2.2):   # far layer, paler than everything in front
    for i in range(n): ball(-12 + i * 3 + R.uniform(-.8, .8), y, z, R.uniform(.7, 1.1) * high, c, .8, 0)
def cloud(x, y, z, k=1, c='#ffe9ea'):   # flat drawn cloud, straight bottom
    for i, (a, b, r) in enumerate(((0, .1, .6), (-.8, 0, .4), (.82, 0, .45), (.38, .12, .5), (-.4, .08, .5))): mesh('cloud', [(x + (a + r * math.cos(q / 24 * math.tau)) * k, y - i * .01, z + max(-.22, b + r * math.sin(q / 24 * math.tau)) * k) for q in range(24)], [tuple(range(24))], mat(c, .75), 0)
def yard(night):   # prison yard: pink wall, barred windows, coping stones
    W, D = '#ee8398', '#8f3f78'; wall = lambda *a: setattr(box(*a, W, .03).data.materials[0], 'name', 'w') or None
    box(0, 0, -.3, 60, 40, .3, S.get('ground', '#f4b63f'), 0)
    def bw(x, y, w, d, h, c=W): o = box(x, y, 0, w, d, h, c, .03); o.data.materials[0] = bricks(c)
    floor(S.get('ground', '#f4b63f')); hills(22, .6, '#b48ad8', high=3.0); hills(17, .2, '#9566c2', high=2.3); cloud(.6, 24, 8.4, 1.5); cloud(4.4, 24, 6.6, 1.2); cloud(-5, 24, 9.5, 1.3)
    tube(2.7, 9, 0, .75, 4.1, '#c96a9a', line=.05); tube(2.7, 9, 4.1, 1.0, 1.3, '#5a3fa8', .02, line=.05); box(2.7, 8.22, 3.1, .34, .05, .6, '#ffd76a', .03, glow=.8)
    bw(-5.97, 4.2, 14.06, .5, 3.65); bw(7, 4.2, 12, .4, 1.55); [bw(x, 3.8, .62, .4, h_, '#e2738c') for x, h_ in ((-5.6, 3.2), (.75, 3.2), (4.4, 1.75))]; box(0, 3.9, 0, 26, .14, .24, D)
    for i in range(24): box(-11.5 + i, 4.2, 3.65 if i < 13 else 1.55, .96, .72, .26, '#f7bb9c' if i % 2 else '#f0a88e')
    for x in (-3.9, -1.6):
        box(x, 3.93, 2.45, 1.06, .1, 1.1, D); box(x, 3.88, 2.55, .82, .06, .88, '#2b1c3a', 0); box(x, 3.8, 2.36, 1.16, .24, .12, '#f7c49a')
        for k in range(4): tube(x - .27 + k * .18, 3.82, 2.5, .03, .95, '#6b7698', n=10, line=.012)
    for i in range(26): a, q = R.random() * 6.28, 2.2 + R.random() * 2.4; y = 1.4 + q * .5 * math.sin(a); y > .5 and i % 3 == 0 and ball(math.cos(a) * q * 1.4, y + .9, .0, R.uniform(.07, .13), R.choice(['#a9b4cf', '#c3cbe0', '#9aa3c8']), .8, .014)
    for i, (x, y) in enumerate(((3.1, 2.9), (3.55, 3.2))): tube(x, y, 0, .3, .8, '#d9813f', .27); tube(x, y, .16, .315, .07, '#4a4f6e', line=0); tube(x, y, .56, .31, .07, '#4a4f6e', line=0)
    sign(-.36, 3.9, 1.95, S.get('sign', 'NO/ESCAPE'), size=.25)
def wall(x, y, w, d, h, c, z=0, brick=False): o = box(x, y, z, w, d, h, c, .03); brick and o.data.materials.__setitem__(0, bricks(c, shade(c, .55))); return o
def window(x, y, z, w=1.0, h=1.1, bars=0, sky='#bfe6ff', frame='#8a5a34', glow=1.4):   # on a wall that faces the camera, y = the wall's front
    box(x, y - .02, z - .08, w + .22, .1, h + .16, frame); box(x, y - .07, z, w, .05, h, sky, 0, glow=glow)
    if bars: [tube(x - w / 2 + w * (i + .5) / bars, y - .13, z, .028, h, '#4a4f6e', n=10, line=.01) for i in range(bars)]
    else: box(x, y - .1, z, .05, .04, h, frame, 0); box(x, y - .1, z + h / 2, w, .04, .05, frame, 0)
    box(x, y - .12, z - .14, w + .34, .24, .09, shade(frame, 1.15))
def door(x, y, w=1.0, h=2.05, c='#a8623a', frame='#6b3f2a', open_=False, out='#bfe6ff'):
    box(x, y - .03, 0, w + .24, .12, h + .14, frame); box(x, y - .08, 0, w, .06, h, out if open_ else c, 0, glow=1.6 if open_ else 0)
    if not open_: [box(x - w / 2 + w * i / 4, y - .115, .02, .018, .02, h - .04, shade(c, .6), 0) for i in range(1, 4)]; [box(x, y - .12, z, w - .06, .03, .1, '#4a4f6e', 0) for z in (.35, h - .45)]; ball(x + w * .36, y - .17, h * .47, .05, '#f2c14b', line=.01)
def room(wall_c='#8fb8a8', floor_c='#b07848', w=6.4, deep=3.4, high=3.3, brick=False, beams=None, skirt=None):   # three walls and a floor; furnish it with the helpers
    box(0, 0, -.3, w + 1, 30, .3, floor_c, 0); floor(floor_c, 1.6, .34, -6, deep, 5, .016); wall(0, deep + .1, w + .4, .2, high, wall_c, brick=brick)
    for sd in (-1, 1): wall(sd * (w / 2 + .1), 0, .2, deep * 2 + .2, high, shade(wall_c, .86), brick=brick)
    box(0, deep - .04, 0, w, .08, .22, skirt or shade(wall_c, .6)); box(0, 1, high, w + .4, 7, .2, shade(wall_c, .5), 0)
    if beams: [box(0, y, high - .24, w, .24, .24, beams) for y in (.4, 2.2)]
def shelf(x, y, z, w=1.4, things=('#e8333f', '#2f9e8f', '#ffd04a', '#5a4a8c')):
    box(x, y, z, w, .3, .06, '#8a5a34')
    for i in range(int(w / .2)): h = R.uniform(.2, .34); tube(x - w / 2 + .12 + i * .2, y, z + .06, .06, h, R.choice(things), .045, 12, .012)
def cell(night):
    room('#b9a0c8', '#a8876a', 5.0, 3.0, 3.4, brick=True); window(-.9, 2.98, 1.75, .95, 1.0, 5, '#2b3480' if night else '#cfeaff', '#6b5b86'); box(1.35, 2.35, .42, 1.9, .8, .12, '#8a5a34'); [box(1.35 + a, 2.35 + b, 0, .1, .1, .42, '#6b3f2a') for a in (-.85, .85) for b in (-.3, .3)]; box(1.35, 2.35, .54, 1.8, .74, .16, '#e8e0f2'); box(2.0, 2.4, .7, .42, .6, .14, '#ffffff'); tube(-2.0, 2.4, 0, .2, .42, '#7f88a8', .24)
    for i in range(12): box(-.35 + (i % 5) * .14, 2.975, 1.0 + (i // 5) * .3, .025, .02, .2, '#5b4a72', 0, lean=.9 if i % 5 == 4 else 0)
    not night and lamp(-.9, 1.7, 2.3, 60, '#ffe9c0', .3)
def office(night):
    room('#7fb0a4', '#a86a42', 6.6, 3.4, 3.4); window(-1.7, 3.38, 1.35, 1.2, 1.3, 0, '#2b3480' if night else '#cfeaff'); desk(.9, 1.7); box(.6, 1.6, .86, .5, .36, .05, '#ffffff', .012, .1); box(1.5, 1.65, .86, .34, .3, .32, '#e8333f', .015); [box(1.5, 1.65, 1.18 + i * .06, .36, .3, .055, c, .01, .1 * i) for i, c in enumerate(('#ffd04a', '#5a4a8c', '#2f9e8f'))]
    box(.9, 3.36, 1.55, .92, .07, 1.15, '#c98a2c'); box(.9, 3.31, 1.63, .74, .04, .98, '#5a4a8c', .01); tube(2.55, 2.6, 0, .28, 1.0, '#3d6f66', n=4); box(2.6, 2.9, 0, .7, .6, 1.5, '#5b7f95'); [box(2.6, 2.58, .12 + i * .46, .58, .04, .38, '#6f95ab', .012) for i in range(3)]; sign(-.2, 3.36, 2.55, S.get('sign', 'OFFICE'), size=.2); lamp(.9, 1.2, 2.7, 130, '#ffe0b0', .3)
def cellar(night):
    room('#7d6a86', '#7a6a78', 6.2, 3.2, 3.0, brick=True, beams='#5a3826'); door(-1.7, 3.18)
    for x, y, r in ((1.5, 2.2, .85), (2.7, 1.2, .7), (.2, 2.6, .5)): [(tube(x, y, a * r, q * r, .9 * r, '#a8562e', w_ * r, 40, .03)) for a, q, w_ in ((0, .8, 1), (.9, 1, .8))]; [tube(x, y, z * r, q * r, .1 * r, '#3f3a52', q * r, 40, 0) for z, q in ((.28, .9), (1.42, .91))]
    lamp(0, 1.0, 2.2, 190, '#ffb45e', .15); tube(0, 1.0, 2.25, .11, .26, '#ffd98a', .11, 6, glow=5); tube(0, 1.0, 2.51, .2, .12, '#2f2a3c', .03, 6); tube(0, 1.0, 2.6, .012, .4, '#2f2a3c', n=6, line=0)
def field(night):   # open country with a road
    g = '#5f9a4a' if not night else '#3f5f78'; box(0, 14, -.3, 80, 60, .3, g, 0); hills(20, -.4, '#8fb8c8' if not night else '#3b4488', high=3.2); hills(14, -.5, '#74a860' if not night else '#35506e', high=2.0)
    mesh('road', [(-1.6, -8, .004), (1.6, -8, .004), (.9, 12, .004), (-.3, 12, .004)], [(0, 1, 2, 3)], mat('#d8b07a' if not night else '#6f6b94'), 0)
    if not night: cloud(-1.6, 26, 8.5, 1.3); cloud(3.6, 26, 10.6, 1.0)
    for i in range(16): y = R.uniform(-1.5, 8); ball((1.66 - y * .06) * R.choice((-1, 1)) + .1, y, .02, R.uniform(.05, .12), R.choice(['#c9c2b8', '#a9a4a8', '#ddd6cc']), .75, .014)
    for i in range(7): y = -3 + i * 1.5; mesh('rut', [(-.75 + .05 * i, y, .006), (-.66 + .05 * i, y, .006), (-.64 + .05 * i, y + 1.1, .006), (-.72 + .05 * i, y + 1.1, .006)], [(0, 1, 2, 3)], mat('#b98f5c' if not night else '#5c5880'), 0); mesh('rut', [(.72 - .03 * i, y + .3, .006), (.81 - .03 * i, y + .3, .006), (.77 - .03 * i, y + 1.4, .006), (.69 - .03 * i, y + 1.4, .006)], [(0, 1, 2, 3)], mat('#b98f5c' if not night else '#5c5880'), 0)
    sign(1.35, 2.5, .75, S.get('sign', 'TOWN'), size=.17); box(1.35, 2.53, 0, .07, .07, .8, '#8a5a34', .014)
    v, f = [], []
    for i in range(1500):
        x, y = R.uniform(-8, 8), R.uniform(-1.5, 9)
        if abs(x - .1) < 1.6 - y * .06: continue
        h = R.uniform(.08, .24); a = R.uniform(-.05, .05); n = len(v); v += [(x - .02, y, 0), (x + .02, y, 0), (x + a, y, h)]; f.append((n, n + 1, n + 2))
    mesh('grass', v, f, mat(shade(g, 1.22)), 0)
    for x, y, k in ((-2.0, 4.6, 1.25), (2.5, 6.0, 1.35), (-4.6, 7.0, 1.7), (4.9, 4.4, 1.2)): tree(x, y, k, night)
    for i in range(9): x = 2.2 + i * .75; box(x, 2.9, 0, .1, .1, .8, '#a8743f', .018); i < 8 and [box(x + .37, 2.87, z, .75, .05, .1, '#c08a4c', .012) for z in (.3, .6)]
def tree(x, y, k=1., night=False):
    tube(x, y, 0, .2 * k, 1.5 * k, '#7a4a34', .13 * k, 14, .03); g = '#3f8f4a' if not night else '#2f5f72'
    for a, b, z, r in ((0, 0, 2.1, .75), (-.55, .1, 1.75, .52), (.55, .1, 1.8, .55), (.1, -.3, 1.7, .5), (-.1, .2, 2.6, .5)): ball(x + a * k, y + b * k, z * k, r * k, shade(g, R.uniform(.9, 1.15)), .85, .035)
PROPS.update(tree=tree, shelf=lambda x=0, y=0: shelf(x, y, 1.4), rock=lambda x=0, y=0: (ball(x, y, .16, .36, '#a9b4cf', .75, .03), ball(x + .34, y + .1, .07, .18, '#c3cbe0', .8, .02)), plank=lambda x=0, y=0: [box(x + .04 * i, y, i * .07, 1.6, .24, .06, '#c98a4a' if i % 2 else '#b5763c', .012, .06 * i) for i in range(4)])
PLACES = {'street': street, 'yard': yard, 'cell': cell, 'office': office, 'cellar': cellar, 'field': field}
HERE = os.path.dirname(os.path.abspath(__file__)); REAL = S.get('look', PLAN.get('look', 'real')) == 'real'
DRAWN = []; MOVED = []
def drawn(x, y, draw): DRAWN.append((x, y, draw, MOVED[-1] if MOVED else None))   # a flat prop inked like the people: draw(g) gets a Draw board (heads.py), 0,0 on the floor, up is minus, 395 = one metre
if REAL: exec(compile(open(os.path.join(HERE, 'real.py'), encoding='utf-8').read(), 'real.py', 'exec'))
own = os.path.join(PLAN.get('_dir') or os.path.dirname(os.path.abspath(A[0])), 'places.py')   # this Short's own places and props, written by Claude next to the plan
if os.path.exists(own):
    src = open(own, 'rb').read()
    try: src = src.decode('utf-16' if src[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
    except UnicodeDecodeError: src = src.decode('cp1252')
    exec(compile(src.replace('\r\n', '\n'), own, 'exec'))
for kind, name, have in [('place', S['place'], PLACES)] + [('prop', p['what'], PROPS) for p in S.get('props', [])]:
    if name not in have: sys.exit(f'there is no {kind} called "{name}". Ready: {", ".join(have)}. Or write it in places.py')
night = S.get('time') == 'night'; PLACES[S['place']](night)
for q in S.get('blocks', []): box(*q, '#8f3f78', 0)   # things out of frame that throw a shadow
for p in S.get('props', []):   # everything a prop is made of hangs on one handle, so it can drop, slide, tip or appear
    had = set(sc.collection.objects); h_ = bpy.data.objects.new('handle', None); h_.location = (*p['at'], 0); MOVED.append((p, h_)); PROPS[p['what']](*p['at']); new = [o for o in sc.collection.objects if o not in had and o.parent is None]; sc.collection.objects.link(h_)
    for o in new: o.parent = h_; o.matrix_parent_inverse = Matrix.Translation(h_.location).inverted()

# ---------- light and sky
def world(top, low, amb, power):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; n = w.node_tree; r, g, s, q, lp, mx = (n.nodes.new('ShaderNode' + x) for x in ('ValToRGB', 'TexCoord', 'SeparateXYZ', 'Background', 'LightPath', 'MixShader')); r.color_ramp.elements[0].color = (*rgb(low), 1); r.color_ramp.elements[1].color = (*rgb(top), 1); r.color_ramp.elements[1].position = .55; b = n.nodes['Background']; b.inputs[0].default_value = (*rgb(amb), 1); b.inputs[1].default_value = power
    for a, z in ((g.outputs['Generated'], s.inputs[0]), (s.outputs[2], r.inputs[0]), (r.outputs[0], q.inputs[0]), (lp.outputs['Is Camera Ray'], mx.inputs[0]), (b.outputs[0], mx.inputs[1]), (q.outputs[0], mx.inputs[2]), (mx.outputs[0], n.nodes['World Output'].inputs[0])): n.links.new(a, z)
#           sky top, sky low, colour of the shadows and how strong, sun colour, strength, where it comes from (x right, y away, z up)
SKY = {'day': ('#2f7fd8', '#bfe0f2', '#9a86ee', .62, '#fff0d0', 5.6, (.45, -.6, .74)), 'late': ('#4a3aa8', '#f59a8a', '#8c74e4', .8, '#ffc08e', 6.4, (-.62, -.62, .46)), 'sunset': ('#4a2f8c', '#ff9a5a', '#9a62d0', .6, '#ff9a50', 5.8, (-.8, -.5, .3)), 'night': ('#141c5c', '#4a55b0', '#6a74e0', .85, '#b4c6ff', 2.2, (-.5, -.4, .7))}
t, lo, am, pw, sc_c, se, sd_ = SKY[S.get('time', 'day')]; world(t, lo, am, pw); l = bpy.data.lights.new('sun', 'SUN'); l.energy = se; l.color = rgb(sc_c); l.angle = .02; so = bpy.data.objects.new('sun', l); so.rotation_euler = Vector(sd_).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(so)
if REAL: real_sky(S.get('time', 'day'))
elif S.get('time', 'day') != 'night':
    for i in range(7):
        x, z = -16 + i * 5.4 + R.uniform(-1, 1), R.uniform(8.5, 13)
        if S['place'] != 'yard': cloud(x, 26, z, R.uniform(1.3, 1.9), '#fff6ee')

exec(compile(open(os.path.join(HERE, 'acting.py'), encoding='utf-8').read(), 'acting.py', 'exec'))   # who they are and how they move; shared with the engine
PEOPLE = []
for c in S.get('cast', []): me = bpy.data.meshes.new(c['who']); o = bpy.data.objects.new(c['who'], me); sc.collection.objects.link(o); PEOPLE.append((c, o))

# ---------- effects: [time, kind, [x, y, z]]   kinds: dust sparks chips puff coins drops
FX = [(k, bpy.data.objects.new('fx', bpy.data.meshes.new('fx'))) for k in S.get('fx', []) if k[1] != 'shake'] 
for k, o in FX: sc.collection.objects.link(o); o.visible_shadow = False
def effect(k, t):
    pen = Pen(); a = t - k[0]; r = random.Random(f'{k[0]}{k[1]}'); kind = k[1]
    if kind in ('dust', 'puff') and 0 <= a < .85:
        for i in range(26 if REAL else 0):   # soft see-through dust
            g = r.uniform(0, math.pi) if kind == 'dust' else r.uniform(0, math.tau); sp = r.uniform(.15, .7); u = 1 - (1 - a / .85) ** 3; z = r.uniform(.07, .17) * (.6 + .9 * u); x, y = math.cos(g) * (.1 + sp * u), math.sin(g) * sp * u * .55 + z * .45; c = rgb(r.choice(['#d8c6ab', '#c9b698', '#e8dac4'])); n = len(pen.v); al = .5 * (1 - a / .85) ** 1.3
            pen.v += [(x, y, .001 * i)] + [(x + z * math.cos(q / 18 * math.tau), y + z * .85 * math.sin(q / 18 * math.tau), .001 * i) for q in range(18)]; pen.c += [(*c, al)] + [(*c, 0)] * 18; pen.f += [(n, n + 1 + q, n + 1 + (q + 1) % 18) for q in range(18)]
        for i in range(0 if REAL else 16 if kind == 'dust' else 10):
            g = r.uniform(0, math.pi) if kind == 'dust' else r.uniform(0, math.tau); sp = r.uniform(.25, .6); u = 1 - (1 - a / .85) ** 3; z = r.uniform(.035, .085) * (1 + .6 * u) * max(0, 1 - (a / .85) ** 3); z > .012 and pen.fill(oval(math.cos(g) * (.12 + sp * u), math.sin(g) * sp * u * .5 + z * .5, z, z * .85, 16), r.choice(['#cdb79c', '#bda688', '#dccbb2']))
    elif kind == 'sparks' and 0 <= a < .3:
        for i in range(9): g = r.uniform(0, math.tau); d = .06 + r.uniform(.25, .5) * (a / .3) ** .5; L = .13 * (1 - a / .3); pen.line([(math.cos(g) * d, math.sin(g) * d), (math.cos(g) * (d + L), math.sin(g) * (d + L))], .026, r.choice(['#ffe14a', '#fff6c0', '#ffb52e']), taper=True)
    elif kind == 'blast' and 0 <= a < 1.3:   # a wall breaking: big bits thrown at us
        for i in range(26):
            vx, vy = r.uniform(-2.6, 2.6), r.uniform(.4, 3.4); x, y = vx * a, r.uniform(-.5, .7) + vy * a - 4.6 * a * a; z = r.uniform(.05, .15); w = a * r.uniform(3, 8)
            if y > -k[2][2]: pen.shape([(x + z * q * math.cos(w + b), y + z * q * math.sin(w + b)) for b, q in ((0, 1), (1.3, .85), (2.5, 1.1), (3.9, .9), (5.1, 1.05))], shade(k[3] if len(k) > 3 else '#b4c6d2', r.uniform(.82, 1.12)), .012)
    elif kind in ('chips', 'coins', 'drops') and 0 <= a < 1.1:
        for i in range(9):
            vx, vy = r.uniform(-1.1, 1.1), r.uniform(1.2, 2.6); x, y = vx * a, vy * a - 4.2 * a * a; z = r.uniform(.03, .055)
            if y > -k[2][2]: w = a * r.uniform(4, 9); pen.shape([(x + z * q * math.cos(w + b), y + z * q * math.sin(w + b)) for b, q in ((0, 1), (1.7, .8), (3.1, 1.1), (4.6, .7))] if kind == 'chips' else oval(x, y, z, z * (.9 if kind == 'coins' else 1.3), 12), k[3] if len(k) > 3 else dict(chips='#a9b4cf', coins='#f7c52f', drops='#7cc8f2')[kind], .009)
    return pen

# ---------- camera: [time, size, who/prop or [x,y,z]] = be there at that time, then hold
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.angle = math.radians(38); cd.dof.use_dof = True; cd.dof.aperture_fstop = 2.2
def camera(t):
    eye, at, d, lens, roll = view(t); eye, at = Vector(eye), Vector(at); cd.angle = math.radians(lens); cam.location = eye; qt = (at - eye).to_track_quat('-Z', 'Y'); cd.dof.focus_distance = d
    rt = qt @ Vector((1, 0, 0)); rt.z = 0; rt.normalize(); cam.rotation_euler = (qt @ Quaternion((0, 0, 1), math.radians(roll))).to_euler(); return rt, Vector((0, 0, 1)), Vector((rt.y, -rt.x, 0))   # people stand upright and turn to face us
FEET = {}   # soft dark patch on the floor under each person
def patch(k, i):
    m = MATS.get('patch')
    if not m: m = MATS['patch'] = bpy.data.materials.new('patch'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rgb('#2a1060'), 1); b.inputs['Specular IOR Level'].default_value = 0; b.inputs['Alpha'].default_value = .13; m.surface_render_method = 'BLENDED'
    o = mesh('patch', [(.36 * k * math.cos(q / 28 * math.tau), .15 * k * math.sin(q / 28 * math.tau), .006 + i * .0015) for q in range(28)], [tuple(range(28))], m, 0); o.visible_shadow = False; return o
for c, o in PEOPLE: FEET[o.name] = [patch(1 - i * .17, i) for i in range(5)]
TWIN = {}; FLAT = []
def props(t, rt):   # drop: [lands at, from how high], slide: [from, to, x0, x1], tip: [time, degrees, seconds], show: [from, to]
    for o in FLAT: o.rotation_euler = (0, 0, math.atan2(rt.y, rt.x))
    for p, h in MOVED:
        z, sq, off = 0, 0, bool(p.get('show') and not p['show'][0] <= t < p['show'][1])
        if p.get('drop'):
            a, up = p['drop'][:2]; T_ = max(.12, .3 * up ** .5); u = (t - a + T_) / T_; off = off or u < 0; z = up * (1 - u * u) if u < 1 else 0; f = t - a; sq = .22 * math.exp(-9 * f) * math.cos(26 * f) if f >= 0 else -.06
        x, y = p['at']
        if p.get('slide'): a, b, x0, x1 = p['slide'][:4]; u = ease((t - a) / (b - a)); x = x0 + (x1 - x0) * u
        if sq:   # it squashes onto whatever it landed on, not onto the floor
            if 'foot' not in p: bpy.context.view_layer.update(); hz = h.matrix_world.inverted(); p['foot'] = min([(hz @ o.matrix_world @ Vector(c)).z for o in h.children_recursive for c in o.bound_box] or [0])
            z += p['foot'] * sq
        h.location = (x, y, z + p.get('z', 0)); h.scale = (1 + sq * .7, 1 + sq * .7, 1 - sq)
        if p.get('tip'): a, dg, T_ = p['tip']; h.rotation_euler = (0, math.radians(dg) * min(1, max(0, (t - a) / T_)) ** 2, 0)
        for o in h.children_recursive: o.hide_render = off
def pose(t):
    rt, up, bk = camera(t); props(t, rt)
    for c, o in PEOPLE:
        off = c.get('show') and not c['show'][0] <= t < c['show'][1]
        for w in (o, TWIN.get(o.name), *FEET[o.name]):
            if w: w.hide_render = bool(off)
        pen = Pen(); me_ = Pen(); nx, ny = person(me_, c, t); x, y = where(c, t); b = Vector((x, y, 0)); me = o.data
        if c.get('chain') and t >= (c['chain'] + [0])[3]:   # links from a point in the place to his neck
            A = Vector(c['chain'][:3]) - b; a = (A @ rt, A @ up, A @ bk); n = 17; pen.z = -.02
            for i in range(n):
                k = (i + .5) / n; pen.lift = a[2] * (1 - k); px, py = a[0] + (nx - a[0]) * k, a[1] + (ny - a[1]) * k - .22 * math.sin(k * math.pi); an = math.atan2(ny - a[1], nx - a[0]) - .22 * math.cos(k * math.pi); L = math.dist(a[:2], (nx, ny)) / n * .72; H = .042 if i % 2 else .018
                q = [(px + u * L * math.cos(an) - v * H * math.sin(an), py + u * L * math.sin(an) + v * H * math.cos(an)) for u, v in oval(0, 0, 1, 1, 14)]; pen.line(q, .036, INK, closed=True); pen.line(q, .019, '#7d8590' if REAL else '#dfe4f2', closed=True); REAL and pen.line([(u - .003, v + .004) for u, v in q[1:7]], .006, '#eef1f5')
            pen.lift = 0; pen.z = 0
        n = len(pen.v); pen.v += me_.v; pen.c += me_.c; pen.f += [tuple(i + n for i in q) for q in me_.f]
        for q in FEET[o.name]: q.location = (x, y, 0)
        paint(me, pen, b, rt, up, bk); o.visible_shadow = False   # a twin just behind him throws the shadow, so his own ink lines never shade his face
        if o.name not in TWIN: w = TWIN[o.name] = bpy.data.objects.new(o.name + ' shadow', me); w.visible_camera = False; sc.collection.objects.link(w)
        TWIN[o.name].location = bk * -.12
    for k, o in FX: paint(o.data, effect(k, t), Vector(k[2]), rt, up, bk, REAL and k[1] in ('dust', 'puff'))
def soft():
    if 'soft' not in MATS:
        m = MATS['soft'] = bpy.data.materials.new('soft'); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); a, e, t, x, o = (n.nodes.new('ShaderNode' + q) for q in ('VertexColor', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial')); a.layer_name = 'c'; m.surface_render_method = 'BLENDED'; e.inputs[1].default_value = .9 if S.get('time') != 'night' else .4
        for p, q in ((a.outputs[0], e.inputs[0]), (a.outputs[1], x.inputs[0]), (t.outputs[0], x.inputs[1]), (e.outputs[0], x.inputs[2]), (x.outputs[0], o.inputs[0])): n.links.new(p, q)
    return MATS['soft']
def paint(me, pen, b, rt, up, bk, see_through=False):
    if 1:
        me.clear_geometry(); me.from_pydata([b + rt * u + up * v + bk * w for u, v, w in pen.v], [], pen.f); at = me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', [k for q in pen.c for k in q]); me.materials.clear(); me.materials.append(soft() if see_through else people()); me.update()

for x, y, draw, own_ in DRAWN:
    pen = Pen(); HS[0] = 1; draw(Draw(pen, lambda u, v: (u * U, -v * U))); me = bpy.data.meshes.new('drawn'); o = bpy.data.objects.new('drawn', me); sc.collection.objects.link(o); paint(me, pen, Vector((0, 0, 0)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, -1, 0))); o.location = (x, y, 0); FLAT.append(o)
    if own_: o.parent = own_[1]; o.location = (x - own_[0]['at'][0], y - own_[0]['at'][1], 0)

# ---------- render
r = sc.render; r.resolution_x, r.resolution_y = PLAN.get('size', [1080, 1920]); r.resolution_percentage = int(opt('--scale', 100)); r.use_persistent_data = True; sc.view_settings.view_transform = 'Standard'
if '--still' not in sys.argv:   # video
    r.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.seed = 0
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'METAL', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); on = [d for d in p.devices if d.type == kind]
        if on:
            for d in p.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; break
else:   # stills and movement sheets
    r.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in r.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'; sc.eevee.taa_render_samples = int(opt('--samples', 12)); sc.eevee.use_raytracing = False
os.makedirs(OUT, exist_ok=True)
def cut_off(t):   # says when the camera slices somebody's head
    from bpy_extras.object_utils import world_to_camera_view as see
    sc.render.resolution_percentage and bpy.context.view_layer.update()
    for c, _ in PEOPLE:
        x, y = where(c, t); z = 1.52 * PLAN['cast'][c['who']].get('height', 1); q = [see(sc, cam, Vector((x + a, y, z + b))) for a, b in ((-.22, 0), (.22, 0), (0, .2))]
        if q[0].z < 0 or q[1].x < 0 or q[0].x > 1: continue
        if q[0].x < -.02 or q[1].x > 1.02 or q[2].y > 1.03: print('NOTE', SID, f'{t:.1f} s: {c["who"]} is cut off by the', 'left edge' if q[0].x < -.02 else 'right edge' if q[1].x > 1.02 else 'top')
ids = [s['id'] for s in PLAN['scenes']]; after = PLAN['scenes'][ids.index(SID) + 1] if SID != ids[-1] else {}; N = round((S.get('start', 0) + S['dur']) * FPS) - round(S.get('start', 0) * FPS) + after.get('blend', 0); at = opt('--at'); frames = [round(float(x) * FPS) for x in at.split(',')] if at else range(0, N, int(opt('--every', 1))); T = []
def swap(a, b):   # a virus scanner can hold a new picture for a moment
    for k in range(40):
        try: return os.replace(a, b)
        except PermissionError:
            if k == 39: raise
            time.sleep(.15)
for f in frames:
    fn = os.path.join(os.path.abspath(OUT), f'{f:05d}.png')
    if os.path.exists(fn) and not at: continue
    a = time.time(); pose(f / FPS); at and cut_off(f / FPS); r.filepath = fn[:-4] + '.part.png'; bpy.ops.render.render(write_still=True); swap(r.filepath, fn); T.append(time.time() - a)
print('TIME', SID, len(T), 'frames', round(sum(T), 1), 's', 'typical', round(sorted(T)[len(T) // 2], 2) if T else 0)
