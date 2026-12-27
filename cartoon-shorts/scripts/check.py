#!/usr/bin/env python3
"""check.py script.txt | PROJECT folder [--fit]   finds the mistakes that make these Shorts boring. FAIL = fix it, NOTE = look at it.
--fit moves and widens the cameras in plan.json until nobody is cut by the edge."""
import json, math, os, re, sys

def script(text):
    out, words = [], re.findall(r"[\w'’]+", text)
    sents = [s.strip() for s in re.split(r'(?<=[.!?])["”]?\s+', text.strip()) if s.strip()]
    n = len(words)
    if not 170 <= n <= 270: out.append(('FAIL', f'{n} words, aim for 200 to 250'))
    if re.match(r'\W*(did you know|in \d{4}|have you ever|imagine|meet )', text, re.I): out.append(('FAIL', 'starts with an intro, start with the act'))
    if len(re.findall(r'\w+', sents[0])) > 20: out.append(('NOTE', 'first line is long, aim for about 12 words'))
    if not re.search(r'\byou see\b', text, re.I): out.append(('NOTE', 'no "You see," turn'))
    if re.search(r'\b(subscribe|follow for|like and|comment below)\b', text, re.I): out.append(('FAIL', 'has a call to action, end on the answer'))
    if not re.search(r'["“]', text): out.append(('NOTE', 'nobody speaks, give the voice a line in quotes'))
    for a, b in zip(sents, sents[1:]):
        x, y = a.split()[0].lower(), b.split()[0].lower()
        if x == y and x not in ('he', 'the', 'a'): out.append(('NOTE', f'two lines in a row start with "{x}"'))
    return out

def plan(p):
    out, last = [], None
    faces = 0
    for i, s in enumerate(p['scenes']):
        w, d = s.get('id', i), s['dur']
        for c in s.get('cast', []):
            f = c.get('face', [])
            faces += len(f)
            seen = c.get('show', [0, d]); here = min(d, seen[1]) - max(0, seen[0])   # somebody has to react, the others may just watch
            if here >= 3 and len(f) < 2 and not c.get('extra'): out.append(('NOTE', f'{w}: {c["who"]} keeps one face for {here:.1f} s, fine if he only stands guard'))
            for a, b in zip(f, f[1:]):
                if b[0] - a[0] < .35: out.append(('NOTE', f'{w}: {c["who"]} changes face after {b[0]-a[0]:.2f} s, hard to read'))
        cam = s.get('camera', [])
        if d >= 2 and all(len(c.get('face', [])) < 2 for c in s.get('cast', [])): out.append(('FAIL', f'{w}: nobody reacts, every face stays the same for {d:.1f} s'))
        moves = [k[0] for k in cam]
        for a, b in zip(moves, moves[1:]):
            if b - a < 1.2 and b < d and not s.get('flow'): out.append(('NOTE', f'{w}: the camera moves again after {b - a:.1f} s, let the picture rest'))
        if len(cam) > max(2, round(d / 1.8)) and not s.get('flow'): out.append(('FAIL', f'{w}: {len(cam)} framings in {d:.1f} s that each stop and start. Add "flow": true so it is one flight, or use fewer'))
        if s.get('flow') and len(cam) > d / .6: out.append(('FAIL', f'{w}: {len(cam)} framings in {d:.1f} s, too many to follow even in one flight'))
        if not cam: out.append(('FAIL', f'{w}: no camera'))
        if d > 5 and len(cam) < 2: out.append(('NOTE', f'{w}: one framing for {d:.1f} s, give it one slow move'))
        if not any(c.get(k) for c in s.get('cast', []) for k in ('walk', 'slide', 'ride', 'hop', 'leap', 'do', 'spin', 'fall', 'turns', 'swing')) and not any(q.get(k) for q in s.get('props', []) for k in ('drop', 'slide', 'tip', 'show')): out.append(('FAIL', f'{w}: nothing happens, they only change faces'))
        if cam and not any(len(k) > 3 and abs(k[3].get('side', 0)) >= 8 for k in cam): out.append(('NOTE', f'{w}: the camera is straight on the whole time, give it a side'))
        if s['place'] == last and len(p['scenes']) > 3: out.append(('NOTE', f'{w}: same place as the scene before'))
        last = s['place']
    long = sum(s['dur'] for s in p['scenes']) / max(1, len(p['scenes']))
    if len(p['scenes']) > 5 and long < 2.6: out.append(('FAIL', f'a new scene every {long:.1f} s, aim for 3 to 4: join lines that happen in the same place'))
    if len(p['scenes']) > 5 and len({s['place'] for s in p['scenes']}) < 4: out.append(('FAIL', 'fewer than four places'))
    return out

def lively(p):   # is anything really moving? Measured from the camera and the hands and feet, not from the plan's words
    import act
    out = []; dead = total = 0
    for s in p['scenes']:
        g = act.load(p, s['id']); n = max(2, int(s['dur'] / .2)); cam, body = [], []
        T = [s['dur'] * i / n for i in range(n + 1)]; V = [g['view'](t) for t in T]
        def spots(c, t):   # hands, lean and place, in metres
            q = g['keyed'](c.get('pose', [[0, 'stand']]), t, g['POSES'])
            if hasattr(g.get('doing'), '__call__'): g['doing'](c, t, q)
            x, y = g['where'](c, t); z = g['height'](c, t) + (.2 if any(0 < t - h < .42 for h in c.get('hop', [])) else 0); sw = g['swinging'](c, t) or 0
            return [x, y, z, q['ls'] / 160, q['le'] / 200, q['rs'] / 160, q['re'] / 200, sw / 160]
        for a, b, u, v in zip(T, T[1:], V, V[1:]):
            h = 2 * u[2] * math.tan(math.radians(u[3] / 2)); cam.append((math.dist(u[0], v[0]) * .5 + math.dist(u[1], v[1])) / h / (b - a))
            body.append(max([math.dist(spots(c, a), spots(c, b)) / (b - a) for c in s.get('cast', []) if not c.get('show') or c['show'][0] <= a < c['show'][1]] + [1 if any(t0 < b and t1 > a for q in s.get('props', []) for k in ('slide', 'drive') if q.get(k) for t0, t1 in [(q[k][0], q[k][1]) if not isinstance(q[k][0], list) else (q[k][0][0], q[k][-1][1])]) or any(q.get('drop') and q['drop'][0] - .45 < b and q['drop'][0] + .1 > a for q in s.get('props', [])) else 0]))
        rel = []   # the same, seen from whoever it follows: a camera riding along with somebody is at rest
        for a, b, u, v in zip(T, T[1:], V, V[1:]):
            h = 2 * u[2] * math.tan(math.radians(u[3] / 2)); go = [y - x for x, y in zip(u[1], v[1])]; arm = [(v[0][i] - v[1][i]) - (u[0][i] - u[1][i]) for i in range(3)]
            on = [[0, 0]] + [[g['where'](c, b)[i] - g['where'](c, a)[i] for i in (0, 1)] for c in s.get('cast', [])]
            rel.append((min(math.hypot(go[0] - m[0], go[1] - m[1], go[2]) for m in on) + .5 * math.hypot(*arm)) / h / (b - a))
        rest = sum(x < .16 for x in rel) / n; shakes = sum(e[1] == 'shake' for e in s.get('fx', []))
        if s['dur'] > 3 and s.get('flow') and rest < .35: out.append(('FAIL', f'{s["id"]}: the camera never lands (calm {rest * 100:.0f}% of the time). One or two big moves, and a "hold" after each'))
        if s['dur'] > 3 and max(rel) < .45: out.append(('NOTE', f'{s["id"]}: no big camera move, fine once in a while'))
        if shakes > 2: out.append(('FAIL', f'{s["id"]}: {shakes} shakes, keep the one or two real impacts'))
        c, still = sum(cam) / n, sum(x < .06 and y < .25 for x, y in zip(cam, body)) / n; busy = sum(y >= .25 for y in body) / n; dead += still * s['dur']; total += s['dur']
        if c < .10: out.append(('FAIL', f'{s["id"]}: the camera hardly moves ({c:.2f} pictures a second, aim for .15 to .6). Let it travel with somebody or fly from one thing to the next'))
        if busy < .35: out.append(('FAIL', f'{s["id"]}: people only move {busy * 100:.0f}% of the time. Give them the verb: run, leap, swing, ride, get knocked over'))
        elif still > .3: out.append(('NOTE', f'{s["id"]}: {still * 100:.0f}% of it is frozen'))
    if total and dead / total > .15: out.append(('FAIL', f'{dead / total * 100:.0f}% of the Short has nothing moving, stay under 15%'))
    return out

def seen(g, s, t):   # everybody who stands still in the picture at t: (who, left edge, right edge), -1 and 1 are the edges of the picture
    eye, at, d, lens, roll = g['view'](t); f = [a - b for a, b in zip(at, eye)]; L = math.hypot(*f); f = [v / L for v in f]; q = math.hypot(f[0], f[1]); r = (f[1] / q, -f[0] / q); half = math.tan(math.radians(lens / 2)) * 9 / 16; out = []
    for c in s.get('cast', []):
        a, b = c.get('show', [0, 1e9])
        if c.get('extra') or not a + .1 <= t < b or any(m[1] - .05 <= t < m[2] + .05 or t < m[1] and abs(m[3]) > 1.6 for m in g['moves'](c)): continue
        x, y = g['where'](c, t); k = g['PLAN']['cast'][c['who']]; z = 1.45 * k.get('height', 1); w = .41 * k.get('head', 1); lo, hi = x - w * r[0], x + w * r[0]
        if c.get('fall') and t > c['fall'][0] + .2: z = .3; lo, hi = (x - .1, x + 1.85) if c['fall'][1] > 0 else (x - 1.85, x + .1)
        if c.get('mirror'): continue
        p = [(sum(u * v for u, v in zip(r, (X - eye[0], y - eye[1]))), sum(u * v for u, v in zip(f, (X - eye[0], y - eye[1], z - eye[2])))) for X in (lo, hi)]
        out.append((c['who'], *(a / max(.1, b) / half for a, b in p), half * p[0][1]))
    return out, r
def framing(p, project=None):   # who gets cut, and with a project folder: put it right
    import act
    out = []; raw = json.load(open(os.path.join(project, 'plan.json'), encoding='utf-8')) if project else None
    for i, s in enumerate(p['scenes']):
        if s.get('crop'): continue
        cam = s['camera']; n = len(cam)
        for turn in range(8 if project else 0):
            g = act.load(p, s['id']); again = False
            for j, k in enumerate(cam):
                if not isinstance(k[2] if len(k) > 2 else '', list) or not isinstance(k[1], (int, float)): continue
                nxt = cam[j + 1][0] - cam[j + 1][3].get('take', .85) if j + 1 < n else s['dur']; a, b = min(k[0], s['dur'] - .05), max(k[0] + .05, min(nxt, s['dur'])); q = [(e, m[3], r) for u in range(9) for t in [a + (b - a) * u / 8] for e, r in [seen(g, s, t)] for m in e]
                if not q: continue
                lo, hi = min(m[1] for e, _, _ in q for m in e), max(m[2] for e, _, _ in q for m in e); mean = sum(x[1] for x in q) / len(q); r = q[0][2]
                if lo < -.93 or hi > .93:
                    wide = (hi - lo) / 1.84; move = (lo + hi) / 2 * mean if wide > 1 else (lo + .92 if lo < -.93 else hi - .92) * mean; k[2] = [round(k[2][0] + r[0] * move, 3), round(k[2][1] + r[1] * move, 3), k[2][2]]
                    if wide > 1: k[1] = round(min(4.9, k[1] * min(1.12, wide)), 2)
                    again = True
            if not again: break
        if project: [raw['scenes'][i]['camera'].__setitem__(j, [raw['scenes'][i]['camera'][j][0], k[1], k[2] if len(k) > 2 else None, *k[3:]]) for j, k in enumerate(cam) if isinstance(k[1], (int, float)) and len(k) > 2]
        g = act.load(p, s['id']); cut = {}
        for u in range(int(s['dur'] / .1)):
            for who, lo, hi, _ in seen(g, s, u * .1)[0]:
                if (lo < -1.06 or hi > 1.06) and not (s.get('flow') and (hi < -.7 or lo > .7)): cut[who] = cut.get(who, 0) + .1
        for who, t in cut.items():
            if t > .5: out.append(('FAIL' if t > (1.5 if s.get('flow') else 1) else 'NOTE', f'{s["id"]}: {who} is cut by the edge of the picture for {t:.1f} s'))
    if project: json.dump(raw, open(os.path.join(project, 'plan.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return out

if __name__ == '__main__':
    a = sys.argv[1]; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import make
    if os.path.isdir(a):
        P = make.resolve(a)[0]; r = plan(P) + lively(P) + framing(P, a if '--fit' in sys.argv else None)
    else: r = script(make.text(a))
    for k, m in r: print(k, m)
    bad = sum(k == 'FAIL' for k, _ in r)
    print(f'{bad} FAIL, {len(r) - bad} NOTE')
    sys.exit(bad > 0)
