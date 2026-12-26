# -*- coding: utf-8 -*-
r"""배포용 xdelta 네 개 — python tools/x_patch.py iso|solo|tlad|tbogt|tu8 → work/dist/*.xdelta + .md5(원본·결과)
ISO 는 바뀐 rpf 둘이 7GB 뒤로 옮겨져 xdelta 가 원본 자리를 못 찾는다 → 옮긴 구간을 «원본의 옛 rpf 에서 복사»로 적은 VCDIFF 를 직접 만든다(원본 자료가 패치에 안 섞임).
모두 xdelta.exe 로 원본에 적용해 나온 바이트의 md5 가 결과(설치본)와 같은지 확인한다."""
import hashlib, os, struct, subprocess, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import dlc, x_tu, xiso
D = os.path.join(ROOT, 'work', 'dist'); XD = r'C:\claude\utils\xdelta.exe'; W = 1 << 22; S = 0x800
KR = r'D:\hospi\XeniaManager\Emulators\Xenia Canary\content\0000000000000000\545407F2'
SRC = {'iso': xiso.P, 'solo': xiso.P, 'tlad': dlc.P['tlad'], 'tbogt': dlc.P['tbogt'], 'tu8': x_tu.SRC}
DST = {'iso': xiso.P[:-4] + ' (K).iso', 'solo': xiso.P[:-4] + ' (K 본편 전용).iso', 'tlad': os.path.join(KR, '00000002', os.path.basename(dlc.P['tlad'])), 'tbogt': os.path.join(KR, '00000002', os.path.basename(dlc.P['tbogt'])), 'tu8': x_tu.OUT}


def vi(n):
    o = [n & 127]; n >>= 7
    while n: o.append(n & 127 | 128); n >>= 7
    return bytes(o[::-1])


def window(new, seg, ops):
    """ops: ('c', 원본 구간 안 자리, 길이) | ('a', 바이트)"""
    data = b''.join(o[1] for o in ops if o[0] == 'a'); inst = b''.join(b'\x01' + vi(len(o[1])) if o[0] == 'a' else b'\x13' + vi(o[2]) for o in ops); addr = b''.join(vi(o[1]) for o in ops if o[0] == 'c')
    body = vi(len(new)) + b'\0' + vi(len(data)) + vi(len(inst)) + vi(len(addr)) + struct.pack('>I', zlib.adler32(new)) + data + inst + addr
    return b'\x05' + vi(seg[1]) + vi(seg[0]) + vi(len(body)) + body


def iso(k):
    b, L = xiso.files(); old = {n: (o, s) for n, o, s in L}; f = open(SRC[k], 'rb'); g = open(DST[k], 'rb'); size = f.seek(0, 2); assert size == g.seek(0, 2)
    end = max(o + s for _, o, s in L if s); at = b + (end - b + 0xffff) // 0x10000 * 0x10000; reg = []
    for nm in ('common.rpf', 'xbox360.rpf'):
        n = os.path.getsize(os.path.join(ROOT, 'work', 'out', nm)); reg.append((at, n, *old[nm])); at = b + (at - b + n + 0xffff) // 0x10000 * 0x10000
    hs, hd = hashlib.md5(), hashlib.md5(); out = open(os.path.join(D, k + '.xdelta'), 'wb'); out.write(b'\xd6\xc3\xc4\0\0'); idx = {}; added = 0
    for _, _, o, s in reg:
        f.seek(o); q = f.read(s); idx[o] = {}
        for i in range(0, s - S + 1, S): idx[o].setdefault(q[i:i + S], i)
    cut = sorted({0, size, *(x for a, n, _, _ in reg for x in (a, a + n))}); p = 0
    while p < size:
        e = min(p + W, next(c for c in cut if c > p)); f.seek(p); g.seek(p); x, y = f.read(e - p), g.read(e - p); hs.update(x); hd.update(y); r = next((r for r in reg if r[0] <= p < r[0] + r[1]), None); ops = []
        if x == y: ops = [('c', 0, len(y))]; seg = (p, len(y))
        else:
            seg = (r[2], r[3]) if r else (p, len(x))
            for i in range(0, len(y), S):
                c = y[i:i + S]; t = idx[r[2]].get(c, -1) if r else i if x[i:i + S] == c else -1
                if t >= 0 and ops and ops[-1][0] == 'c' and ops[-1][1] + ops[-1][2] == t: ops[-1] = ('c', ops[-1][1], ops[-1][2] + len(c))
                elif t >= 0: ops.append(('c', t, len(c)))
                elif ops and ops[-1][0] == 'a': ops[-1] = ('a', ops[-1][1] + c)
                else: ops.append(('a', c))
            added += sum(len(o[1]) for o in ops if o[0] == 'a')
        out.write(window(y, seg, ops)); p = e
    out.close(); print(k, '새로 담은 바이트', added); return hs.hexdigest(), hd.hexdigest()


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        while c := f.read(1 << 24): h.update(c)
    return h.hexdigest()


def main(k):
    os.makedirs(D, exist_ok=True); q = os.path.join(D, k + '.xdelta')
    if k in ('iso', 'solo'): a, b = iso(k)
    else: subprocess.run([XD, '-e', '-9', '-f', '-A=', '-B', '1073741824', '-s', SRC[k], DST[k], q], check=True); a, b = md5(SRC[k]), md5(DST[k])
    p = subprocess.Popen([XD, '-d', '-c', '-s', SRC[k], q], stdout=subprocess.PIPE); h = hashlib.md5(); n = 0
    while c := p.stdout.read(1 << 24): h.update(c); n += len(c)
    assert p.wait() == 0 and h.hexdigest() == b and n == os.path.getsize(DST[k]), (k, h.hexdigest(), b)
    open(os.path.join(D, k + '.md5'), 'w').write(a + '\n' + b); print(k, '패치', os.path.getsize(q), '원본', a, '결과', b, '적용 확인')


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); [main(k) for k in sys.argv[1:]]
