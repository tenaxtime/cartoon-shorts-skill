#!/usr/bin/env python3
"""make.py setup                    check this computer, install the small parts by itself, say what is missing
make.py time  PROJECT            voice + script -> words.json, prints when each line is said
make.py look  PROJECT [scene..]  a few small stills of every scene on one sheet (look.jpg)
make.py moves PROJECT [scene..] tiny and rough, six pictures a second, to judge movement and camera (moves_*.jpg)
make.py draft PROJECT            the whole Short, small (draft.mp4)
make.py final PROJECT            the whole Short, full size (short.mp4)
Video renders (draft and final) use Blender's full-quality renderer and take several hours.
A project folder holds script.txt, voice.mp3 or .wav (can come later), plan.json, and if needed places.py, music.mp3, sounds/."""
import glob, hashlib, json, math, os, platform, re, shutil, subprocess, sys, threading, time
HERE = os.path.dirname(os.path.abspath(__file__)); SKILL = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; import parts
[q.reconfigure(encoding='utf-8', errors='replace') for q in (sys.stdout, sys.stderr)]

# ---------- tools on this computer
def blender():
    own = (os.environ.get('BLENDER') or '').strip().strip('"'); c = [own, os.path.join(own, 'blender.exe'), os.path.join(own, 'blender'), os.path.join(own, 'Contents', 'MacOS', 'Blender')] if own else []
    c += ['/Applications/Blender.app/Contents/MacOS/Blender', os.path.expanduser('~/Applications/Blender.app/Contents/MacOS/Blender')]
    if os.name == 'nt': c += windows_blenders()
    c += [shutil.which('blender')]
    return next((p for p in c if p and os.path.isfile(p)), None)
def windows_blenders():   # the normal installer, Steam, an unpacked zip, then whatever opens .blend files
    c = []; ver = lambda p: [int(x) for x in re.findall(r'\d+', os.path.basename(os.path.dirname(p)))]
    for k in ('ProgramFiles', 'ProgramW6432', 'ProgramFiles(x86)', 'LOCALAPPDATA', 'USERPROFILE'):
        b = os.environ.get(k)
        if b: c += [q for t in (('Blender Foundation', '*'), ('Programs', 'Blender*'), ('Steam', 'steamapps', 'common', 'Blender'), ('Blender*',), ('Downloads', 'blender*'), ('Downloads', 'blender*', 'blender*')) for q in glob.glob(os.path.join(glob.escape(b), *t, 'blender.exe'))]
    c.sort(key=ver, reverse=True)
    try:
        import winreg; v = winreg.QueryValue(winreg.HKEY_CLASSES_ROOT, r'blendfile\shell\open\command'); m = re.match(r'"([^"]+)"|(\S+)', v); c.append(os.path.join(os.path.dirname(m[1] or m[2]), 'blender.exe'))
    except (ImportError, OSError, TypeError): pass
    return c
FF = []
def ffmpeg():   # some ffmpegs come without the video encoder we need, so ask before trusting one
    if FF: return FF[0]
    c = [shutil.which('ffmpeg')]
    try: import imageio_ffmpeg; c.append(imageio_ffmpeg.get_ffmpeg_exe())
    except (ImportError, RuntimeError): pass
    for f in filter(None, c):
        try:
            if b'libx264' in subprocess.run([f, '-hide_banner', '-encoders'], capture_output=True, timeout=60).stdout: FF.append(f); return f
        except (OSError, subprocess.TimeoutExpired): pass
    return None

# ---------- things that go wrong on Windows and hardly ever on a Mac
def text(path):   # Notepad and PowerShell save text in several ways, all of them are fine
    b = open(path, 'rb').read()
    for start, enc in ((b'\xff\xfe', 'utf-16'), (b'\xfe\xff', 'utf-16'), (b'', 'utf-8-sig'), (b'', 'cp1252')):
        if b.startswith(start):
            try: return b.decode(enc).replace('\r\n', '\n')
            except UnicodeDecodeError: pass
    sys.exit(f'{path} is not plain text')
def patient(do, *a):   # a virus scanner or a cloud folder can hold a file for a moment
    for k in range(40):
        try: return do(*a)
        except PermissionError:
            if k == 39: raise
            time.sleep(.15)
def put(new, out):   # moves a finished video into place. If the old one is open in a player, keep both
    try: os.replace(new, out); return out
    except PermissionError:
        a, b = os.path.splitext(out); k = 2
        while os.path.exists(f'{a}-{k}{b}'): k += 1
        os.replace(new, f'{a}-{k}{b}'); print(f'{os.path.basename(out)} is open in another program, so this one has a new name'); return f'{a}-{k}{b}'
def awake():   # no sleeping in the middle of a render
    try:
        if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
        elif sys.platform == 'darwin': subprocess.Popen(['caffeinate', '-i', '-w', str(os.getpid())], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, AttributeError): pass
def draws(b):   # two tiny pictures, one with each renderer: stills use the first, video the second
    import tempfile
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) else tempfile.TemporaryDirectory() as d:
        f = [os.path.join(d, x) for x in ('a.png', 'b.png')]; code = f"import bpy; r = bpy.context.scene.render; e = [x.identifier for x in r.bl_rna.properties['engine'].enum_items]; r.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in e else 'BLENDER_EEVEE_NEXT'; r.resolution_x = r.resolution_y = 64; r.filepath = {f[0]!r}; bpy.ops.render.render(write_still=True); r.engine = 'CYCLES'; bpy.context.scene.cycles.samples = 4; bpy.context.scene.cycles.use_denoising = True; r.filepath = {f[1]!r}; bpy.ops.render.render(write_still=True)"
        try: subprocess.run([b, '-b', '--factory-startup', '--python-expr', code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        except (OSError, subprocess.TimeoutExpired): return False
        return all(map(os.path.exists, f))
def setup():
    miss = []; print('Computer:', platform.system(), platform.machine(), '| Python', platform.python_version())
    if sys.version_info < (3, 9): miss.append('Python 3.9 or newer, from python.org')
    def there(name):
        try: __import__(name); return True
        except ImportError: return False
    small = lambda: [('numpy', there('numpy')), ('pillow', there('PIL')), ('imageio-ffmpeg', ffmpeg())]   # the last one brings ffmpeg, only fetched when there is no good one
    need = [n for n, ok in small() if not ok]; said = None
    if need and not miss: print('     installing', ', '.join(need), 'into the skill folder ...', flush=True); said = parts.get(need)
    for n, ok in small():
        if ok: print('ok  ', *(('ffmpeg', ok) if n == 'imageio-ffmpeg' else (n,)))
        elif sys.version_info >= (3, 9): miss.append(f'{n}, it could not be installed. Check the internet connection and run setup again. It said: {said}')
    b = blender()
    if b:
        try: v = re.search(r'Blender (\d+)\.(\d+)', subprocess.run([b, '--version'], capture_output=True, encoding='utf-8', errors='replace', timeout=240).stdout)
        except (OSError, subprocess.TimeoutExpired): v = None
        print('ok   Blender', v and v.group(0)[8:], b)
        if v and (int(v[1]), int(v[2])) < (4, 2): miss.append('a newer Blender (4.2 or later), free from blender.org')
        elif not draws(b): miss.append('Blender opens but cannot draw a picture. Update the graphics driver (on Windows from nvidia.com, amd.com or intel.com), and run this on the computer itself, not through remote desktop')
    else: miss.append('Blender (4.2 or later), free from blender.org. If it is installed somewhere unusual, set BLENDER to its path')
    print('Free disk:', shutil.disk_usage(HERE).free // 2**30, 'GB')
    if miss: print('\nMISSING:'); [print('  -', m) for m in miss]; sys.exit(1)
    print('\nReady.')

# ---------- project files
def find(p, *names): return next((q for n in names for q in [os.path.join(p, n)] if os.path.exists(q)), None)
def sound(path, sr, ch):
    import numpy as np
    r = subprocess.run([ffmpeg(), '-v', 'error', '-i', path, '-ac', str(ch), '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True)
    if r.returncode: sys.exit(f'could not read {path}: {r.stderr.decode(errors="replace")[:300]}')
    return np.frombuffer(r.stdout, np.float32).reshape(-1, ch).copy()
def words(p, quiet=True):
    import words as W
    said = text(os.path.join(p, 'script.txt')); v = find(p, 'voice.wav', 'voice.mp3', 'voice.m4a'); out = os.path.join(p, 'words.json')
    key = hashlib.md5((said + (str(os.path.getsize(v)) + str(os.path.getmtime(v)) if v else '')).encode()).hexdigest()
    if os.path.exists(out):
        old = json.load(open(out, encoding='utf-8'))
        if old['key'] == key or old.get('keep'): return old
    if v: x = sound(v, W.SR, 1)[:, 0]; w = W.align(x, said); end = len(x) / W.SR
    else: w = W.guess(said); end = w[-1]['end'] + .4
    d = dict(key=key, voice=v and os.path.basename(v), length=round(end, 3), words=w); json.dump(d, open(out, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    if not v: print('No voice yet: timing is guessed from the text and will move once voice.mp3 is in the folder.')
    return d
norm = lambda s: re.sub(r"[^a-z0-9]", '', s.lower())
def resolve(p):   # "words" -> start times, "@chained" or "@chained+0.2" -> seconds inside the scene
    plan = json.loads(text(os.path.join(p, 'plan.json'))); D = words(p); w = D['words']; S = plan['scenes']; at = 0; fps = plan.setdefault('fps', 30); plan['_dir'] = os.path.abspath(p)
    if len({s['id'] for s in S}) < len(S): sys.exit('two scenes share an id')
    for i, s in enumerate(S):
        if not re.fullmatch(r'[\w-]+', s['id']): sys.exit(f'scene id "{s["id"]}": letters, numbers and - only')
        if 'words' in s:
            q = [norm(x) for x in s['words'].split() if norm(x)]; k = next((j for j in range(at, len(w)) if [norm(x['text']) for x in w[j:j + len(q)]] == q), None)
            if k is None: sys.exit(f'scene {s["id"]}: "{s["words"]}" is not in the script after the scene before it')
            at = k + 1; s['start'] = 0 if i == 0 else max(0, w[k]['start'] - .06)
        elif 'start' not in s: sys.exit(f'scene {s["id"]} needs "words" (the first words said in it)')
    for a, b in zip(S, S[1:]):   # one move that runs from a scene into the next
        if b.get('enter'):
            if b['enter'] not in ('left', 'right', 'in', 'out', 'sky'): sys.exit(f'scene {b["id"]}: "enter" is left, right, in, out or sky')
            a['leave'] = b['enter']; b.setdefault('blend', 5 if b['enter'] == 'sky' else 3)
    S[0].pop('enter', None)
    for i, s in enumerate(S):
        end = S[i + 1]['start'] if i + 1 < len(S) else max(D['length'], w[-1]['end']) + plan.get('tail', .5); s['start'] = round(s['start'] * fps) / fps; s['dur'] = round(end * fps) / fps - s['start']
        if s['dur'] < .3: sys.exit(f'scene {s["id"]} is only {s["dur"]:.2f} s long')
        def t(v):
            if isinstance(v, str) and v.startswith('@'):
                m = re.fullmatch(r"@(.+?)(#\d+)?([+-][\d.]+)?", v); n = int(m[2][1:]) if m[2] else 1; hit = [x['start'] for x in w if norm(x['text']) == norm(m[1]) and s['start'] - .1 <= x['start'] < s['start'] + s['dur']]
                if len(hit) < n: sys.exit(f'scene {s["id"]}: the word in "{v}" is not said in this scene. Said: ' + ' '.join(x['text'] for x in w if s['start'] - .1 <= x['start'] < s['start'] + s['dur']))
                return round(max(0, hit[n - 1] - s['start'] + float(m[3] or 0)), 3)
            return [t(x) for x in v] if isinstance(v, list) else {k: t(x) for k, x in v.items()} if isinstance(v, dict) else v
        for k in ('cast', 'camera', 'fx', 'sounds', 'props'):
            if k in s: s[k] = t(s[k])
        for c in s.get('cast', []):
            for k in ('face', 'pose', 'hold'):
                if c.get(k) and c[k][0][0] > 0: c[k].insert(0, [0, c[k][0][1] if k != 'hold' else None])
        if s.get('camera') and s['camera'][0][0] > 0: s['camera'][0][0] = 0
    b = os.path.join(p, 'build'); os.makedirs(b, exist_ok=True); f = os.path.join(b, 'plan.json'); json.dump(plan, open(f, 'w', encoding='utf-8'), ensure_ascii=False); return plan, f, D

# ---------- rendering
def run_scene(planf, s, out, flags, want, idle=300, tick=None):   # stops Blender if no picture lands in `idle` seconds (twice that for the first: a new computer prepares its graphics once)
    log = open(out + '.log', 'w', encoding='utf-8', errors='replace'); os.makedirs(out, exist_ok=True)
    pr = subprocess.Popen([blender(), '-b', '--factory-startup', '--python-exit-code', '3', '-P', os.path.join(HERE, 'scene.py'), '--', planf, s['id'], out, *flags], stdout=log, stderr=subprocess.STDOUT)
    n, last = -1, time.time()
    try:
        while pr.poll() is None:
            time.sleep(.25); k = len(glob.glob(os.path.join(glob.escape(out), '[0-9][0-9][0-9][0-9][0-9].png')))
            if k != n: n, last = k, time.time(); tick and tick(k)
            elif time.time() - last > idle * (1 if n > 0 else 2): pr.kill(); sys.exit(f'scene {s["id"]}: Blender stopped making pictures, see {out}.log')
    finally:
        if pr.poll() is None: pr.kill()
        log.close()
    if pr.returncode or len(glob.glob(os.path.join(glob.escape(out), '[0-9][0-9][0-9][0-9][0-9].png'))) < want:
        sys.exit(f'scene {s["id"]} failed:\n' + ''.join(open(out + '.log', encoding='utf-8', errors='replace').readlines()[-14:]))
def frames_of(plan, i):
    S, f = plan['scenes'], plan['fps']; n = round((S[i]['start'] + S[i]['dur']) * f) - round(S[i]['start'] * f) + (S[i + 1].get('blend', 0) if i + 1 < len(S) else 0); return math.ceil(n / plan.get('_every', 1))
def stamp(plan, i, flags):   # changes only when this scene's pictures would change
    s = dict(plan['scenes'][i]); s.pop('sounds', None); s.pop('start', None); s.pop('words', None); s.pop('blend', None); own = os.path.join(plan['_dir'], 'places.py'); h = hashlib.md5()
    for x in (json.dumps([s, frames_of(plan, i), {c['who']: plan['cast'][c['who']] for c in s.get('cast', [])}, plan.get('size'), plan.get('look'), plan.get('dressed'), flags], sort_keys=True), open(os.path.join(HERE, 'scene.py'), encoding='utf-8').read(), open(os.path.join(HERE, 'real.py'), encoding='utf-8').read(), open(os.path.join(HERE, 'heads.py'), encoding='utf-8').read(), open(os.path.join(HERE, 'acting.py'), encoding='utf-8').read(), text(own) if os.path.exists(own) else ''): h.update(x.encode())
    return h.hexdigest()[:8]
def render(p, mode, scale, flags):
    plan, planf, D = resolve(p); plan['_every'] = int(flags[flags.index('--every') + 1]) if '--every' in flags else 1; base = os.path.join(p, 'build', mode); os.makedirs(base, exist_ok=True); flags = ['--scale', str(scale), *flags]; dirs, todo = [], []
    for i, s in enumerate(plan['scenes']):
        out = os.path.join(base, f'{s["id"]}.{stamp(plan, i, flags)}'); dirs.append(out)
        if len(glob.glob(os.path.join(glob.escape(out), '[0-9][0-9][0-9][0-9][0-9].png'))) < frames_of(plan, i): todo.append(i)
    need = {i: frames_of(plan, i) - len(glob.glob(os.path.join(glob.escape(dirs[i]), '[0-9][0-9][0-9][0-9][0-9].png'))) for i in todo}; total = sum(need.values()); print(f'{len(todo)} of {len(plan["scenes"])} scenes to render, {total} pictures', flush=True); a = time.time(); done = 0; seen = []
    left = lambda per, n: (lambda m: f'{per:.1f} s a picture, about ' + (f'{m // 60} h {m % 60} min' if m >= 60 else f'{m} min') + ' left')(math.ceil(per * n / 60))
    def early(k):   # a first guess after a few pictures, so nobody waits a whole scene for it
        if k and len(seen) < 2 and (not seen or k >= seen[0][0] + 5): seen.append((k, time.time())); len(seen) == 2 and print('  first guess:', left((seen[1][1] - seen[0][1]) / (seen[1][0] - seen[0][0]), total - (seen[1][0] - frames_of(plan, todo[0]) + need[todo[0]])), flush=True)
    for i in todo:
        s = plan['scenes'][i]; run_scene(planf, s, dirs[i], flags, frames_of(plan, i), 1800, early if i == todo[0] else None); done += need[i]; per = (time.time() - a) / max(1, done)
        print(f'  {s["id"]}: done.', left(per, total - done), flush=True)
    for old in glob.glob(os.path.join(glob.escape(base), '*')):   # older takes of the same scenes
        if os.path.basename(old[:-4] if old.endswith('.log') else old) not in map(os.path.basename, dirs):
            try: shutil.rmtree(old) if os.path.isdir(old) else os.remove(old)
            except OSError: pass   # open somewhere, goes next time
    return plan, dirs, D

# ---------- captions: one to three words, heavy white with a black edge, swapped on the voice
SMALL = set("a an the of to in on for by with and but so if at as his her their our my he she it they we you i i'll he'd was were is had out then who until even into".split())
def caption_groups(w):
    T = lambda s: s.strip('"“”').replace('."', '.').replace(',"', ',').replace('!"', '!').replace('?"', '?'); G, i = [], 0
    while i < len(w):
        g = [w[i]]; i += 1
        while i < len(w) and len(g) < 3 and w[i]['line'] == g[-1]['line'] and g[-1]['text'][-1] not in ',.!?"”' and (T(g[-1]['text']).lower() in SMALL or w[i]['start'] - g[-1]['start'] < .2) and len(' '.join(T(x['text']) for x in g + [w[i]])) <= 15 and w[i]['start'] - g[0]['start'] < .42: g.append(w[i]); i += 1
        G.append((g[0]['start'], ' '.join(T(x['text']) for x in g), g[-1]['end']))
    return [(s, t, min(G[k + 1][0] if k + 1 < len(G) else 1e9, e + .45)) for k, (s, t, e) in enumerate(G)]
def caption_card(t, W):
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    def font(z): f = ImageFont.truetype(os.path.join(SKILL, 'fonts', 'LibreFranklin.ttf'), z); f.set_variation_by_axes([900]); return f
    z = round(W * .0685)
    while font(z).getlength(t) > W * .8: z -= 2
    f = font(z); r = max(1, round(W * .0054)); w = round(f.getlength(t)) + 4 * r + round(z * .07) * t.count(' '); im = Image.new('RGBA', (w, round(z * 1.75))); d = ImageDraw.Draw(im); x = 2 * r
    for col, wide, dy in (((0, 0, 0, 255), r, round(W * .0028)), ((255, 255, 255, 255), 0, 0)):
        x = 2 * r
        for v in t.split(' '): d.text((x, round(z * .2) + dy), v, font=f, fill=col, stroke_width=wide, stroke_fill=col); x += f.getlength(v + ' ') + round(z * .07)
    a = np.asarray(im).astype(np.float32); return a[..., :3], a[..., 3:] / 255

# ---------- voice, sounds and music, then one file
def mix(p, plan, D, length, out):
    import numpy as np
    SR = 48000; M = np.zeros((int(length * SR), 2), np.float32); v = find(p, 'voice.wav', 'voice.mp3', 'voice.m4a'); any_ = False
    def lay(x, s, gain):
        c = max(0, -s); s = max(0, s); e = min(len(M), s + len(x) - c)
        if e > s: M[s:e] += x[c:c + e - s] * gain
    if v: lay(sound(v, SR, 2), 0, 1.); any_ = True
    level = np.sqrt((M ** 2).mean()) or .1
    for s in plan['scenes']:
        for t, name, *g in s.get('sounds', []):   # [time, file in sounds/, loudness 0-1]. The loudest moment lands on the time
            f = find(os.path.join(p, 'sounds'), name, name + '.wav', name + '.mp3')
            if not f: print(f'NOTE scene {s["id"]}: no file sounds/{name}, left silent'); continue
            x = sound(f, SR, 2); wide = abs(x.mean(1)).max() < .8 * abs(x).max()
            if wide: x = np.repeat(x[:, [int(abs(x).max(0).argmax())]], 2, 1)   # its two sides cancel out on a phone speaker, so keep the stronger one
            pk = int(abs(x).max(1).argmax()); lay(x, int((s['start'] + t) * SR) - pk, .6 * (g[0] if g else .5) / (abs(x).max() or 1)); any_ = True
    m = find(p, 'music.mp3', 'music.wav', 'music.m4a')
    if m:
        x = sound(m, SR, 2)[int(plan.get('music_from', 0) * SR):]
        if not len(x): sys.exit('music_from is past the end of the music file')
        x = np.tile(x, (math.ceil(len(M) / len(x)), 1))[:len(M)]; h = SR // 50; e = np.sqrt((M[:len(M) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2))); talk = np.convolve(e > level * .25, np.ones(25) / 25, 'same')
        g = np.interp(np.arange(len(M)), np.arange(len(e)) * h, 1 - .45 * np.clip(talk, 0, 1)); f = np.minimum(1, np.arange(len(M))[::-1] / (SR * .8)); base = level * 10 ** (plan.get('music_db', -15) / 20) / (np.sqrt((x ** 2).mean()) or 1); M += (x * (g * f * base)[:, None]).astype(np.float32); any_ = True
    r = subprocess.run([ffmpeg(), '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-af', 'loudnorm=I=-14:TP=-1.5:LRA=11'] if any_ else []), '-ar', str(SR), out], input=M.tobytes(), capture_output=True)
    if r.returncode: sys.exit('sound failed: ' + r.stderr.decode(errors='replace')[:400])
def finish(p, plan, dirs, D, dest, crf):
    import numpy as np
    from PIL import Image
    S, fps = plan['scenes'], plan['fps']; first = [round(s['start'] * fps) for s in S]; N = round((S[-1]['start'] + S[-1]['dur']) * fps); snd = os.path.join(p, 'build', 'sound.wav'); out = os.path.join(p, 'build', 'joined.mp4'); mix(p, plan, D, N / fps, snd)
    ev = plan.get('_every', 1); pic = lambda i, f: np.asarray(Image.open(os.path.join(dirs[i], f'{f - f % ev:05d}.png')).convert('RGB')); H, W = pic(0, 0).shape[:2]; G = caption_groups(D['words']) if plan.get('captions', True) else []; cards = {}; low = [(s['start'], s['start'] + s['dur']) for s in S if s.get('captions') == 'low']; k = i = 0
    o = subprocess.Popen([ffmpeg(), '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', snd, '-map', '0:v', '-map', '1:a', '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for n in range(N):
        while i + 1 < len(S) and n >= first[i + 1]: i += 1
        f = n - first[i]; a = pic(i, f); b = S[i].get('blend', 0) if i else 0
        if f < b: u = (f + 1) / (b + 1); a = (pic(i - 1, n - first[i - 1]) * (1 - u) + a * u).astype(np.uint8)
        t = n / fps + .02
        while k + 1 < len(G) and t >= G[k + 1][0]: k += 1
        if G and G[k][0] <= t < G[k][2]:
            if G[k][1] not in cards: cards[G[k][1]] = caption_card(G[k][1], W)
            c, m = cards[G[k][1]]; h, q = m.shape[:2]; y = round(H * (.81 if any(x <= G[k][0] < z for x, z in low) else .705) - h * .46); x = (W - q) // 2; a = a.copy(); r = a[y:y + h, x:x + q]; r[:] = (r * (1 - m) + c * m).astype(np.uint8)
        try: o.stdin.write(a.tobytes())
        except OSError: break   # ffmpeg stopped, its reason is printed above
    try: o.stdin.close()
    except OSError: pass
    if o.wait(): sys.exit('joining failed')
    out = put(out, dest); print(f'made {out}  {N / fps:.1f} s, {W}x{H}, {len(G)} captions'); return out
def look(p, only):
    from PIL import Image
    plan, planf, _ = resolve(p); rows = []; base = os.path.join(p, 'build', 'look'); shutil.rmtree(base, ignore_errors=True); patient(lambda: os.makedirs(base, exist_ok=True))
    bad = set(only) - {s['id'] for s in plan['scenes']}
    if bad: sys.exit('no scene called ' + ', '.join(sorted(bad)))
    for s in plan['scenes']:
        if only and s['id'] not in only: continue
        n = max(3, min(6, math.ceil(s['dur'] / .9))) if only else 3; out = os.path.join(base, s['id']); run_scene(planf, s, out, ['--still', '--scale', '30', '--at', ','.join(f'{s["dur"] * (j + .5) / n:.3f}' for j in range(n))], n); rows.append([Image.open(q).convert('RGB') for q in sorted(glob.glob(os.path.join(glob.escape(out), '[0-9][0-9][0-9][0-9][0-9].png')))]); print(' ', s['id'], f'{s["start"]:.2f} to {s["start"] + s["dur"]:.2f} s', flush=True); [print('     ', l.strip()) for l in open(out + '.log', encoding='utf-8', errors='replace') if l.startswith('NOTE')]
    flat = [q for r in rows for q in r]; w, h = flat[0].size; per = 9 if not only else 6; sheet = Image.new('RGB', (w * min(per, len(flat)), h * math.ceil(len(flat) / per)))
    for j, q in enumerate(flat): sheet.paste(q, (j % per * w, j // per * h))
    f = os.path.join(p, 'look.jpg'); sheet.thumbnail((2400, 2400)); sheet.save(f, quality=90); print('made', f)

def moves(p, only):   # tiny and rough, six pictures of every second, to judge what people do and where the camera goes
    from PIL import Image
    plan, planf, _ = resolve(p); base = os.path.join(p, 'build', 'moves'); os.makedirs(base, exist_ok=True); bad = set(only) - {s['id'] for s in plan['scenes']}; flags = ['--still', '--scale', '16', '--samples', '2']
    if bad: sys.exit('no scene called ' + ', '.join(sorted(bad)))
    for i, s in enumerate(plan['scenes']):
        if only and s['id'] not in only: continue
        out = os.path.join(base, f'{s["id"]}.{stamp(plan, i, flags + ["six"])}'); n = max(2, int(s['dur'] * 6)); get = lambda: sorted(glob.glob(os.path.join(glob.escape(out), '[0-9][0-9][0-9][0-9][0-9].png')))
        if len(get()) < n:
            [shutil.rmtree(q, ignore_errors=True) for q in glob.glob(os.path.join(glob.escape(base), s['id'] + '.*')) if os.path.isdir(q)]; t = time.time(); run_scene(planf, s, out, [*flags, '--at', ','.join(f'{j / 6:.3f}' for j in range(n))], n); print(f'  {s["id"]}: {time.time() - t:.0f} s', flush=True)
        q = [Image.open(x).convert('RGB') for x in get()]; w, h = q[0].size; sheet = Image.new('RGB', (w * 12, h * math.ceil(len(q) / 12))); [sheet.paste(x, (j % 12 * w, j // 12 * h)) for j, x in enumerate(q)]; sheet.save(os.path.join(p, f'moves_{s["id"]}.jpg'), quality=88); print('made', f'moves_{s["id"]}.jpg')

def strip(p, film):   # the draft as a flip book, four pictures a second, so it can be read without playing it
    [patient(lambda: os.remove(x)) for x in glob.glob(os.path.join(glob.escape(p), 'strip?.jpg'))]; r = subprocess.run([ffmpeg(), '-v', 'error', '-y', '-i', os.path.abspath(film), '-vf', 'fps=4,scale=150:-2,tile=14x4', '-q:v', '3', 'strip%d.jpg'], cwd=p); r.returncode or print('made', os.path.join(p, 'strip1.jpg'), 'and on, 14 seconds each')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('setup', 'time', 'look', 'moves', 'draft', 'final'): sys.exit(__doc__)
    if a[0] == 'setup': setup(); sys.exit()
    if len(a) < 2 or not os.path.isdir(a[1]): sys.exit('give the project folder')
    p, rest = a[1], [x for x in a[2:] if not x.startswith('--')]
    if not ffmpeg() or a[0] != 'time' and not blender(): sys.exit('something is missing, run: make.py setup')
    if a[0] in ('moves', 'draft', 'final'): awake()
    if a[0] == 'time':
        D = words(p); line = {}
        for w in D['words']: line.setdefault(w['line'], []).append(w)
        for l in line.values(): print(f'{l[0]["start"]:6.2f}  ' + ' '.join(x['text'] for x in l))
        print(f'{D["length"]:6.2f}  end  ({len(D["words"]) / D["length"]:.1f} words a second)')
    elif a[0] == 'look': look(p, rest)
    elif a[0] == 'moves': moves(p, rest)
    elif a[0] == 'draft': strip(p, finish(p, *render(p, 'draft', 40, ['--every', '2']), os.path.join(p, 'draft.mp4'), 20))
    else: finish(p, *render(p, 'final', 100, []), os.path.join(p, 'short.mp4'), 16)
