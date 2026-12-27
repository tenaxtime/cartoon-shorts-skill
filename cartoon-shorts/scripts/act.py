"""Runs acting.py without Blender. load(plan, scene id) gives everything in it: person(pen, c, t), where(c, t), view(t) ..."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
def load(plan, sid):
    if isinstance(plan, str): plan = json.load(open(plan, encoding='utf-8'))
    s = next(x for x in plan['scenes'] if x['id'] == sid)
    g = dict(S=s, PLAN=plan, HERE=HERE, INK='#1d1026', REAL=s.get('look', plan.get('look', 'real')) == 'real', math=math, random=random, os=os, sys=sys, FPS=plan.get('fps', 30))
    exec(compile(open(os.path.join(HERE, 'acting.py'), encoding='utf-8').read(), 'acting.py', 'exec'), g); return g
