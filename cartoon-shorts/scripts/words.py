"""Works out when every word is said, from the voice file and the script. No AI model, no download.
It finds the pauses in the voice, matches them to the full stops and commas, then spreads the words between them."""
import re
import numpy as np

SR = 16000

def weight(w):   # how long a word takes to say, roughly: its vowel groups count most
    s = re.sub(r"[^a-z0-9]", '', w.lower())
    syl = max(1, len(re.findall(r'[aeiouy]+', re.sub(r'e$', '', s)))) if not s.isdigit() else len(s) * 1.5
    return .55 * syl + .09 * len(s) + .12

def script_words(text):
    out = []
    for n, line in enumerate(l for l in text.splitlines() if l.strip() and not l.strip().startswith('[')):
        for w in line.split():
            if re.search(r'\w', w): out.append(dict(text=w, line=n))
    return out

def loud(x, hop=.01):
    h = int(SR * hop); n = len(x) // h
    e = np.sqrt((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12); db = 20 * np.log10(e)
    return np.convolve(db, np.ones(3) / 3, 'same')

def pauses(db, least=.07):
    top = np.percentile(db, 90); quiet = db < top - 26; out = []; i = 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]: j += 1
            if (j - i) * .01 >= least: out.append((i * .01, j * .01))
            i = j
        else: i += 1
    return out

def align(x, text):
    W = script_words(text); db = loud(x); P = pauses(db); end = len(x) / SR
    a = P[0][1] if P and P[0][0] < .02 else 0.; b = P[-1][0] if P and P[-1][1] > end - .03 else end
    P = [p for p in P if p[0] > a and p[1] < b]
    w = [weight(q['text']) for q in W]; n = len(W); c = np.concatenate([[0], np.cumsum(w)])
    stop = [3 if re.search(r'[.!?]["”’\']*$', q['text']) or (i + 1 < n and W[i + 1]['line'] != q['line']) else 2 if re.search(r'[,;:]["”’\']*$', q['text']) else 0 for i, q in enumerate(W)]
    said = b - a - sum(q - p for p, q in P); rate = said / c[-1]
    # walk through the gaps between words; each one either has a pause or not. Keep the path whose speaking speed stays most even
    ends = [(a, a)] + P + [(b, b)]; m = len(ends); INF = 1e18
    best = np.full((m, n + 1), INF); back = np.zeros((m, n + 1), int); how = np.zeros((m, n + 1), int); best[0, 0] = 0
    miss = np.array([0 if s == 0 else 1.6 if s == 2 else 5. for s in stop]); mc = np.concatenate([[0], np.cumsum(miss)])
    for k in range(1, m):
        s, e = ends[k]; long = e - s
        for j in range(1, n + 1):
            if k == m - 1 and j != n: continue
            if k < m - 1 and j == n: continue
            here = 0 if k == m - 1 else (0 if stop[j - 1] == 3 else .4 if stop[j - 1] == 2 else 1.2 + 9 * long)
            if stop[j - 1] == 3 and k < m - 1 and long < .12: here += 1.
            for back_k in range(max(0, k - 4), k):   # up to three short pauses may be nothing but a breath inside a word
                skipped = sum(.5 + 14 * (ends[z][1] - ends[z][0]) for z in range(back_k + 1, k)); t = s - ends[back_k][1]
                if t <= 0: continue
                lo = max(0, int(np.searchsorted(c, c[j] - 2.2 * t / rate - 3)))
                for i in range(lo, j):
                    if best[back_k, i] >= INF: continue
                    want = (c[j] - c[i]) * rate; off = np.log((t + .05) / (want + .05)); v = best[back_k, i] + 5 * off * off * (.6 + want) + here + skipped + mc[j - 1] - mc[i]
                    if v < best[k, j]: best[k, j] = v; back[k, j] = i; how[k, j] = back_k
    k, j = m - 1, n; spans = []
    while k > 0: i, q = back[k, j], how[k, j]; spans.append((i, j, ends[q][1], ends[k][0])); k, j = q, i
    for i, j, s, e in reversed(spans):
        r = (e - s) / (c[j] - c[i]); edges = [s + (c[z] - c[i]) * r for z in range(i, j + 1)]
        for z in range(1, len(edges) - 1):   # a word usually starts in a small dip, so slide each edge to the quietest moment close by
            p = int(edges[z] * 100); near = range(max(int(edges[z - 1] * 100) + 5, p - 7), min(int(edges[z + 1] * 100) - 5, p + 8))
            if len(near): edges[z] = min(near, key=lambda q: db[min(q, len(db) - 1)] + .35 * abs(q - p)) * .01
        for z in range(i, j): W[z]['start'] = round(float(edges[z - i]), 3); W[z]['end'] = round(float(edges[z - i + 1]), 3)
    return W

def guess(text, wps=3.6):   # no voice yet: a timing track from the text alone
    W = script_words(text); t = .1
    k = len(W) / wps / sum(weight(q['text']) + (.9 if re.search(r'[.!?]', q['text']) else .4 if q['text'][-1] in ',;:' else 0) for q in W)
    for q in W:
        q['start'] = round(t, 3); t += weight(q['text']) * k; q['end'] = round(t, 3); t += (.9 if re.search(r'[.!?]', q['text']) else .4 if q['text'][-1] in ',;:' else 0) * k
    return W
