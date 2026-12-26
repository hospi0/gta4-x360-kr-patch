# -*- coding: utf-8 -*-
r"""360판 default.xex(1바이트 글자)에 한글 두 바이트 글자를 넣는다 — python tools/x_exe.py

PS3 북미판(gta4-ps3-kr-patch/tools/us_exe.py)과 같은 방식: 앞 C0~FF, 뒤 80~BF, 칸 = (앞&3F)<<6 | (뒤&3F).
배포판은 타이틀 업데이트 8(v8) 기준 — 주소는 VER['v8']. 디스크판(VER['disc'])은 비교·검사용으로만 남긴다.
한글 그림 = fonts.xtd 의 font4·font5(각 2048x1024 DXT5A, 38px·53열·26줄). 그림 주소는 KTEX 두 칸.
"""
import os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import xex
BASE = 0x82000000
VER = {
    'disc': dict(CAVE=0x82a13d80, CEND=0x82a20000, KTEX=0x83148430, TEX=27, BIND=0x821eb760, QUAD=0x821dbc70, NEXT=0x821dea10, DRAW=0x821de934, FONT=0x821de888, FSKIP=0x821de8c0,
                 WIDTH=0x821db0a8, SLOT=0x82a23394, TAB=0x82b8e5a8, UNIT=0x82a24298, LOADS=[0x821de434], MKFONT=0x821de1b8, DICT=0x83125740, FIND=0x827479a0, UPPER=0x821da828),
    'v8': dict(CAVE=0x82a863a0, CEND=0x82a90000, KTEX=0x831e5d50, TEX=26, BIND=0x8227ee00, QUAD=0x821f1670, NEXT=0x821f5a38, DRAW=0x821f595c, FONT=0x821f58c0, FSKIP=0x821f58e8,
               WIDTH=0x821f1da8, SLOT=0x82a935a4, TAB=0x82b9a118, UNIT=0x82a944a8, LOADS=[0x821f544c, 0x821f6290], MKFONT=0x821f5028, DICT=0x831c2ef8, FIND=0x827a9a20, UPPER=0x821f13d8)}
SCALE, DY, PPAGE = .92, -.04, 26
K = [38 / 2048, .0003, 38 / 1024, .002, .0351, SCALE * 38, DY, SCALE, .06558, -.06558, 1., 0.]
KN = 'CU DU CV DV HV W DY SC LH NEG ONE ZERO'.split()
hi = lambda v: (v >> 16) + (v >> 15 & 1)
lo = lambda v: (v & 0xffff) - ((v & 0x8000) << 1)
def source(A): return f'''
draw:
 lbz 11,0(28)
 cmplwi 6,11,0x80
 blt 6,draw_org
 lwz 10,0x2c(31)
 cmpwi 6,10,0
 bne 6,draw_org
 cmplwi 6,11,0xc0
 bge 6,draw_skip
 lbz 10,-1(28)
 rlwinm 10,10,6,20,25
 rlwinm 11,11,0,26,31
 or 11,11,10
 stwu 1,-0x90(1)
 li 9,53
 divwu 8,11,9
 mullw 10,8,9
 subf 10,10,11
 li 7,-2
 li 6,0
 cmpwi 6,8,{PPAGE}
 blt 6,draw_page
 addi 8,8,-{PPAGE}
 li 7,-3
 li 6,4
draw_page:
 li 9,0
 stw 9,0x70(1)
 stw 10,0x74(1)
 stw 9,0x78(1)
 stw 8,0x7c(1)
 cmpw 6,{A.TEX},7
 beq 6,draw_bound
 lis 9,{hi(A.KTEX)}
 addi 9,9,{lo(A.KTEX)}
 lwzx 3,9,6
 cmplwi 6,3,0
 beq 6,draw_none
 mr {A.TEX},7
 bl {A.BIND:#x}
draw_bound:
 lis 9,KTAB@h
 addi 9,9,KTAB@l
 lfd 2,0x70(1)
 lfd 3,0x78(1)
 fcfid 2,2
 fcfid 3,3
 frsp 2,2
 frsp 3,3
 lfs 4,@CU(9)
 fmuls 2,2,4
 fadds 5,2,4
 lfs 0,@DU(9)
 fadds 2,2,0
 lfs 4,@CV(9)
 fmuls 3,3,4
 lfs 0,@DV(9)
 fadds 3,3,0
 lfs 0,@HV(9)
 fadds 6,3,0
 stfs 2,0x50(1)
 stfs 6,0x54(1)
 stfs 5,0x58(1)
 stfs 3,0x5c(1)
 lfs 0,@W(9)
 lfs 13,0x30(31)
 fdivs 0,0,13
 lfs 13,8(31)
 fmuls 7,0,13
 lfs 12,0x28(31)
 fmadds 0,12,13,7
 stfs 0,0x80(1)
 lfs 0,@NEG(9)
 fcmpu 6,30,0
 blt 6,draw_adv
 lfs 0,@ONE(9)
 fcmpu 6,30,0
 bgt 6,draw_adv
 fcmpu 6,31,0
 bgt 6,draw_adv
 fadds 8,31,7
 lfs 0,@ZERO(9)
 fcmpu 6,8,0
 blt 6,draw_adv
 lfs 1,0xc(31)
 lfs 0,@LH(9)
 fmuls 1,1,0
 lfs 0,@DY(9)
 fmadds 9,0,1,30
 lfs 0,@SC(9)
 fmadds 10,0,1,9
 stfs 31,0x60(1)
 stfs 10,0x64(1)
 stfs 8,0x68(1)
 stfs 9,0x6c(1)
 lwz 5,0x14(31)
 addi 4,1,0x50
 addi 3,1,0x60
 bl {A.QUAD:#x}
draw_adv:
 lfs 0,0x80(1)
 fadds 31,31,0
draw_none:
 addi 1,1,0x90
draw_skip:
 addi 28,28,1
 b {A.NEXT:#x}
draw_org:
 lbz 11,0(28)
 b {A.DRAW + 4:#x}
bind:
 lbz 11,0(28)
 cmplwi 6,11,0x80
 bge 6,bind_no
 lbz 11,0x25(31)
 b {A.FONT + 4:#x}
bind_no:
 b {A.FSKIP:#x}
width:
 clrlwi 11,3,24
 cmplwi 6,11,0x60
 blt 6,width_org
 cmplwi 6,11,0xe0
 bge 6,width_org
 lis 10,KTAB@h
 addi 10,10,KTAB@l
 cmplwi 6,11,0xa0
 bge 6,width_zero
 lis 11,{hi(A.SLOT)}
 lwz 11,{lo(A.SLOT)}(11)
 cmpwi 6,11,-1
 bne 6,width_slot
 lwz 11,0(13)
 li 9,8
 lwzx 11,9,11
 rlwinm 11,11,30,31,31
width_slot:
 mulli 11,11,0x44
 lis 9,{hi(A.TAB)}
 addi 9,9,{lo(A.TAB)}
 add 11,11,9
 lfs 0,@W(10)
 lis 9,{hi(A.UNIT)}
 lfs 13,{lo(A.UNIT)}(9)
 fdivs 0,0,13
 lfs 13,0x34(11)
 fadds 0,0,13
 lfs 12,4(11)
 fmuls 1,0,12
 blr
width_zero:
 lfs 1,@ZERO(10)
 blr
width_org:
 lis 11,{hi(A.SLOT)}
 b {A.WIDTH + 4:#x}
load:
 mflr 0
 stw 0,-8(1)
 stwu 1,-0x70(1)
 bl {A.MKFONT:#x}
 lis 11,{hi(A.DICT)}
 lwz 3,{lo(A.DICT)}(11)
 lis 4,0x66b7
 ori 4,4,0x96d3
 bl {A.FIND:#x}
 lis 11,{hi(A.KTEX)}
 stw 3,{lo(A.KTEX)}(11)
 lis 11,{hi(A.DICT)}
 lwz 3,{lo(A.DICT)}(11)
 lis 4,0x9d22
 ori 4,4,0x83a8
 bl {A.FIND:#x}
 lis 11,{hi(A.KTEX)}
 stw 3,{lo(A.KTEX + 4)}(11)
 addi 1,1,0x70
 lwz 0,-8(1)
 mtlr 0
 blr
'''
def assemble(A):
    import keystone as k
    ks = k.Ks(k.KS_ARCH_PPC, k.KS_MODE_PPC64 | k.KS_MODE_BIG_ENDIAN); L, I, a = {}, [], A.CAVE
    for l in source(A).strip().split('\n'):
        l = l.strip()
        if l.endswith(':'): L[l[:-1]] = a
        else: I.append((a, l)); a += 4
    L['KTAB'] = a; code = b''
    for p, l in I:
        l = l.replace('KTAB@h', str(hi(L['KTAB']))).replace('KTAB@l', str(lo(L['KTAB']))); l = re.sub(r'@(\w+)', lambda m: str(4 * KN.index(m[1])), l)
        l = re.sub(r'^lis (\d+),(\w+)$', lambda m: 'lis %s,%d' % (m[1], ((int(m[2], 0) & 0xffff) ^ 0x8000) - 0x8000), l)
        m = re.match(r'(b\w*) (?:(\d),)?(\w+)$', l)
        if m and m[1] not in ('blr', 'bctr'):
            d = (L[m[3]] if m[3] in L else int(m[3], 16)) - p
            if m[1] in ('b', 'bl'): assert abs(d) < 1 << 25; w = 0x48000000 | d & 0x3fffffc | (m[1] == 'bl')
            else:
                bo, bi = {'blt': (12, 0), 'bgt': (12, 1), 'beq': (12, 2), 'bge': (4, 0), 'bne': (4, 2)}[m[1]]; assert abs(d) < 1 << 15
                w = bo << 21 | 16 << 26 | (int(m[2]) * 4 + bi) << 16 | d & 0xfffc
            b = struct.pack('>I', w)
        else: b = bytes(ks.asm(l, p)[0]); assert len(b) == 4, l
        code += b
    return code + struct.pack('>%df' % len(K), *K), L


def patch(src, ver='v8'):
    from types import SimpleNamespace; A = SimpleNamespace(**VER[ver])
    d = bytearray(src); code, L = assemble(A); o = A.CAVE - BASE; u = lambda a: struct.unpack_from('>I', d, a - BASE)[0]; put = lambda a, w: struct.pack_into('>I', d, a - BASE, w)
    assert not any(d[o - 0x20:A.CEND - BASE]) and A.CAVE + len(code) < A.CEND and not any(d[A.KTEX - BASE:A.KTEX - BASE + 16])
    d[o:o + len(code)] = code; at = [A.CAVE, A.UPPER]
    for a, t, old in ((A.DRAW, 'draw', 0x897c0000), (A.FONT, 'bind', 0x897f0025), (A.WIDTH, 'width', 0x3d600000 | hi(A.SLOT) & 0xffff)):
        assert u(a) == old, (hex(a), hex(u(a))); put(a, 0x48000000 | (L[t] - a) & 0x3fffffc); at.append(a)
    for a in A.LOADS:
        w = u(a); assert w >> 26 == 18 and w & 1 and a + (((w & 0x3fffffc) ^ 0x2000000) - 0x2000000) == A.MKFONT; put(a, 0x48000001 | (L['load'] - a) & 0x3fffffc); at.append(a)
    assert u(A.UPPER - 4) == 0x2b0900e0 and u(A.UPPER) >> 16 == 0x4198; put(A.UPPER, 0x48000010)      # blt → b : E0 이상도 그대로 둔다
    return bytes(d), L


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for v, a, b in (('disc', 'xex/default.pe', 'xex/default_kr.pe'), ('v8', 'tu/tu8.pe', 'tu/tu8_kr.pe')):
        s = open(os.path.join(ROOT, 'work', a), 'rb').read(); n, L = patch(s, v); open(os.path.join(ROOT, 'work', b), 'wb').write(n); print(v, {k: hex(q) for k, q in L.items() if '_' not in k}, '바뀐 바이트', sum(x != y for x, y in zip(s, n)))
