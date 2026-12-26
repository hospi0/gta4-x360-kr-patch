# -*- coding: utf-8 -*-
r"""360판 fonts.xtd 에 한글 그림 두 장(font4·font5, 2048x1024 DXT5A)을 더한다. python tools/x_font.py (미리보기 = 미리보기/)

그림 = PS3판 한글 글꼴(work/out 의 .ctd, 2048² DXT5)의 알파 블록을 그대로 쓴다. 칸 0~1377 = font4, 1378~ = font5.
그래픽 메모리는 1MB 쪽 두 개 + 0.5MB(원래 그림 두 장). 압축은 LZX «무압축 블록»으로 담는다.
"""
import os, struct, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PS3 = os.path.join(os.path.dirname(ROOT), 'gta4-ps3-kr-patch')
sys.path[:0] = [HERE, os.path.join(PS3, 'tools')]
import lzx
V, G1, BIG = 0x1000, 0x80000, 0x100000
u32 = lambda b, o: struct.unpack_from('>I', b, o)[0]


def sizes(fl): return (fl & 0x7ff) << ((fl >> 11 & 15) + 8), (fl >> 15 & 0x7ff) << ((fl >> 26 & 15) + 8)


def flag(b):
    """본편 rpf 안 = 머리 12바이트가 리틀 엔디언(RSC\\5), DLC 낱개 파일 = 빅 엔디언(\\5CSR)"""
    le = b[:8] == b'RSC\5\7\0\0\0'; assert le or b[:8] == b'\5CSR\0\0\0\7', b[:8]; return struct.unpack_from('<I' if le else '>I', b, 8)[0], le


def unpack(b):
    assert b[12:16] == b'\x0f\xf5\x12\xef'; v, g = sizes(flag(b)[0]); n = u32(b, 16)
    o = lzx.xmem_stream(b[20:20 + n], 0, window_bits=17, total=v + g)[0]; assert len(o) == v + g; return bytes(o)


def pack(raw, fl, le):
    """LZX 무압축 블록: 32KB 마다 블록 하나"""
    out = b''; first = True
    for p in range(0, len(raw), 0x8000):
        c = raw[p:p + 0x8000]; bits = 3 << 24 | len(c); n = 27 + first      # 첫 조각만 앞에 E8 변환 안 함(0) 한 비트
        w = bits << (32 - n); body = struct.pack('<HH', w >> 16, w & 0xffff) + struct.pack('<III', 1, 1, 1) + c; first = False
        out += (struct.pack('>H', len(body)) if len(c) == 0x8000 else b'\xff' + struct.pack('>HH', len(c), len(body))) + body
    return (struct.pack('<4sII', b'RSC\5', 7, fl) if le else struct.pack('>4sII', b'\5CSR', 7, fl)) + b'\x0f\xf5\x12\xef' + struct.pack('>I', len(out)) + out


def order(w, h, lg):
    """블록 (x,y) → 타일 자리(블록 단위)"""
    y, x = np.mgrid[0:h, 0:w]; aw = (w + 31) & ~31
    macro = ((x >> 5) + (y >> 5) * (aw >> 5)) << (lg + 7); micro = ((x & 7) + ((y & 6) << 2)) << lg
    off = macro + ((micro & ~15) << 1) + (micro & 15) + ((y & 8) << (3 + lg)) + ((y & 1) << 4)
    return (((off & ~511) << 3) + ((off & 448) << 2) + (off & 63) + ((y & 16) << 7) + (((((y & 8) >> 2) + (x >> 3)) & 3) << 6)) >> lg


def tile(b, w, h, bs, back=False):
    """b = 줄 순서 블록 → 360 배치(16비트 뒤집음). back = 반대로"""
    a = np.frombuffer(b, np.uint8).reshape(-1, 2)[:, ::-1].reshape(-1, bs); o = order(w, h, {8: 3, 16: 4}[bs]).ravel(); assert len(set(o)) == w * h == len(a) and o.max() < w * h
    r = np.empty_like(a)
    if back: r = a[o]
    else: r[o] = a
    return r.tobytes()


def korean(tag):
    import us_build, font2
    r, name = font2.SRC[tag]; a = font2.unz(us_build.raw(os.path.join(PS3, 'work', 'out', *r.split('/')), name)[0])[1][4096:4096 + 2048 * 2048]
    al = np.frombuffer(a, np.uint8).reshape(512, 512, 16)[:, :, :8]; P = 26 * 38 // 4; o = []      # 알파 블록만
    for i in range(2):
        z = np.zeros((256, 512, 8), np.uint8); z[:P] = al[P * i:P * i + P]; o.append(z.tobytes())
    return o


def make(src, tag):
    b = unpack(src); v, g = bytearray(b[:V]), b[V:]; P = lambda x: x & 0xfffffff; put = lambda o, x: v.__setitem__(slice(o, o + len(x)), x)
    hp, cnt, tp = P(u32(v, 0x10)), u32(v, 0x14) >> 16, P(u32(v, 0x18)); assert u32(v, 0x14) == cnt << 16 | cnt == u32(v, 0x1c) or u32(v, 0x1c) >> 16 == cnt
    assert len(b) - V in (0x80000, 0x88000) and v[0x500:] == b'\xcd' * (V - 0x500), hex(len(g)); T = {u32(v, hp + 4 * i): u32(v, tp + 4 * i) for i in range(cnt)}
    for t in T.values():      # 원래 그림은 큰 두 장 뒤로
        d3 = P(u32(v, P(t) + 0x18)); w, m = u32(v, d3 + 0x20), u32(v, d3 + 0x30); assert w >> 28 == 6
        struct.pack_into('>I', v, d3 + 0x20, w + 2 * BIG)
        if m >> 12: assert m >> 28 == 6; struct.pack_into('>I', v, d3 + 0x30, m + 2 * BIG)
    t1 = P(T[0x9f10878c]); d1 = P(u32(v, t1 + 0x18)); assert u32(v, d1 + 0x28) == 0xd10 and u32(v, d1 + 0x30) == 0x200
    for i, (name, h, tx, d3, nm) in enumerate(((b'font4', 0x66b796d3, 0x600, 0x680, 0x700), (b'font5', 0x9d2283a8, 0x640, 0x6c0, 0x710))):
        put(tx, v[t1:t1 + 0x40]); put(d3, v[d1:d1 + 0x40]); put(nm, b'pack:/' + name + b'.dds\0'); assert h not in T; T[h] = 0x50000000 | tx
        struct.pack_into('>IIHH', v, tx + 0x14, 0x50000000 | nm, 0x50000000 | d3, 2048, 1024)
        struct.pack_into('>4I', v, d3 + 0x1c, 0x90000002, 0x60000000 | i * BIG | 0x40 | 0x3b, 1023 << 13 | 2047, 0x2da)
    n = len(T)
    for i, h in enumerate(sorted(T)): struct.pack_into('>I', v, 0x780 + 4 * i, h); struct.pack_into('>I', v, 0x7a0 + 4 * i, T[h])
    struct.pack_into('>IIII', v, 0x10, 0x50000780, n << 16 | n, 0x500007a0, n << 16 | n)
    g += bytes(-len(g) % 0x10000); raw = bytes(v) + b''.join(tile(a, 512, 256, 8) for a in korean(tag)) + g; fl, le = flag(src); fl = fl & ~(0x7ff << 15 | 15 << 26) | (len(raw) - V >> 16) << 15 | 8 << 26
    assert sizes(fl) == (V, len(raw) - V); out = pack(raw, fl, le); assert unpack(out) == raw; return out


def alpha(b, w, h):
    from PIL import Image
    a = np.frombuffer(b, np.uint8).reshape(-1, 8); a0, a1 = a[:, 0].astype(int), a[:, 1].astype(int); bits = sum(a[:, 2 + i].astype(np.uint64) << np.uint64(8 * i) for i in range(6)); pal = np.zeros((len(a), 8), int); pal[:, 0], pal[:, 1] = a0, a1
    for i in range(1, 7): pal[:, i + 1] = np.where(a0 > a1, ((7 - i) * a0 + i * a1) // 7, np.where(i < 5, ((5 - i) * a0 + i * a1) // 5, 0 if i == 5 else 255))
    px = np.stack([np.take_along_axis(pal, ((bits >> np.uint64(3 * i)) & np.uint64(7)).astype(int)[:, None], 1)[:, 0] for i in range(16)], 1).reshape(h // 4, w // 4, 4, 4).transpose(0, 2, 1, 3).reshape(h, w)
    return Image.fromarray(px.astype(np.uint8))


if __name__ == '__main__':
    import rpf2; sys.stdout.reconfigure(encoding='utf-8'); d = open(os.path.join(ROOT, 'work', 'orig', 'xbox360.rpf'), 'rb').read(); e = next(x for x in rpf2.entries(os.path.join(ROOT, 'work', 'orig', 'xbox360.rpf')) if x[0] == 'textures/fonts.xtd'); s = d[e[1] & ~0x7ff:][:e[2]]
    o = unpack(s); f1 = np.frombuffer(tile(o[V:V + 0x40000], 128, 128, 16, True), np.uint8).reshape(-1, 16); print('원본 색 블록', {bytes(x).hex() for x in f1[:, 8:]} if len({bytes(x) for x in f1[:, 8:]}) < 9 else '여럿'); alpha(f1[:, :8].tobytes(), 512, 512).save(os.path.join(ROOT, '미리보기', '원본_font1.png'))
    n = make(s, 'IV'); o = unpack(n); print('새 묶음', len(n), hex(flag(n)[0]))
    for i in range(2): alpha(tile(o[V + i * BIG:V + (i + 1) * BIG], 512, 256, 8, True), 2048, 1024).save(os.path.join(ROOT, '미리보기', '한글_font%d.png' % (4 + i)))
