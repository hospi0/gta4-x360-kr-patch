# -*- coding: utf-8 -*-
r"""360판 american.gxt 한글화 — 번역은 PS3 북미판과 같은 원고. python tools/x_text.py (통계·검사)"""
import collections, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PS3 = os.path.join(os.path.dirname(ROOT), 'gta4-ps3-kr-patch')
sys.path[:0] = [HERE, os.path.join(PS3, 'tools')]
import charmap, gxt, rpf2, text2, us_text
ORIG = os.path.join(ROOT, 'work', 'orig'); LANG = ['american', 'french', 'german', 'italian', 'spanish']
KIND = {'IV': 'IV', 'TLAD': 'ELC', 'TBOGT': 'ELC'}
norm = lambda a: a.replace('~INPUT_PICKUP~', '~PAD_LB~')
tok = lambda v: collections.Counter(x for x in re.findall('~[^~]*~', v) if x.lower() not in ('~c~', '~s~', '~w~'))


def source(n):
    if n == 'IV': return rpf2.read_file(os.path.join(ORIG, 'common.rpf'), 'text/american.gxt')[2]
    return open(os.path.join(ORIG, n.lower(), 'common', 'text', 'american.gxt'), 'rb').read()


def ps3():
    """PS3 북미판 원문·번역 짝"""
    U = text2.units(); P = {}
    for n, (r, d) in text2.ARC.items():
        E = gxt.parse(rpf2.read_file(os.path.join(text2.US, *r.split('/')), d + 'american.gxt')[2]); K = us_text.make(n, U)[0]
        P[n] = {(t.lower(), h): (a, K[t][h]) for t, e in E.items() for h, a in e.items()}
    return P


def make(n, P, log=None):
    A = gxt.parse(source(n)); st = collections.Counter(); X = dict(l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'trans', 'extra_x360.tsv'), encoding='utf-8') if l[:1] != '#')
    by = {}; nb = {}
    for m in [n] + [m for m in P if m != n]:
        for a, k in P[m].values():
            if k != text2.s(a): by.setdefault(a, k); nb.setdefault(norm(a), k)
    for t, e in A.items():
        for h, a in list(e.items()):
            p = P[n].get((t.lower(), h)); u = text2.s(a)
            if p and p[0] == a: v, w = p[1], 'PS3판과 같은 자리'
            elif a in by: v, w = by[a], '같은 글'
            elif u.replace('\n', '\\n') in X: v, w = X[u.replace('\n', '\\n')], '새 번역'
            elif norm(a) in nb: v, w = nb[norm(a)].replace('~PAD_LB~', '~INPUT_PICKUP~'), '단추만 다름'
            else: v, w = u, '영어'
            e[h] = v; st[w] += 1
            if log is not None: log.append((n, t, h, w, u, v))
    return A, st


def encode(A, n, m):
    enc = us_text.encoder(KIND[n], m); [e.__setitem__(h, enc(v.replace('–', '-'))) for e in A.values() for h, v in list(e.items())]; b = gxt.build(A); assert gxt.parse(b) == A; return b


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); P = ps3(); m = charmap.load(); L = []
    for n in KIND: A, st = make(n, P, L); print(n, dict(st), '크기', len(source(n)), '→', len(encode(A, n, m)))
    bad = [x for x in L if x[4] != x[5] and tok(x[4]) != tok(x[5])]; print('기호 다른 줄', len(bad))
    for x in bad[:15]: print('  ', x[:2], hex(x[2]), x[3], dict(tok(x[4]) - tok(x[5])), dict(tok(x[5]) - tok(x[4])))
    W = ('PLAYSTATION', 'PS3', 'XBOX', '플레이스테이션', '엑스박스', 'SIXAXIS', '트로피', 'TROPH')
    for x in L:
        a, b = x[4].upper(), x[5].upper()
        if x[4] != x[5] and (any(w in b and w not in a for w in W[:3]) or any(w in b for w in W[3:6]) or '트로피' in b and 'TROPH' not in a): print('  기종 말', x[:2], hex(x[2]), x[3], x[4][:90], '→', x[5][:90])
    for x in L:
        if x[3] in ('단추만 다름', '새 번역'): print('  ', x[0], x[1], x[3], x[5][:110])
    print('영어로 남은 것 중 개발용이 아닌 듯한 줄'); [print('  ', x[0], x[1], '%08x' % x[2], x[4][:100]) for x in L if x[3] == '영어' and x[1].lower() != 'main']
