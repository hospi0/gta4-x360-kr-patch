# -*- coding: utf-8 -*-
r"""타이틀 업데이트 8 한글판 — 원본 꾸러미에서 default.xexp(덮어쓰기 조각 추가)와 text/*.gxt 다섯 개만 바꿔 work/out/ 에 만든다
  python tools/x_tu.py
디스크판 default.xex 는 «원본 그대로» 두어야 한다: 업데이트가 원본 이미지를 바탕으로 실행 파일을 새로 만들고, 우리 조각은 맨 끝에서 한글 코드만 덮어쓴다.
서명은 못 만든다(Xenia·개조기용)."""
import hashlib, os, struct, sys
from Crypto.Cipher import AES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import stfs, x_exe, x_text, xex, xexp
from x_text import charmap, gxt, text2, us_text
SRC = r'F:\hospi\roms\xbox360 roms\Grand Theft Auto IV (USA) (v8)\6AC07221\TU_1A581VI_000000K000000.0000000000205'; MD5 = 'f041b5f6721d7ee578560bac21668826'
OUT = os.path.join(ROOT, 'work', 'out', 'tu8', os.path.basename(SRC)); sha = lambda b: hashlib.sha1(b).digest()


def raw_lz(c):
    """LZX 무압축 블록 하나(델타용: 조각 길이표 없음)"""
    w = (3 << 24 | len(c)) << 4; return struct.pack('<HH', w >> 16, w & 0xffff) + struct.pack('<III', 1, 1, 1) + c + bytes(len(c) & 1)


def spans(a, b, gap=32):
    """다른 구간(짝수 자리·짝수 길이)"""
    D = [i for i in range(0, len(a), 0x1000) if a[i:i + 0x1000] != b[i:i + 0x1000]]; R = []
    for i in (i for p in D for i in range(p, min(p + 0x1000, len(a)), 4) if a[i:i + 4] != b[i:i + 4]):
        if R and i - R[-1][1] <= gap: R[-1][1] = i + 4
        else: R.append([i, i + 4])
    return R


def image(base_img, blocks, size):
    img = bytearray(base_img) + bytes(max(0, size - len(base_img)))
    for b in blocks:
        for x in xexp.deltas(b, 24, len(b)): img += bytes(max(0, x[1] + x[2] - len(img))); xexp.apply(img, [x])
    return bytes(img[:size]).ljust(size, b'\0')


def patch_xexp(base, d):
    B, win, key, _ = xexp.body(base, d); H, _ = xexp.header(base, d); size = xexp.u(H, xexp.u(H, 16) + 4); bi = xex.load(os.path.join(ROOT, 'work', 'orig', 'default.xex'))[0]
    old = image(bi, B, size); new, _ = x_exe.patch(old, 'v8'); S = spans(old, new); add = b''
    for a, z in S:
        assert z - a < 0x7000; c = raw_lz(new[a:z]); add += struct.pack('>IIHH', a, a, z - a, len(c)) + c
    nb = bytes(24) + add; nb = nb.ljust((len(nb) + 12 + 0xfff) & ~0xfff, b'\0'); B = [*B, nb]; assert xexp.u(B[-2], 0) == 0 and len(nb) <= 0x10000
    for i in range(len(B) - 2, -1, -1): B[i] = struct.pack('>I', len(B[i + 1])) + sha(B[i + 1]) + B[i][24:]
    po = xexp.u(d, 8); f = xexp.hdrs(d)[0x3ff]; h = bytearray(d[:po]); assert h[f + 16:f + 36] == sha(xexp.body(base, d)[0][0]) and xexp.u(h, f + 12) == len(B[0]); h[f + 16:f + 36] = sha(B[0]); body = b''.join(B); assert len(body) % 16 == 0
    o = bytes(h) + AES.new(key, AES.MODE_CBC, bytes(16)).encrypt(body); C = xexp.body(base, o)[0]; assert C == B and image(bi, C, size) == new; print('실행 파일 고친 자리', len(S), '바이트', sum(z - a for a, z in S), 'xexp', len(d), '→', len(o)); return o


def texts(S):
    """다섯 언어 자리 모두 같은 한글(본체 언어와 상관없이)"""
    U = text2.units(); K = us_text.loose(U); by = {}; X = dict(l.rstrip('\n').split('\t') for l in open(os.path.join(ROOT, 'trans', 'extra_x360.tsv'), encoding='utf-8') if l[:1] != '#')
    for p in K:
        for h, a in gxt.parse(open(os.path.join(text2.US, *p.split('/')), 'rb').read())[''].items(): by.setdefault((h, a), K[p][''][h]); by.setdefault(a, K[p][''][h])
    A = gxt.parse(S['text/american.gxt']); left = []; bad = []
    for h, a in list(A[''].items()):
        u = text2.s(a); v = by.get((h, a)) or by.get(a); v = X.get(u.replace('\n', '\\n')) if v is None or v == u and u in X else v
        if v is None or v == u: left.append(u); v = u
        if x_text.tok(u) != x_text.tok(v): d = (x_text.tok(v) - x_text.tok(u)) + (x_text.tok(u) - x_text.tok(v)); bad += [] if set(d) == {'~n~'} else [(u, v)]
        A[''][h] = v
    print('추가 글', len(A['']), '영어로 둔 줄', left, '기호 다른 줄', bad); return x_text.encode(A, 'IV', charmap.load())


def build():
    raw = open(SRC, 'rb').read(); assert hashlib.md5(raw).hexdigest() == MD5; s = stfs.STFS(SRC); assert stfs.rebuild(s, {}) == raw, '무변경 다시 쌓기가 원본과 다름'
    S = {e['path']: s.get(e) for e in s.entries if not e['dir']}; base = open(os.path.join(ROOT, 'work', 'orig', 'default.xex'), 'rb').read(); t = texts(S)
    W = {'default.xexp': patch_xexp(base, S['default.xexp']), **{'text/%s.gxt' % l: t for l in x_text.LANG}}; o = stfs.rebuild(s, W)
    os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'wb').write(o); n = stfs.STFS(OUT); assert [e['path'] for e in n.entries] == [e['path'] for e in s.entries]
    for e in n.entries:
        if not e['dir']: assert n.get(e) == W.get(e['path'], S[e['path']]), e['path']; assert n.get(dict(e, cont=False)) == n.get(e)
    print('꾸러미', len(raw), '→', len(o), hashlib.md5(o).hexdigest().upper())


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); build()
