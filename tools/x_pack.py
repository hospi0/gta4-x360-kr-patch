# -*- coding: utf-8 -*-
r"""한글판 ISO·DLC 꾸러미 — 원본에서 «고칠 자리 목록»만 만들어 검사하고, 시킬 때만 쓴다
  python tools/x_pack.py plan                     # 쓰지 않고 원본 위에 덧씌워 읽어 보며 검사
  python tools/x_pack.py write iso|solo|tlad|tbogt <새 파일>   # 원본 사본을 만들고 고친 뒤 md5
ISO: 바뀐 파일 둘(common.rpf·xbox360.rpf)을 마지막 파일 뒤 빈자리에 넣고 목차의 자리·크기만 고친다(ISO 크기 그대로).
DLC(STFS): 작아진 파일은 제자리, 커진 글꼴은 끝에 블록을 덧붙이고 해시표·머리 해시를 새로 계산한다. 서명은 못 만든다(Xenia·개조기용)."""
import hashlib, io, os, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import stfs, xiso, dlc
N = os.path.join(ROOT, 'work', 'out'); B = 0x1000; sha = lambda b: hashlib.sha1(b).digest(); rd = lambda p: open(p, 'rb').read()


class Over(io.RawIOBase):
    """원본(읽기만) + 고친 자리"""
    def __init__(s, path): s.f = open(path, 'rb'); s.P = {}; s.size = os.path.getsize(path); s.p = 0
    def put(s, o, b):
        """4KB 칸 단위로 기억"""
        i = 0
        while i < len(b):
            k = (o + i) // B; q = (o + i) % B; n = min(B - q, len(b) - i); c = bytearray(s.at(k)); c[q:q + n] = b[i:i + n]; s.P[k] = bytes(c); i += n
        s.size = max(s.size, o + len(b))
    def at(s, k):
        if k in s.P: return s.P[k]
        s.f.seek(k * B); return s.f.read(B).ljust(B, b'\0')
    def seek(s, o, w=0): s.p = o; return o
    def read(s, n=-1):
        o = s.p; e = min(s.size, o + n); r = b''.join(s.at(k) for k in range(o // B, (e + B - 1) // B)) if e > o else b''; s.p = max(o, e); return r[o % B:o % B + max(0, e - o)]


def iso(solo=False):
    v = Over(xiso.P); b, L = xiso.files(); end = max(o + n for _, o, n in L if n); v.f.seek(b + 0x10014); s, n = struct.unpack('<II', v.f.read(8)); d = b + s * 2048; v.f.seek(d); D = v.f.read(n)
    at = (end - b + 0xffff) // 0x10000 * 0x10000; want = {}
    for nm in ('common.rpf', 'xbox360.rpf'):          # default.xex 는 원본 그대로(업데이트 8 이 바탕으로 씀)
        z = rd(os.path.join(N, nm)); old = next(x for x in L if x[0] == nm); hit = [i for i in range(0, n - 14, 4) if D[i + 13] == len(nm) and D[i + 14:i + 14 + len(nm)].decode('latin-1') == nm and struct.unpack_from('<II', D, i + 4) == ((old[1] - b) // 2048, old[2])]; assert len(hit) == 1, nm
        assert b + at + len(z) <= os.path.getsize(xiso.P); v.put(b + at, z); v.put(d + hit[0] + 4, struct.pack('<II', at // 2048, len(z))); want[nm] = z; at = (at + len(z) + 0xffff) // 0x10000 * 0x10000
    if solo:                                                    # 본편 전용: 한글 코드가 든 default.xex 를 제자리에(크기 같음)
        z = rd(os.path.join(N, 'solo', 'default.xex')); old = next(x for x in L if x[0] == 'default.xex'); assert len(z) == old[2]; v.put(old[1], z); want['default.xex'] = z
    M = sorted(xiso.walk(v, b, s, n)); assert [x[0] for x in M] == [x[0] for x in L] and v.size == os.path.getsize(xiso.P)
    for x, y in zip(L, M):
        if x[0] in want: v.seek(y[1]); assert y[2] == len(want[x[0]]) and v.read(y[2]) == want[x[0]]
        else: assert x == y
    return v, xiso.P


def pack(k):
    p = dlc.P[k]; S = stfs.STFS(p); v = Over(p); W = {}; R = os.path.join(N, k)
    for r, _, F in os.walk(R):
        for f in F: q = os.path.join(r, f); W[os.path.relpath(q, R).replace(os.sep, '/')] = rd(q)
    vd = 0x379; total = struct.unpack_from('>I', S.head, vd + 0x1c)[0]; T0 = total; assert stfs.L1N < total < stfs.L2N; dirty = set(); ent = {e['path']: (i, e) for i, e in enumerate(S.entries)}; lo = {q.lower(): q for q in ent}; assert len(lo) == len(ent); W = {lo[q.lower()]: z for q, z in W.items()}
    ho = lambda b: S.first + stfs.table_at(b, 0) * B + b % stfs.L0N * 0x18
    def block(b, d, nx): d = d.ljust(B, b'\0'); v.put(S.offset(b), d); v.put(ho(b), sha(d) + b'\x80' + nx.to_bytes(3, 'big')); dirty.add(b // stfs.L0N)
    ft, b = [], S.ft_block
    for _ in range(S.ft_count): ft.append(b); b = S.next_block(b)
    FT = bytearray(b''.join(v.f.seek(S.offset(b)) and v.f.read(B) for b in ft)); nraw = [i for i in range(0, len(FT), 0x40) if FT[i + 0x28] & 0x3f]
    for path, z in sorted(W.items()):
        i, e = ent[path]; n = (len(z) + B - 1) // B; r = nraw[i]; assert bytes(FT[r:r + 0x40]) == e['raw'] and e['cont']
        st = e['start'] if n <= e['blocks'] else total
        if st == total: total += n
        for j in range(n): block(st + j, z[j * B:j * B + B], st + j + 1 if j + 1 < n else 0xffffff)
        FT[r + 0x29:r + 0x2c] = FT[r + 0x2c:r + 0x2f] = n.to_bytes(3, 'little'); FT[r + 0x2f:r + 0x32] = st.to_bytes(3, 'little'); struct.pack_into('>I', FT, r + 0x34, len(z))
    for j, b in enumerate(ft): v.put(S.offset(b), bytes(FT[j * B:j * B + B])); v.put(ho(b), sha(FT[j * B:j * B + B])); dirty.add(b // stfs.L0N)
    tab = lambda b, l: S.first + stfs.table_at(b, l) * B
    up = set()
    for g in dirty: b = g * stfs.L0N; v.seek(tab(b, 0)); v.put(tab(b, 1) + g % stfs.L0N * 0x18, sha(v.read(B)).ljust(0x18, b'\0')); up.add(b // stfs.L1N)
    for g in up: b = g * stfs.L1N; v.seek(tab(b, 1)); v.put(tab(b, 2) + g * 0x18, sha(v.read(B)).ljust(0x18, b'\0'))
    v.put(tab(0, 2) + 0xff0, struct.pack('>I', total)); v.seek(tab(0, 2)); top = sha(v.read(B)); h = bytearray(S.head)
    cnt = lambda t: sum((t + q - 1) // q for q in (stfs.L0N, stfs.L1N, stfs.L2N)); assert struct.unpack_from('>Q', h, 0x34c)[0] == (T0 + cnt(T0)) * B == os.path.getsize(p) - S.first, (T0, cnt(T0), os.path.getsize(p))
    h[vd + 8:vd + 0x1c] = top; struct.pack_into('>I', h, vd + 0x1c, total); struct.pack_into('>Q', h, 0x34c, (total + cnt(total)) * B); assert S.head[0x32c:0x340] == sha(S.head[0x344:S.first]); h[0x32c:0x340] = sha(bytes(h[0x344:S.first])); v.put(0, bytes(h)); v.size = S.first + (total + cnt(total)) * B
    # 검사: 새 꾸러미로 다시 읽기 + 손댄 길의 해시 사슬
    X = stfs.STFS.__new__(stfs.STFS); X.f = v; X.first, X.sep, X.ft_count, X.ft_block = S.first, S.sep, S.ft_count, S.ft_block; X.entries = X._filetable(); assert [e['path'] for e in X.entries] == [e['path'] for e in S.entries]; seen = 0
    get = lambda o, n=B: (v.seek(o), v.read(n))[1]
    for a, c in zip(S.entries, X.entries):
        if c['path'] in W:
            z = W[c['path']]; assert X.get(c) == z and c['size'] == len(z); c2 = dict(c, cont=False); assert X.get(c2) == z
            for b in range(c['start'], c['start'] + c['blocks']): seen += 1; assert get(ho(b), 20) == sha(get(X.offset(b)))
        else: assert a == c
    for b in ft: assert get(ho(b), 20) == sha(get(X.offset(b)))
    for g in range((total + stfs.L0N - 1) // stfs.L0N):
        if g in dirty or g % 97 == 0: b = g * stfs.L0N; assert get(tab(b, 1) + g % stfs.L0N * 0x18, 20) == sha(get(tab(b, 0))), g
    for g in range((total + stfs.L1N - 1) // stfs.L1N): b = g * stfs.L1N; assert get(tab(0, 2) + g * 0x18, 20) == sha(get(tab(b, 1))), g
    hd = get(0, S.first); assert hd[vd + 8:vd + 0x1c] == sha(get(tab(0, 2))) and hd[0x32c:0x340] == sha(hd[0x344:]); print(k, '블록', T0, '→', total, '새로 해시 확인', seen, '크기', os.path.getsize(p), '→', v.size); return v, p


def make(k): return iso(k == 'solo') if k in ('iso', 'solo') else pack(k)


def write(k, dst):
    v, src = make(k); assert not os.path.exists(dst), '이미 있음 ' + dst; assert os.path.abspath(src) != os.path.abspath(dst); shutil.copyfile(src, dst + '.new')
    with open(dst + '.new', 'r+b') as f:
        for q in sorted(v.P): f.seek(q * B); f.write(v.P[q][:max(0, v.size - q * B)])
        f.truncate(v.size)
    h = hashlib.md5()
    with open(dst + '.new', 'rb') as f:
        for q in sorted(v.P): f.seek(q * B); assert f.read(B) == v.P[q][:max(0, v.size - q * B)]
        f.seek(0)
        for c in iter(lambda: f.read(1 << 24), b''): h.update(c)
    os.rename(dst + '.new', dst); print(dst, v.size, h.hexdigest().upper())


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:2] == ['write']: write(sys.argv[2], sys.argv[3])
    else:
        for k in sys.argv[2:] or ('iso', 'tlad', 'tbogt'): v, p = make(k); print(k, '고친 칸', len(v.P), '정상')
