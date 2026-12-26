# -*- coding: utf-8 -*-
r"""타이틀 업데이트 default.xexp 적용(읽기) — Xenia XexModule::ApplyPatch 와 같은 차례. python tools/xexp.py → work/tu/tu8.pe"""
import hashlib, os, struct, sys
from Crypto.Cipher import AES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import lzx, xex
u = lambda d, o: struct.unpack_from('>I', d, o)[0]


def hdrs(d): return {u(d, 0x18 + 8 * i): u(d, 0x1c + 8 * i) for i in range(u(d, 20))}


def session(d, key=xex.RETAIL_KEY): s = u(d, 16); return AES.new(key, AES.MODE_ECB).decrypt(d[s + 0x150:s + 0x160])


def lz(data, n, old, wb=15):
    st = lzx.LZX(wb, x360=True); w = st.wsize; st.window[w - len(old):w] = old; o = b''; b = lzx.Bits(data, 0)
    while len(o) < n: k = min(0x8000, n - len(o)); o += st.decompress(data, 0, 0, k, bits=b)
    return o


def deltas(buf, p, end):
    """(옛 자리, 새 자리, 푼 크기, 압축 크기, 자료)"""
    while p + 12 <= end:
        a, b, n, c = struct.unpack_from('>IIHH', buf, p)
        if not (a or b or n or c): break
        k = c if c > 1 else 0; yield a, b, n, c, buf[p + 12:p + 12 + k]; p += 12 + k


def apply(img, L):
    for a, b, n, c, z in L: img[b:b + n] = bytes(n) if c == 0 else bytes(img[a:a + n]) if c == 1 else lz(z, n, bytes(img[a:a + n]))


def header(base, d):
    """머리 패치 → 새 머리"""
    q = hdrs(d)[0x5ff]; n, _, k = struct.unpack_from('>3I', d, q + 0x30)[0], 0, u(d, q + 0x38); h = bytearray(base[:k].ljust(max(n, k), b'\0')); L = list(deltas(d, q + 0x4c, q + u(d, q))); apply(h, L); return h, L


def body(base, d):
    """→ (패치 본문 조각들(푼 것), 크기·창)"""
    k1 = session(base); k0 = session(bytes(header(base, d)[0])); key = None; h = hdrs(d); f = h[0x3ff]; isz, enc, comp = struct.unpack_from('>IHH', d, f); assert (enc, comp) == (1, 3); win, bs = u(d, f + 8), u(d, f + 12); hs = d[f + 16:f + 36]; po = u(d, 8); raw = d[po:]
    for name, k in (('업데이트 열쇠', session(d, k0)), ('원래 열쇠', session(d)), ('새 본문 열쇠', k0), ('원본 본문 열쇠', k1), ('원본으로 푼 열쇠', session(d, k1))):
        t = AES.new(k, AES.MODE_CBC, bytes(16)).decrypt(raw[:len(raw) // 16 * 16])
        if hashlib.sha1(t[:bs]).digest() == hs: key = k; break
    assert key, '열쇠를 못 찾음'; print('본문 열쇠 =', name); p = 0; out = []
    while bs:
        b = t[p:p + bs]; assert hashlib.sha1(b).digest() == hs; p += bs; bs = u(b, 0); hs = b[4:24]; out.append(b)
    return out, win, key, name


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8'); base = open(os.path.join(ROOT, 'work', 'orig', 'default.xex'), 'rb').read(); d = open(os.path.join(ROOT, 'work', 'tu', 'default.xexp'), 'rb').read(); h = hdrs(d); q = h[0x5ff]
    print('설명자', d[q:q + 0x4c].hex(' ', 4)); N = 'size target source'.split(); H, HL = header(base, d); print('새 머리', len(H), [tuple(map(hex, x[:4])) for x in HL], H[:16].hex(), {hex(k): hex(v) for k, v in hdrs(H).items()})
    B, win, key, nm = body(base, d); print('조각', len(B), '창', hex(win)); img = bytearray(xex.load(os.path.join(ROOT, 'work', 'orig', 'default.xex'))[0]); L = [x for b in B for x in deltas(b, 24, len(b))]
    import collections; print('고침', len(L), collections.Counter('0' if x[3] == 0 else '복사' if x[3] == 1 else '압축' for x in L), '새 자리 끝', hex(max(x[1] + x[2] for x in L)), [tuple(map(hex, x[:4])) for x in L[:4]])
    img += bytes(max(0, max(x[1] + x[2] for x in L) - len(img))); open(os.path.join(ROOT, 'work', 'tu', 'tu8.head'), 'wb').write(H)
    apply(img, L); open(os.path.join(ROOT, 'work', 'tu', 'tu8.pe'), 'wb').write(img); print(img[:2], len(img), hashlib.md5(img).hexdigest())
