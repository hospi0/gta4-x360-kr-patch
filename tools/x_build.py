# -*- coding: utf-8 -*-
r"""360판 바뀐 파일 만들기 — work/orig(원본) → work/out, 되읽어 검산. python tools/x_build.py
본편: common.rpf(글·fonts.dat) · xbox360.rpf(글꼴) / 업데이트 8: default.xexp·text 다섯 개(x_tu.py) / DLC: 낱개 파일(글 다섯 언어·fonts.dat·글꼴)
본체 언어와 상관없이 한글이 나오게 프랑스·독일·이탈리아·스페인 자리도 같은 글을 가리킨다."""
import hashlib, os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import x_text, x_font, x_exe, xex
import charmap, gxt, rpf2, us_build
O, N = os.path.join(ROOT, 'work', 'orig'), os.path.join(ROOT, 'work', 'out'); md5 = lambda b: hashlib.md5(b).hexdigest().upper()
rd = lambda *a: open(os.path.join(*a), 'rb').read()


def wr(b, *a): p = os.path.join(*a); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)


def widths(b):
    t = b.decode('latin-1'); m = list(re.finditer(r'(\[WHITESPACE\]\s*?\r?\n)(\d+)', t)); assert len(m) == 3, len(m)
    for x in (m[2], m[0]): t = t[:x.start(2)] + str(us_build.SPACE[int(x[2])]) + t[x.end(2):]
    return t.encode('latin-1')


def retoc(path, f):
    """목차를 풀어 f(항목 이름→번호, 목차) 로 고치고 다시 잠근다"""
    from Crypto.Cipher import AES
    toc, cnt, d = rpf2._toc_raw(path); base = 16 * cnt; ix = {}
    for i in range(cnt):
        o, s, off, s2 = struct.unpack_from('<4I', toc, 16 * i); p = base + o
        if not off >> 31: ix.setdefault(toc[p:toc.index(0, p)].decode('latin-1'), []).append(i)
    f(ix, toc); c = AES.new(rpf2.KEY, AES.MODE_ECB); b = bytes(toc)
    for _ in range(16): b = c.encrypt(b)
    d = bytearray(d); d[rpf2.TOC_OFF:rpf2.TOC_OFF + len(b)] = b; open(path, 'wb').write(d)


def one(ix, n): assert len(ix[n]) == 1, n; return ix[n][0]


def rpfs(text):
    c, x = os.path.join(O, 'common.rpf'), os.path.join(O, 'xbox360.rpf'); C, X = os.path.join(N, 'common.rpf'), os.path.join(N, 'xbox360.rpf'); os.makedirs(N, exist_ok=True)
    fd = us_build.raw(c, 'data/fonts.dat')[0]; w = widths(fd); print(rpf2.replace(c, C, {'text/american.gxt': text, 'data/fonts.dat': w}))
    def lang(ix, t):
        a = 16 * one(ix, 'american.gxt')
        for l in x_text.LANG[1:]: b = 16 * one(ix, l + '.gxt'); t[b + 4:b + 16] = t[a + 4:a + 16]
    retoc(C, lang)
    e = next(q for q in rpf2.entries(x) if q[0] == 'textures/fonts.xtd'); s = rd(x)[e[1] & ~0x7ff:][:e[2]]; z = x_font.make(s, 'IV'); fl = x_font.flag(z)[0]
    print(rpf2.replace(x, X, {'textures/fonts.xtd': z[7:]})); retoc(X, lambda ix, t: struct.pack_into('<I', t, 16 * one(ix, 'fonts.xtd') + 12, fl))
    # 되읽기
    A, B = {q[0]: q for q in rpf2.entries(c)}, {q[0]: q for q in rpf2.entries(C)}; a, b = rd(c), rd(C); assert list(A) == list(B)
    ch = [p for p in A if not A[p][4] and (A[p][1:] != B[p][1:] or a[A[p][1]:][:rpf2.ondisk(*A[p][2:4])[0]] != b[B[p][1]:][:rpf2.ondisk(*B[p][2:4])[0]])]; assert sorted(ch) == sorted(['data/fonts.dat'] + ['text/%s.gxt' % l for l in x_text.LANG]), ch
    for l in x_text.LANG: assert us_build.raw(C, 'text/%s.gxt' % l)[0][:len(text)] == text
    assert us_build.raw(C, 'data/fonts.dat')[0] == w
    A, B = {q[0]: q for q in rpf2.entries(x)}, {q[0]: q for q in rpf2.entries(X)}; a, b = rd(x), rd(X); ch = [p for p in A if not A[p][4] and A[p][1:] != B[p][1:]]; assert ch == ['textures/fonts.xtd'], ch
    f = B[ch[0]]; o = f[1] & ~0x7ff; assert f[1] & 0x7ff == 7 and b[o:o + len(z)] == z and f[2] >= len(z) and f[3] == fl and o + f[2] <= len(b), (f, len(z)); i = A[ch[0]][1] & ~0x7ff
    dif = [k for k in range(0, len(a), 0x800) if a[k:k + 0x800] != b[k:k + 0x800] and not i <= k < i + A[ch[0]][2] and not 0x800 <= k < 0x800 + struct.unpack_from('<I', a, 4)[0]]; assert not dif, dif[:4]


def exe():
    import x_tu; x_tu.build()          # 실행 파일은 디스크판 원본 그대로, 한글 코드는 업데이트 8 의 default.xexp 에


def dlc(n, text):
    k = n.lower(); w = widths(rd(O, k, 'common', 'data', 'fonts.dat')); z = x_font.make(rd(O, k, 'xbox360', 'textures', 'fonts.xtd'), n)
    for l in x_text.LANG: assert os.path.exists(os.path.join(O, k, 'common', 'text', l + '.gxt')); wr(text, N, k, 'common', 'text', l + '.gxt')
    wr(w, N, k, 'common', 'data', 'fonts.dat'); wr(z, N, k, 'xbox360', 'textures', 'fonts.xtd'); print(n, '글', len(text), '글꼴', len(z))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); P = x_text.ps3(); m = charmap.load()
    T = {n: x_text.encode(x_text.make(n, P)[0], n, m) for n in x_text.KIND}
    rpfs(T['IV']); exe(); dlc('TLAD', T['TLAD']); dlc('TBOGT', T['TBOGT']); print('모두 정상')
    for r, _, F in os.walk(N):
        for f in F: q = os.path.join(r, f); print(os.path.relpath(q, N), os.path.getsize(q), md5(rd(q)))
