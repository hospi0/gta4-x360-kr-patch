# -*- coding: utf-8 -*-
r"""본편 전용(업데이트 없이 ISO 하나) — 디스크판 default.xex 에 한글 코드를 넣는다. python tools/x_solo.py → work/out/solo/default.xex
머리·압축·암호 형식은 원본 그대로. AES-CBC 라 첫 훅부터 새 코드 끝까지만 다시 암호화하고, 그 뒤 빈자리(0) 16바이트 하나를 버려 나머지 암호문을 원본과 같게 둔다."""
import os, struct, sys
from Crypto.Cipher import AES
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import x_exe, xex, xexp
SRC = os.path.join(ROOT, 'work', 'orig', 'default.xex'); OUT = os.path.join(ROOT, 'work', 'out', 'solo', 'default.xex')


def build():
    d = bytearray(open(SRC, 'rb').read()); img = xex.load(SRC)[0]; new, _ = x_exe.patch(img, 'disc'); D = [i for i in range(0, len(img), 16) if img[i:i + 16] != new[i:i + 16]]; a = D[0]
    from types import SimpleNamespace as NS; A = NS(**x_exe.VER['disc']); z = (A.CAVE - x_exe.BASE + len(x_exe.assemble(A)[0]) + 0x4f) & ~0xf; assert z >= D[-1] + 16      # 표 끝의 0 값을 덮지 않게 코드 끝에서 64바이트 띄움
    f = xexp.hdrs(d)[0x3ff]; enc, comp = struct.unpack_from('>HH', d, f + 4); assert (enc, comp) == (1, 1) and z + 16 <= xexp.u(d, f + 8) and not any(img[z:z + 16])      # 고친 곳은 모두 첫 자료 덩어리(이미지 자리 = 본문 자리)
    p = xexp.u(d, 8); key = xexp.session(d); assert AES.new(key, AES.MODE_CBC, bytes(d[p + a - 16:p + a])).decrypt(bytes(d[p + a:p + z])) == img[a:z]
    d[p + a:p + z] = AES.new(key, AES.MODE_CBC, bytes(d[p + a - 16:p + a])).encrypt(new[a:z]); os.makedirs(os.path.dirname(OUT), exist_ok=True); open(OUT, 'wb').write(d)
    back = xex.load(OUT)[0]; assert back[:z] == new[:z] and back[z + 16:] == new[z + 16:]; print('본편 전용 default.xex', len(d), '다시 암호화', z - a, '버린 자리', hex(x_exe.BASE + z)); return back


if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); build()
