# -*- coding: utf-8 -*-
"""DLC 꾸러미(LIVE, 읽기만): python tools/dlc.py list | get  → work/orig/<tlad|tbogt>/ 에 작은 파일(img·소리 묶음 빼고) 꺼내기"""
import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import stfs
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=r'F:\hospi\roms\xbox360 roms\Grand Theft Auto IV - %s (World) (Addon)\545407F2\00000002'      # 원본(읽기만). 제니아 폴더 것은 한글판으로 바뀜
P={'tlad':D%'The Lost and Damned'+r'\B66716ED23BE790FCF1210AB932119501DC7405E54','tbogt':D%'The Ballad of Gay Tony'+r'\C7CE183800831B6FF277AAFC71B9B904C676354154'}
if __name__=='__main__':
    for k,p in P.items():
        s=stfs.STFS(p);print('==',k,'파일',sum(not e['dir'] for e in s.entries))
        for e in s.entries:
            if e['dir']:continue
            small=e['size']<90<<20 and not e['name'].lower().endswith(('.img','.bik'))and '/sfx/' not in e['path'].lower()
            if sys.argv[1]=='list':print('%11d %s%s %s'%(e['size'],'연' if e['cont'] else '-','*' if small else ' ',e['path']))
            elif small:
                q=os.path.join(R,'work','orig',k,*e['path'].split('/'));os.makedirs(os.path.dirname(q),exist_ok=True);open(q,'wb').write(s.get(e))
